"""Prepare a zero-advance single-water Exodus field-initialization control.

This is a fresh initial-value problem, not a native checkpoint restart.
Do not use the result for propagation until an actual advance, all physical
audits and a new native readback have separately qualified the method.
"""
from pathlib import Path
import argparse
import copy
import json
import re

import numpy as np
from netCDF4 import Dataset, chartostring
from verify_kgd_bracket_prefix import checked, sha
from compare_joint_startup_scales import section


def blocks(text, title):
    body = section(text, title)
    return {m[0]: '  [' + m[0] + ']\n' + m[1]
            for m in re.findall(r'^  \[([^\]\n]+)\]\n(.*?^  \[\]\n)', body, re.M | re.S)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source')
    parser.add_argument('--name', required=True)
    parser.add_argument('--index', type=int, default=-1)
    parser.add_argument('--ranks', type=int, required=True)
    parser.add_argument('--cpus', type=int, nargs='+', required=True)
    args = parser.parse_args()
    assert args.ranks == len(args.cpus) == len(set(args.cpus))
    E = Path('validation/evidence/reference-model')
    B = Path('build/reference-model/wilson-landis')
    source_path = E / (args.source + '.json')
    source = checked(source_path)
    assert source['exit_code'] == 0 and source['all_ranks_library_verified']
    suite_path = E / (args.source + '-constraint-audits-r3-execution.json')
    suite = checked(suite_path)
    assert suite['passed'] and suite['physical_tolerances_unchanged']
    assert len(suite['stages']) == 6
    parameters = copy.deepcopy(source['parameters'])
    assert parameters['beta_s'] == parameters['water_bulk'] == 0
    assert parameters['material_interface'] == 'one_solid_s_g_w'
    field = B / (args.source + '.e')
    assert sha(field) == source['bindings'][str(field)]
    with Dataset(field) as f:
        count = len(f['time_whole'])
        index = args.index % count
        assert 0 < index < count
        time = float(f['time_whole'][index])
        names = list(chartostring(f['name_glo_var'][:]))
        global_values = dict(zip(names, np.asarray(f['vals_glo_var'][index])))
        nodal = set(chartostring(f['name_nod_var'][:]))
        elemental = set(chartostring(f['name_elem_var'][:]))
    original = Path(source['command'][source['command'].index('-i') + 1])
    assert sha(original) == source['input_sha256']
    before = original.read_text()
    text = before
    problem = section(before, 'Problem')
    assert 'allow_initial_conditions_with_restart' not in problem
    scalar_permission = problem[:-3] + '  allow_initial_conditions_with_restart = true\n[]\n'
    text = text.replace(problem, scalar_permission)
    text = text.replace(section(before, 'Mesh'), '[Mesh]\n  [fields]\n'
        '    type = FileMeshGenerator\n    file = ' + str(field.resolve()) + '\n'
        '    use_for_exodus_restart = true\n  []\n[]\n')
    variables = blocks(before, 'Variables')
    assert set(variables) == {'ux', 'uy', 'qx', 'qy', 'd', 'pw',
        'pressure_cell', 'normal_reaction_w', 'pressure_gauge', 'amplitudes'}
    imported = []
    for title in ['Variables', 'AuxVariables']:
        objects = blocks(before, title)
        updated = []
        for name, block in objects.items():
            if name not in ['pressure_gauge', 'amplitudes']:
                assert name in nodal | elemental, name
                assert 'initial_condition' not in block and 'initial_from_file' not in block
                block = block[:-5] + ('    initial_from_file_var = ' + name + '\n'
                    '    initial_from_file_timestep = ' + str(index + 1) + '\n  []\n')
                imported.append(name)
            updated.append(block)
        text = text.replace(section(before, title), '[' + title + ']\n' + ''.join(updated) + '[]\n')
    amplitudes = [float(global_values['amplitudes_' + str(i)]) for i in range(9)]
    gauge = float(global_values['pressure_gauge'])
    scalar_ics = ("[ICs]\n  [amplitudes]\n    type = ScalarComponentIC\n    variable = amplitudes\n"
        "    values = '" + ' '.join(format(value, '.17g') for value in amplitudes) + "'\n  []\n"
        "  [gauge]\n    type = ScalarComponentIC\n    variable = pressure_gauge\n"
        "    values = '" + format(gauge, '.17g') + "'\n  []\n[]\n")
    text = text.replace(section(before, 'ICs'), scalar_ics)
    executioner = section(before, 'Executioner')
    changed, total = re.subn(r'^  end_time = .*$', '  end_time = ' + repr(time), executioner, flags=re.M)
    assert total == 1 and '  start_time =' not in changed and '  num_steps =' not in changed
    changed = changed.replace('[Executioner]\n', '[Executioner]\n  start_time = ' + repr(time) +
        '\n  num_steps = 0\n', 1)
    text = text.replace(executioner, changed)
    for title in ['Materials', 'Kernels', 'DGKernels', 'BCs', 'Bounds',
                  'ScalarKernels', 'DiracKernels', 'UserObjects', 'AuxKernels',
                  'Functions', 'Postprocessors', 'Dampers', 'Outputs']:
        assert section(text, title) == section(before, title), title
    assert 'restart_file_base' not in text
    root = Path('.agent-runtime/reference-model/wilson-landis') / args.name
    output = E / (args.name + '-input.json')
    assert not root.exists() and not output.exists()
    root.mkdir()
    deck = root / 'flow.i'
    deck.write_text(text)
    parameters.update(name=args.name, stage='portable_initialization_control',
        fresh_Exodus_initialization=True, native_checkpoint_recovery_used=False,
        selected_source_state=index, selected_source_time=time,
        mpi_ranks=args.ranks, start=time, end=time, zero_new_advances_required=True)
    paths = [Path(__file__), source_path, suite_path, field, original, deck,
        Path('.agent-runtime/moose/framework/src/actions/CopyNodalVarsAction.C'),
        Path('.agent-runtime/moose/framework/src/systems/SystemBase.C')]
    output.write_text(json.dumps(dict(scope=__doc__, input_prepared=True,
        source_case=args.source, selected_source_index=index, selected_time=time,
        scalar_IC_permission_required_by_framework=True,
        field_IC_overrides_added=False, native_rank_count_guard_changed=False,
        source_MPI_ranks=source['parameters']['mpi_ranks'], target_MPI_ranks=args.ranks,
        imported_field_variables=imported, scalar_values=dict(amplitudes=amplitudes, pressure_gauge=gauge),
        deck=str(deck), parameters=parameters, cpus=args.cpus,
        physical_advance_qualified=False, production_owners_changed=False,
        model_and_spatial_operators_unchanged=True,
        first_step_predictor_history_not_restored=True,
        future_actual_overlap_and_all_physical_gates_required=True,
        bindings={str(path): sha(path) for path in paths}), indent=2) + '\n')
    print(output, flush=True)


if __name__ == '__main__':
    main()
