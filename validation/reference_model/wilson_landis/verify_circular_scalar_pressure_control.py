"""Compiled intact-patch parity and finite-difference scalar pressure column.

Hold damage at zero on a small circular mesh. Compare the preserved app,
the new default function path and the new scalar-pressure path. This tests
the boundary implementation, not crack growth or source-figure recovery.
"""
from pathlib import Path
import argparse
import copy
import hashlib
import json
import re
import numpy as np
from netCDF4 import Dataset, chartostring
import pressurized_explicit_grain
from input_file import block
from rectangular_circular_mesh import quarter_disk
import mpi_case_runner


def replace_section(text, title, transform):
    match = re.search(r'^\['+title+r'\]\n(.*?)^\[\]\n', text, re.M | re.S)
    assert match, title
    return text[:match.start(1)]+transform(match[1])+text[match.end(1):]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name', required=True)
    parser.add_argument('--ranks', type=int, default=1)
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    output = E/(args.name+'.json')
    assert not output.exists() and args.ranks > 0
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    parent_path = E/'current-circular-mechanical-preparation-a5-h0p5-R30-r1.json'
    parent = json.loads(parent_path.read_text())
    for p, digest in parent['bindings'].items():
        assert sha(p) == digest, p
    original = Path(parent['command'][parent['command'].index('-i')+1])
    old_app = Path(parent['parameters']['app'])
    new_app = Path('.agent-runtime/circular-scalar-pressure-cohort-r1/moose_app/four_phase_fracture-opt').resolve()
    build = E/'circular-scalar-pressure-cohort-build-r1.json'
    assert json.loads(build.read_text())['passed']
    pressure = 8e-8
    results, bindings, fields = [], {}, []
    for mode, app in [('old-function', old_app), ('new-function', new_app), ('new-scalar', new_app)]:
        case = args.name+'-'+mode
        runtime = Path('.agent-runtime/reference-model')/case
        runtime.mkdir(exist_ok=False)
        mesh, deck = runtime/'disk.msh', runtime/'solid.i'
        quarter_disk(mesh, 9., 4., 30., 2, 2, 1)
        text = original.read_text()
        text, count = re.subn(r'^\[ICs\]\n.*?^\[\]\n', '', text, flags=re.M | re.S)
        assert count == 1
        old_mesh = parent['parameters']['reference_mesh_runtime_path']
        assert str(Path(old_mesh).resolve()) in text
        text = text.replace(str(Path(old_mesh).resolve()), str(mesh.resolve()))
        text = replace_section(text, 'Mesh', lambda s: s+block('all_nodes', dict(
            type='BoundingBoxNodeSetGenerator', input='starter_nodes', new_boundary='all_nodes',
            bottom_left="'-1 -1 0'", top_right="'31 31 0'"))+'\n')
        def conditions(s):
            s, count = re.subn(r'^  \[starter_phase\]\n.*?^  \[\]\n', '', s, flags=re.M | re.S)
            assert count == 1
            return s+block('fixed_damage', dict(type='DirichletBC', variable='d', boundary='all_nodes', value=0))+'\n'
        text = replace_section(text, 'BCs', conditions)
        def aux(s):
            match = re.search(r'^  \[pw\]\n.*?^  \[\]', s, re.M | re.S)
            assert match
            return s[:match.start()]+block('pw', dict(initial_condition=pressure))+s[match.end():]
        text = replace_section(text, 'AuxVariables', aux)
        def functions(s):
            match = re.search(r'^  \[remote_p\]\n.*?^  \[\]', s, re.M | re.S)
            assert match
            return s[:match.start()]+block('remote_p', dict(type='ConstantFunction', value=pressure))+s[match.end():]
        text = replace_section(text, 'Functions', functions)
        if mode == 'new-scalar':
            text = replace_section(text, 'Variables', lambda s: s+block('external_p', dict(family='SCALAR', order='FIRST'))+'\n')
            text = replace_section(text, 'ScalarKernels', lambda s: s+block('known_pressure', dict(
                type='ParsedODEKernel', variable='external_p', expression=f"'external_p-{pressure:.17g}'"))+'\n')
            def scalar_pressure(s):
                assert s.count('    exterior = exterior\n') == 2
                return s.replace('    exterior = exterior\n', '    exterior = exterior\n    remote_pressure_scalar = external_p\n')
            text = replace_section(text, 'BCs', scalar_pressure)
            text = replace_section(text, 'Executioner', lambda s: "  petsc_options = '-snes_test_jacobian'\n"+s)
        deck.write_text(text)
        manifest = runtime/'control-manifest.json'
        parameters = copy.deepcopy(parent['parameters'])
        parameters.update(name=case, app=str(app), stage='intact_boundary_scalar_pressure_control',
                          physical_case_manifest=str(manifest), mpi_entrypoint_source=str(Path(__file__).resolve()),
                          pressure=pressure, boundary_control=mode, fixed_damage=0.)
        manifest.write_text(json.dumps(dict(scope=__doc__, parameters=parameters,
            bindings={str(p): sha(p) for p in [Path(__file__), parent_path, original, mesh, deck, build]}), indent=2)+'\n')
        mpi_case_runner.RANKS = args.ranks
        run = mpi_case_runner.run(app, deck, Path('build/reference-model/wilson-landis')/case, runtime, case, parameters)
        field = Path('build/reference-model/wilson-landis')/(case+'.e')
        with Dataset(field) as f:
            names = list(chartostring(f['name_nod_var'][:]))
            nodal = np.stack([f[f'vals_nod_var{names.index(n)+1}'][-1] for n in ['ux', 'uy', 'd', 'pw']])
            names = list(chartostring(f['name_glo_var'][:]))
            modal = np.array([f['vals_glo_var'][-1, names.index('modal_'+str(i))] for i in range(9)])
        fields.append((nodal, modal))
        record = dict(case=case, mode=mode, all_ranks_library_verified=run['all_ranks_library_verified'])
        if mode == 'new-scalar':
            log = runtime/(case+'.log')
            tests = re.findall(r'\|\|J - Jfd\|\|_F/\|\|J\|\|_F\s*=\s*([0-9.eE+-]+)', log.read_text(errors='replace'))
            assert tests, 'Missing actual PETSc Jacobian comparison.'
            record['jacobian_relative_errors'] = list(map(float, tests))
            assert max(record['jacobian_relative_errors']) < 1e-6
        results.append(record)
        rpath = E/(case+'.json')
        bindings[str(rpath)] = sha(rpath)
    differences = [max(float(np.max(abs(a-b))) for a, b in zip(fields[0], candidate)) for candidate in fields[1:]]
    assert max(differences) < 5e-11
    output.write_text(json.dumps(dict(passed=True, scope=__doc__, records=results,
        maximum_field_and_modal_differences=differences, field_gate=5e-11, jacobian_gate=1e-6,
        opening_control_and_propagation_verified=False,
        bindings={**bindings, str(Path(__file__)): sha(__file__)}), indent=2)+'\n')
    print(output, differences, flush=True)


if __name__ == '__main__':
    main()
