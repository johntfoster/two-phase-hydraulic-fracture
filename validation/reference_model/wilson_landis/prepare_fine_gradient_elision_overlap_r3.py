"""Prepare one fine benchmark advance using only an unused-calculation change.

Require the original fine advance and every physical audit first. Freeze its
independently prepared native start. Retain its original timestepper exactly;
compare the actual saved times, original nonlinear tolerances and physical rows.
No production adoption follows from preparation or successful execution alone.
"""
from pathlib import Path
import argparse
import json
import re
import shutil

import numpy as np
from netCDF4 import Dataset

from verify_kgd_bracket_prefix import checked, sha
from kgd_actual_mesh_metadata import measured_metadata, dependencies


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--baseline', required=True)
    parser.add_argument('--name', required=True)
    a = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    B = Path('build/reference-model/wilson-landis')
    baseline_path = E / (a.baseline + '.json')
    baseline = checked(baseline_path)
    assert baseline['exit_code'] == 0 and baseline['all_ranks_library_verified']
    audit_path = E / (a.baseline + '-constraint-audits-r3-execution.json')
    audit = checked(audit_path)
    assert audit['passed'] and audit['physical_tolerances_unchanged']
    assert {r['label'] for r in audit['stages']} == {
        'common-damage', 'damage-history', 'mass', 'admissibility', 'work', 'matrix-storage'}
    paths = [Path(__file__), baseline_path, audit_path, *dependencies()]
    for row in audit['stages']:
        assert row['exit_code'] == 0 and checked(row['receipt'])['passed']
        paths.append(Path(row['receipt']))
    p = dict(baseline['parameters'])
    source_case = p['native_recovery_from']
    source_path = E / (source_case + '.json')
    source = checked(source_path)
    assert source['exit_code'] == 0 and source['all_ranks_library_verified']
    assert p['mpi_ranks'] == source['parameters']['mpi_ranks'] == 1
    assert p['spacing'] == .2 and p['core_half_width'] == 40
    assert p['beta_s'] == 0 and p['nl_abs_tol'] == 1e-12
    assert p['prepared_case'] == source['parameters']['prepared_case']
    source_fields = B / (source_case + '.e')
    baseline_fields = B / (a.baseline + '.e')
    with Dataset(source_fields) as f:
        initial_times = np.asarray(f['time_whole'][:], float)
    with Dataset(baseline_fields) as f:
        times = np.asarray(f['time_whole'][:], float)
    assert len(initial_times) == 2 and len(times) == 3
    np.testing.assert_array_equal(times[:2], initial_times)
    assert times[0] == 0 and np.all(np.diff(times) > 0)
    assert baseline['library_sha256'] == source['library_sha256'] == (
        'f79f04a964e664433c6c673316f7dcf7b783399ac11807743939f6bba34284a5')
    app = Path('.agent-runtime/fraction-gradient-elision-cohort-r2/moose_app/four_phase_fracture-opt').resolve()
    library = app.parent / 'lib/libfour_phase_fracture-opt.so.0'
    target_hash = 'c9da357938612ff358132c3dc45de695a745f98daf73c3b662e35a6c8ddc1358'
    assert sha(library) == target_hash
    compatibility = E / 'unused-fraction-gradient-historical-native-compatibility-r1.json'
    assert checked(compatibility)['passed']
    mapping_path = Path('provenance/native-unused-gradient-historical-source-map-20261207-r1.json')
    mapping = json.loads(mapping_path.read_text())
    old_app = Path(source['parameters']['app']).resolve()
    changed = []
    for relative, digest in mapping['source_bindings'].items():
        left, right = old_app.parent / relative, app.parent / relative
        assert sha(left) == digest and sha(right) == mapping['modified_bindings'][relative]
        paths += [left, right]
        if digest != mapping['modified_bindings'][relative]:
            changed.append(relative)
    assert set(changed) == {'src/materials/ADReferenceDamageEnergy.C', 'include/materials/ADReferenceDamageEnergy.h'}
    extras = set(mapping['modified_bindings']) - set(mapping['source_bindings'])
    assert extras == set(mapping['added_uninstantiated_objects'])
    for relative in extras:
        path = app.parent / relative
        assert sha(path) == mapping['modified_bindings'][relative]
        paths.append(path)
    original = Path(baseline['command'][baseline['command'].index('-i') + 1])
    before = original.read_text()
    assert '    brinkman_shear = wilson_landis_flux_gradient\n' in before
    gradient = '    fraction_gradient_property = fracture_water_fraction_gradient\n'
    marker = '    type = ADReferenceDamageEnergy\n'
    assert before.count(gradient) == before.count(marker) == 1
    assert 'compute_fraction_gradients' not in before and '  num_steps = ' not in before
    text = before.replace(gradient, '').replace(marker, marker + '    compute_fraction_gradients = false\n')
    restored = text.replace('    compute_fraction_gradients = false\n', '')
    assert restored == before.replace(gradient, '')
    assert '    type = IterationAdaptiveDT\n' in text
    runtime = Path('.agent-runtime/reference-model/wilson-landis') / a.name
    runtime.mkdir(exist_ok=False)
    deck = runtime / 'flow.i'
    deck.write_text(text)
    cpdir = Path(str(source_fields.with_suffix('')) + '_cp')
    step = '0001'
    groups = list(cpdir.glob(step + '-*'))
    assert {g.name for g in groups} == {step + '-mesh.cpa.gz', step + '-restart-0.rd'}
    archive = Path('.archive') / (a.name + '-native-source')
    archive.mkdir(exist_ok=False)
    for group in groups:
        assert group.is_dir()
        for item in group.rglob('*'):
            if not item.is_file():
                continue
            target = archive / item.relative_to(cpdir)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(item, target)
            assert sha(target) == sha(item)
            paths.append(target)
    for suffix in ('.e', '.csv'):
        target = B / (a.name + suffix)
        assert not target.exists()
        shutil.copyfile(source_fields.with_suffix(suffix), target)
        assert sha(target) == sha(source_fields.with_suffix(suffix))
    p.update(name=a.name, app=str(app), fraction_gradient_evaluation='disabled',
        execution_wall_limit_seconds=3600, expected_saved_time_sequence=times.tolist(),
        expected_accepted_steps=2, time_stepper=p['time_stepper'],
        original_checkpoint_library_sha256=source['library_sha256'])
    paths += [source_path, source_fields, baseline_fields, original, deck, app, library,
              compatibility, mapping_path]
    record = dict(scope=__doc__, parameters=p, deck=str(deck), input_only_verified=True,
        source_execution=source_case, comparison_baseline=a.baseline,
        exact_time_history_required=True, inherited_source_fields=str(source_fields),
        native_checkpoint=str((archive / step).resolve()), optimization_overlap_control=True,
        measured_mesh_metadata=measured_metadata(p, B / (p['prepared_case'] + '.e')),
        optimization_contract=dict(source_library_sha256=source['library_sha256'],
            target_library_sha256=target_hash, app=str(app), mapping=str(mapping_path), variant='disabled'),
        actual_baseline_time_history_required=True,
        normalized_time_matching_tolerance=1e-12,
        original_physical_and_nonlinear_tolerances_retained=True,
        only_input_changes=['Destination library and unused gradient request/calculation'],
        original_time_stepper_and_executioner_retained=True,
        production_adoption_verified=False, bindings={str(p): sha(p) for p in paths})
    out = E / (a.name + '-input.json')
    assert not out.exists()
    out.write_text(json.dumps(record, indent=2) + '\n')
    print(out)


if __name__ == '__main__':
    main()
