"""Assemble the closed restart overlap while retaining input-text metadata.

The original r3 record failed on Exodus info_records, which embeds a different
input deck. Preserve it. Check all physical static arrays and saved fields,
retain both metadata arrays in their original files, and make a new derived
history for independent physical audits. No application is executed here.
"""
from pathlib import Path
import copy
import csv
import json
import shutil

import numpy as np
from netCDF4 import Dataset
from verify_kgd_bracket_prefix import checked, sha


def main():
    E = Path('validation/evidence/reference-model')
    B = Path('build/reference-model/wilson-landis')
    failed_path = E / 'KGD-matched-history-fracture-restart-overlap-r3.json'
    failed = checked(failed_path)
    assert not failed['passed'] and 'info_records' in failed['error']
    assert len(failed['runs']) == 2
    for run in failed['runs']:
        assert run['exit_code'] == 0 and run['resource_guard'] is None
        assert run['all_ranks_library_verified']
    assert all(v == 0 for v in failed['zero_advance_comparison']['solution_field_differences'].values())
    assert all(v == 0 for v in failed['overlap_comparison']['initial_solution_field_differences'].values())
    assert max(failed['overlap_comparison']['solution_field_differences'].values()) < 5e-11
    source_name = 'KGD-coarse-fine-history-through0p09002-r2'
    source_path = E / (source_name + '.json')
    source = checked(source_path)
    suite_path = E / (source_name + '-constraint-audits-r3-execution.json')
    suite = checked(suite_path)
    assert suite['passed'] and suite['physical_tolerances_unchanged']
    for row in suite['stages']:
        assert checked(row['receipt'])['passed']
    case = 'KGD-matched-history-fracture-restart-overlap-assembled-r1'
    out = E / (case + '.json')
    base = B / case
    assert not out.exists() and not base.with_suffix('.e').exists()
    source_field = B / (source_name + '.e')
    raw = B / 'KGD-matched-history-fracture-restart-overlap-r3-raw.e'
    partial = B / 'KGD-matched-history-fracture-restart-overlap-r3.e'
    archive = Path('.archive/KGD-restart-overlap-metadata-finalization-20261210-r1')
    archive.mkdir(exist_ok=False)
    for path in [failed_path, partial]:
        shutil.copyfile(path, archive / path.name)
        assert sha(path) == sha(archive / path.name)
    metadata = {}
    with Dataset(source_field) as left, Dataset(raw) as right:
        assert set(left.variables) == set(right.variables)
        assert len(left['time_whole']) == 15 and len(right['time_whole']) == 2
        np.testing.assert_array_equal(left['time_whole'][-2:], right['time_whole'][:])
        for key, variable in left.variables.items():
            if 'time_step' in variable.dimensions:
                assert variable.dimensions[0] == 'time_step'
                np.testing.assert_array_equal(np.ma.getmaskarray(variable[-2:]),
                                              np.ma.getmaskarray(right[key][:]))
            elif key in ['info_records', 'qa_records']:
                metadata[key] = dict(source_shape=variable.shape, raw_shape=right[key].shape,
                    source_array_sha256=__import__('hashlib').sha256(variable[:].tobytes()).hexdigest(),
                    raw_array_sha256=__import__('hashlib').sha256(right[key][:].tobytes()).hexdigest(),
                    retained_separately=True)
            else:
                np.testing.assert_array_equal(variable[:], right[key][:], err_msg=key)
    shutil.copyfile(source_field, base.with_suffix('.e'))
    with Dataset(base.with_suffix('.e'), 'a') as combined, Dataset(raw) as right:
        for key, variable in combined.variables.items():
            if 'time_step' in variable.dimensions:
                variable[-1] = right[key][-1]
    with Dataset(source_field) as left, Dataset(base.with_suffix('.e')) as combined, Dataset(raw) as right:
        for key, variable in left.variables.items():
            if 'time_step' in variable.dimensions:
                np.testing.assert_array_equal(variable[:-1], combined[key][:-1], err_msg=key)
                np.testing.assert_array_equal(right[key][-1], combined[key][-1], err_msg=key)
            else:
                np.testing.assert_array_equal(variable[:], combined[key][:], err_msg=key)
    with source_field.with_suffix('.csv').open() as stream:
        reader = csv.DictReader(stream)
        columns, rows = reader.fieldnames, list(reader)
    with raw.with_suffix('.csv').open() as stream:
        reader = csv.DictReader(stream)
        assert reader.fieldnames == columns
        new_rows = list(reader)
    assert len(rows) == 15 and len(new_rows) == 2
    with base.with_suffix('.csv').open('x') as stream:
        writer = csv.DictWriter(stream, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows[:-1] + new_rows[-1:])
    execution = failed['runs'][1]
    command = execution['command']
    deck = Path(command[command.index('-i') + 1])
    parameters = copy.deepcopy(source['parameters'])
    parameters.update(name=case, native_restart_used=True, native_restart_from=source_name,
        native_restart_start_step=13, combined_history_inherited_states=14,
        execution_wall_limit_seconds=3600, zero_advance_wall_limit_seconds=300,
        expected_new_advances=1, mpi_entrypoint_source=str(Path(__file__).resolve()))
    native = Path(str(raw.with_suffix('')) + '_cp') / '0001'
    native_files = [p for group in native.parent.glob(native.name + '-*')
                    for p in group.rglob('*') if p.is_file()]
    assert native_files
    paths = [Path(__file__), failed_path, source_path, suite_path, source_field,
        source_field.with_suffix('.csv'), raw, raw.with_suffix('.csv'), deck,
        base.with_suffix('.e'), base.with_suffix('.csv'), *native_files,
        *archive.iterdir()]
    record = dict(scope=__doc__, passed=True, parameters=parameters, command=command,
        exit_code=execution['exit_code'], resource_guard=None,
        all_ranks_library_verified=True, observed_rank_processes=execution['observed_rank_processes'],
        input_sha256=sha(deck), library_sha256=source['library_sha256'],
        library_unchanged=True, history=rows[:-1] + new_rows[-1:],
        exact_prescribed_history_verified=True, raw_fields=str(raw),
        native_checkpoint_path=str(native.resolve()), native_displayed_step=1,
        combined_history_endpoint_index=14, native_endpoint_replay_qualified=False,
        physical_static_arrays_exact=True, inherited_prefix_exact=True,
        final_arrays_and_masks_equal_actual_raw_output=True,
        informational_metadata=metadata, combined_information_records_from_source=True,
        original_failed_record_preserved=True, original_source_unchanged=all(
            sha(p) == h for p, h in source['bindings'].items()),
        own_six_physical_audits_required=True, fracture_restart_qualified=False,
        full_KGD_validation=False, bindings={str(p): sha(p) for p in paths})
    assert record['original_source_unchanged']
    out.write_text(json.dumps(record, indent=2) + '\n')
    print(out, flush=True)


if __name__ == '__main__':
    main()
