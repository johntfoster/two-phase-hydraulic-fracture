"""Prepare an input-only three-block diagnostic from a preserved two-block run.

Retain the finite material and every physical row. This is a further solver
experiment, not the exact Lee--Wheeler algorithm or a new constitutive model.
"""
from pathlib import Path
import argparse
import json
import re

from compare_joint_startup_scales import section
from verify_kgd_bracket_prefix import checked, sha


def render(before):
    text = before
    changes = []

    def replace(old, new):
        nonlocal text
        assert text.count(old) == 1
        text = text.replace(old, new)
        changes.append((old, new))

    replace("  nl_sys_names = 'mechanics flow'", "  nl_sys_names = 'damage mechanics flow'")
    replace("  system_names = 'flow mechanics'", "  system_names = 'flow mechanics damage'")
    variables = section(text, 'Variables')
    block = re.search(r'^  \[d\]\n.*?^  \[\]\n', variables, re.M | re.S)
    assert block and block[0].count('solver_sys = mechanics') == 1
    replace(block[0], block[0].replace('solver_sys = mechanics', 'solver_sys = damage'))

    preconditioning = section(text, 'Preconditioning')
    mechanics = re.search(r'^  \[mechanics\]\n.*?^  \[\]\n', preconditioning, re.M | re.S)
    assert mechanics and mechanics[0].count('vinewtonrsls preonly lu mumps') == 1
    damage = mechanics[0].replace('[mechanics]', '[damage]').replace('nl_sys = mechanics', 'nl_sys = damage')
    new_mechanics = mechanics[0].replace('vinewtonrsls preonly lu mumps', 'newtonls preonly lu mumps')
    new_preconditioning = preconditioning.replace(mechanics[0], new_mechanics)
    assert new_preconditioning.endswith('[]\n')
    new_preconditioning = new_preconditioning[:-3] + damage + '[]\n'
    replace(preconditioning, new_preconditioning)

    convergence = section(text, 'Convergence')
    new_convergence = convergence
    if 'type = AcceleratedFlowMechanicsSplitConvergence' in new_convergence:
        new_convergence = new_convergence.replace('type = AcceleratedFlowMechanicsSplitConvergence',
                                                'type = DamageProjectedAcceleratedSplitConvergence')
        assert 'damage_system =' not in new_convergence
        new_convergence = new_convergence.replace('    flow_system = flow',
                                                '    damage_system = damage\n    flow_system = flow')
    else:
        assert 'type = DamageProjectedAcceleratedSplitConvergence' in new_convergence
        assert new_convergence.count('damage_system = mechanics') == 1
        new_convergence = new_convergence.replace('damage_system = mechanics', 'damage_system = damage')
    replace(convergence, new_convergence)

    outputs = section(text, 'Outputs')
    assert outputs.endswith('[]\n')
    diagnostic = ('  [three_block_cost]\n    type = PerfGraphOutput\n    level = 5\n'
                  '    heaviest_branch = true\n    heaviest_sections = 20\n  []\n')
    replace(outputs, outputs[:-3] + diagnostic + '[]\n')
    restored = text
    for old, new in reversed(changes):
        assert restored.count(new) == 1
        restored = restored.replace(new, old)
    assert restored == before
    return text, changes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', required=True)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    evidence = Path('validation/evidence/reference-model')
    source_path = evidence / (args.source + '.json')
    source = checked(source_path)
    assert source['all_ranks_library_verified'] and source['library_unchanged']
    assert source['parameters']['mpi_ranks'] == 1
    original = Path(source['command'][source['command'].index('-i') + 1])
    assert sha(original) == source['input_sha256']
    target_path = evidence / 'KGD-loaded-propagation-split-advance-r1.json'
    target = checked(target_path)
    assert target['all_ranks_library_verified'] and target['library_unchanged']
    app = Path(target['parameters']['app']).resolve()
    library = app.parent / 'lib/libfour_phase_fracture-opt.so.0'
    assert sha(library) == target['library_sha256']
    old_app = Path(source['parameters']['app']).resolve().parent
    sources = [p for folder in ('src', 'include') for p in (old_app / folder).rglob('*')
               if p.is_file() and p.suffix in ('.C', '.h')]
    assert len(sources) >= 81
    paths = [Path(__file__), source_path, target_path, original, app, library,
             Path('validation/three_block_split_traceability.yml')]
    for old in sources:
        new = app.parent / old.relative_to(old_app)
        assert sha(old) == sha(new), old
        paths += [old, new]
    text, changes = render(original.read_text())
    runtime = Path('.agent-runtime/reference-model/wilson-landis') / args.name
    output = evidence / (args.name + '-input.json')
    assert not runtime.exists() and not output.exists()
    runtime.mkdir()
    deck = runtime / 'flow.i'
    deck.write_text(text)
    parameters = dict(source['parameters'], name=args.name, app=str(app))
    control = runtime / 'input-control.json'
    control.write_text(json.dumps(dict(parameters=parameters, input_sha256=sha(deck),
        source_execution=str(source_path), diagnostic_only=True), indent=2) + '\n')
    paths += [deck, control]
    result = dict(scope=__doc__, input_prepared=True, application_executed=False,
                  case=args.name, source_case=args.source, parameters=parameters,
                  input=str(deck), input_sha256=sha(deck), library_sha256=sha(library),
                  original_source_files_unchanged=len(sources),
                  input_changes_exactly_reversible=True,
                  input_change_pairs=[dict(before=a, after=b) for a, b in changes],
                  physical_equations_and_time_step_unchanged=True,
                  exact_Lee_Wheeler_algorithm=False, production_adoption_verified=False,
                  full_KGD_agreement_verified=False,
                  bindings={str(p): sha(p) for p in paths})
    output.write_text(json.dumps(result, indent=2) + '\n')
    print(output)


if __name__ == '__main__':
    main()
