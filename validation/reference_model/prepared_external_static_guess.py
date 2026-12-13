"""Use a bound earlier static solution only as a new mechanical initial guess.

No native restart, fluid inventory or previous verification is transferred.
The actual static material, rows, constraints and boundary data must match.
The new library solves the complete system at its original tolerances.
"""
from pathlib import Path
import argparse
import copy
import hashlib
import json
import re
import sys

import mpi_case_runner
import prepared_intrinsic_fracture as workflow
import prepared_intrinsic_pressure_gradient_elided_preparation as entry


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def sections(text):
    result = {}
    for title, body in re.findall(r'^\[(\w+)\]\n(.*?)^\[\]\n', text, re.M | re.S):
        entries = {}
        for name, content in re.findall(r'^  \[(\w+)\]\n(.*?)^  \[\]\n', body, re.M | re.S):
            values = {}
            for line in content.splitlines():
                if not line.strip() or line.lstrip().startswith('#'):
                    continue
                match = re.fullmatch(r'    (\w+) = (.*)', line)
                assert match, (title, name, line)
                assert match[1] not in values
                values[match[1]] = match[2]
            entries[name] = values
        result[title] = entries
    return result


def load_source(case):
    receipt = Path('validation/evidence/reference-model')/(case+'.json')
    record = json.loads(receipt.read_text())
    assert record['exit_code'] == 0 and record['all_ranks_library_verified']
    assert record['parameters']['stage'] == 'mechanical_preparation'
    assert record['parameters']['material_interface'] == 'one_solid_s_g_w'
    field = Path('build/reference-model')/(case+'.e')
    decks = [Path(p) for p in record['bindings'] if p.endswith('/prepare.i')]
    assert len(decks) == 1
    deck = decks[0]
    for path in [field, deck]:
        assert sha(path) == record['bindings'][str(path)], str(path)
    return record, sections(deck.read_text()), dict(receipt=str(receipt),
        receipt_sha256=sha(receipt), field=str(field), field_sha256=sha(field),
        input=str(deck), input_sha256=sha(deck))


def inject(parts, source, binding):
    result = copy.deepcopy(parts)
    assert set(result['Variables']) == {'ux', 'uy', 'd'}
    assert not result.get('UserObjects')
    # Compare the actual static problem, including prescribed fluid fields.
    # Permeability and viscosity do not occur in any of these preparation rows.
    for title in ['Variables', 'AuxVariables', 'Kernels', 'BCs', 'Bounds']:
        assert sections(workflow.render({title: result[title]}, ''))[title] == source[title], title
    actual = sections(workflow.render({'Materials': result['Materials']}, ''))['Materials']
    expected = copy.deepcopy(source['Materials'])
    for material in [actual, expected]:
        assert material['active'].get('compute_fraction_gradients', 'true') in ('true', 'false')
        material['active'].pop('compute_fraction_gradients', None)
    assert actual == expected, 'Static constitutive inputs differ.'
    target_mesh = sections(workflow.render({'Mesh': result['Mesh']}, ''))['Mesh']
    assert target_mesh['domain']['type'] == source['Mesh']['domain']['type'] == 'FileMeshGenerator'
    assert {k:v for k,v in target_mesh.items() if k != 'domain'} == {k:v for k,v in source['Mesh'].items() if k != 'domain'}, 'Seed geometry differs.'
    result['UserObjects'] = dict(initial_guess=dict(type='SolutionUserObject',
        mesh=str(Path(binding['field']).resolve()), system_variables="'ux uy d'",
        timestep='LATEST', nodal_variable_order='SECOND'))
    result['ICs'] = {v:dict(type='SolutionIC', variable=v, solution_uo='initial_guess',
        from_variable=v, from_subdomains='domain', block='domain') for v in ['ux', 'uy', 'd']}
    for v in ['ux', 'uy']:
        result['ICs'][v+'_boundary'] = dict(type='ConstantIC', variable=v,
            boundary="'left right top bottom'", value=0)
    assert result['BCs']['starter']['value'] in (1, '1')
    result['ICs']['damage_seed'] = dict(type='ConstantIC', variable='d', boundary='starter', value=1)
    return result


def main():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument('--external-static-guess', required=True)
    args, remaining = parser.parse_known_args()
    assert '--prepare-only' in remaining
    assert '--prepared-from' not in remaining and '--preparation-initial-guess' not in remaining
    record, source, binding = load_source(args.external_static_guess)
    old_render, old_run = workflow.render, mpi_case_runner.run
    used = []

    def render(parts, tail):
        if set(parts['Variables']) == {'ux', 'uy', 'd'}:
            # inject uses the unwrapped renderer for comparison, avoiding recursion.
            workflow.render = old_render
            try:
                parts = inject(parts, source, binding)
            finally:
                workflow.render = render
            used.append(True)
        return old_render(parts, tail)

    def run(app, deck, base, runtime, name, parameters):
        assert used and parameters['stage'] == 'mechanical_preparation'
        for key in ['receipt', 'field', 'input']:
            assert sha(binding[key]) == binding[key+'_sha256']
        manifest = runtime/'external-static-guess.json'
        manifest.write_text(json.dumps(dict(source_case=args.external_static_guess,
            bindings=binding, previous_library_sha256=record['library_sha256'],
            initial_guess_only=True, native_restart=False,
            fluid_inventory_transferred=False, full_new_equilibrium_gate_required=True), indent=2)+'\n')
        return old_run(app, deck, base, runtime, name, dict(parameters,
            external_static_guess_case=args.external_static_guess,
            external_static_guess_manifest=str(manifest),
            external_static_guess_manifest_sha256=sha(manifest),
            external_static_guess_adapter=str(Path(__file__)),
            external_static_guess_adapter_sha256=sha(__file__),
            old_library_accepted_as_native_compatible=False))

    sys.argv = [sys.argv[0], *remaining]
    workflow.render, mpi_case_runner.run = render, run
    entry.main()


if __name__ == '__main__':
    main()
