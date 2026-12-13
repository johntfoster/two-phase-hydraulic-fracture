"""Prepare loaded KGD parity, predictor readback or split candidate inputs.

Use the completed coupled comparison's mesh, fields, physical rows, timestep
and tolerances. The predictor changes solid momentum only. This is a numerical
experiment; candidate convergence does not verify the original equations.
"""
from pathlib import Path
import argparse
import copy
import json
import re
import sys

from netCDF4 import Dataset

from compare_joint_startup_scales import section as get_section
from verify_kgd_bracket_prefix import checked, sha

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from input_file import block, section
from verify_intrinsic_pressure_input import read_parts
from flow_mechanics_split_input import convert


def replace_section(text, title, bodies):
    old = get_section(text, title)
    return text.replace(old, section(title, bodies), 1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mode', choices=['alias', 'predictor', 'advance'], required=True)
    parser.add_argument('--name', required=True)
    parser.add_argument('--app', type=Path, required=True)
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    output = E / (args.name + '-input.json')
    assert not output.exists()
    original_path = E / 'KGD-loaded-propagation-direct-advance-r1.json'
    original = checked(original_path)
    assert original['exit_code'] == 0 and original['all_ranks_library_verified']
    source = original['parameters']['restart_from']
    qualification = E / (source + '-constraint-audits-r1-execution.json')
    suite = checked(qualification)
    assert suite['passed'] and suite['case'] == source
    for row in suite['stages']:
        assert row['exit_code'] == 0 and checked(row['receipt'])['passed']
    manifest = args.app.resolve().parent.parent / 'source-manifest.json'
    cohort = checked(manifest)
    for relative, digest in cohort['original_source_files_unchanged'].items():
        assert sha(Path(cohort['source']) / relative) == digest
        assert sha(args.app.resolve().parent / relative) == digest
    for path, digest in cohort['additions'].items():
        assert sha(path) == digest
    assert cohort['material_renaming_reversed_exactly']
    deck_source = Path(original['command'][original['command'].index('-i') + 1])
    assert sha(deck_source) == original['input_sha256']
    text = deck_source.read_text()
    parts = read_parts(text)
    physical = copy.deepcopy(parts)
    material_name = next(n for n, p in parts['Materials'].items()
                         if p['type'] == 'ADReferenceDamageEnergy')
    extra = dict(parts['Materials'][material_name])
    extra['type'] = 'ADLeeWheelerDamageEnergy'
    extra['damage'] = 'd' if args.mode == 'alias' else 'lw_damage_predictor'
    parts['Materials']['lw_predicted_state'] = extra
    components = [(str(i) + str(j)) for i in range(3) for j in range(3)]
    properties = [prefix + ij for ij in components for prefix in ['fracture_P', 'lw_fracture_P']]
    parts['Materials']['lw_stress_difference'] = dict(type='ADParsedMaterial',
        property_name='lw_stress_difference_squared',
        material_property_names="'" + ' '.join(properties) + "'",
        expression="'" + '+'.join('(fracture_P'+ij+'-lw_fracture_P'+ij+')^2'
                                   for ij in components) + "'", block='domain')
    for name, p in parts['Kernels'].items():
        if p['type'] == 'ADFractureMixtureMomentum':
            p['type'] = 'ADLeeWheelerMomentum'
    for title in ['Materials', 'Kernels']:
        text = replace_section(text, title, [block(n, p) for n, p in parts[title].items()])
    text = text.replace('type = FractureProblem', 'type = LeeWheelerProblem', 1)
    assert 'type = LeeWheelerProblem' in text
    source_field = Path('build/reference-model/wilson-landis') / (source + '.e')
    with Dataset(source_field) as f:
        times = f['time_whole'][:]
        old_step = float(times[-1] - times[-2])
        frame_count = len(times)
    start, dt = original['parameters']['start'], original['parameters']['dt']
    assert start == float(times[-1])
    predictor_ratio = dt / old_step
    if args.mode != 'alias':
        aux = get_section(text, 'AuxVariables')
        additions = [block(n, dict(family='LAGRANGE', order='FIRST', block='domain'))
                     for n in ['lw_damage_previous', 'lw_damage_older', 'lw_damage_predictor']]
        text = text.replace(aux, aux[:-3] + '\n' + '\n'.join(additions) + '\n[]\n', 1)
        objects = []
        for label, frame in [('previous', frame_count), ('older', frame_count - 1)]:
            objects.append(block('lw_history_' + label, dict(type='SolutionUserObject',
                mesh=str(source_field.resolve()), system_variables='d', timestep=frame,
                nodal_variable_order='SECOND')))
        uo = get_section(text, 'UserObjects')
        text = text.replace(uo, uo[:-3] + '\n' + '\n'.join(objects) + '\n[]\n', 1)
        aux = get_section(text, 'AuxKernels')
        additions = [block('lw_copy_' + label, dict(type='SolutionAux',
            variable='lw_damage_' + label, from_variable='d', solution='lw_history_' + label,
            execute_on='INITIAL', block='domain')) for label in ['previous', 'older']]
        additions.append(block('lw_predictor', dict(type='ParsedAux',
            variable='lw_damage_predictor', coupled_variables="'lw_damage_previous lw_damage_older'",
            expression="'min(1,max(0,lw_damage_previous+" + repr(predictor_ratio) +
                '*(lw_damage_previous-lw_damage_older)))' + "'",
            execute_on='INITIAL', block='domain')))
        text = text.replace(aux, aux[:-3] + '\n' + '\n'.join(additions) + '\n[]\n', 1)
    pp = get_section(text, 'Postprocessors')
    addition = block('lw_stress_difference_squared', dict(type='ADElementIntegralMaterialProperty',
        mat_prop='lw_stress_difference_squared', block='domain', execute_on="'INITIAL TIMESTEP_END'"))
    text = text.replace(pp, pp[:-3] + '\n' + addition + '\n[]\n', 1)
    if args.mode == 'advance':
        text, partition = convert(text, 2.8)
        text = text.replace('type = FlowMechanicsSplitConvergence',
                            'type = LeeWheelerSplitConvergence')
    else:
        text, count = re.subn(r'^  end_time = .*$', '  end_time = ' + repr(start), text, flags=re.M)
        assert count == 1
        partition = None
    after = read_parts(text)
    # Existing constitutive inputs and all flow/damage kernels remain exact.
    for name, p in physical['Materials'].items():
        assert after['Materials'][name] == p
    for name, p in physical['Kernels'].items():
        changed = dict(after['Kernels'][name])
        if p['type'] == 'ADFractureMixtureMomentum':
            assert changed.pop('type') == 'ADLeeWheelerMomentum'
            expected = dict(p); expected.pop('type')
            assert changed == expected
        else:
            assert changed == p
    for title in ['DGKernels', 'BCs', 'Bounds', 'ScalarKernels', 'DiracKernels', 'Mesh']:
        assert get_section(text, title) == get_section(deck_source.read_text(), title), title
    runtime = Path('.agent-runtime/reference-model/wilson-landis') / args.name
    runtime.mkdir(exist_ok=False)
    deck = runtime / 'flow.i'
    deck.write_text(text)
    params = copy.deepcopy(original['parameters'])
    params.update(name=args.name, app=str(args.app.resolve()),
        mpi_entrypoint_source=str(Path(__file__).resolve()),
        end=start + dt if args.mode == 'advance' else start,
        extrapolated_solid_momentum=args.mode != 'alias',
        predictor_domain_treatment='bounded auxiliary only; accepted damage unchanged',
        previous_accepted_step=old_step, predictor_ratio=predictor_ratio,
        split_partition=partition, original_coupled_equations_qualified=False,
        scientific_equations_changed=False,
        temporal_momentum_approximation=args.mode != 'alias')
    result = dict(scope=__doc__, prepared=True, application_executed=False, mode=args.mode,
        deck=str(deck), deck_sha256=sha(deck), parameters=params,
        source=source, actual_history_frames=[frame_count - 1, frame_count],
        all_original_material_parameters_and_flow_damage_rows_unchanged=True,
        production_adoption=False, bindings={str(p): sha(p) for p in [Path(__file__),
            Path('validation/lee_wheeler_extrapolated_momentum_traceability.yml'),
            original_path, qualification, manifest, source_field, deck_source, deck]})
    output.write_text(json.dumps(result, indent=2) + '\n')
    print(output, flush=True)


if __name__ == '__main__':
    main()
