"""Verify a partial fine history before extending its matched coarse trajectory.

Retain the previously matched full history and append only the fine accepted
times beyond it. Compare independent fine unknowns in every overlapping state.
This creates a time schedule, not a merged field or native recovery file.
"""
from pathlib import Path
import argparse
import json
import numpy as np
from netCDF4 import Dataset, chartostring
from verify_kgd_bracket_prefix import checked, sha


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--coarse-source', required=True)
    parser.add_argument('--fine-partial', required=True)
    parser.add_argument('--previous-comparison', required=True)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    evidence = Path('validation/evidence/reference-model')
    output = evidence / (args.name + '.json')
    assert not output.exists()
    paths = [Path(__file__)]

    def read(name):
        path = evidence / (name + '.json')
        result = checked(path)
        paths.append(path)
        return result

    previous = read(args.previous_comparison)
    assert previous['passed'] and previous['all_inherited_normalized_time_schedules_match']
    assert previous['same_loaded_library']
    assert previous['records'][0]['case'] == args.coarse_source
    fine_prefix = previous['records'][1]['case']
    runs = {}
    for case in [args.coarse_source, fine_prefix, args.fine_partial]:
        run = read(case)
        assert run['exit_code'] == 0 and run['all_ranks_library_verified']
        suite = read(case + '-constraint-audits-r3-execution')
        assert suite['passed'] and suite['physical_tolerances_unchanged']
        assert len(suite['stages']) == 6
        for stage in suite['stages']:
            path = Path(stage['receipt'])
            assert checked(path)['passed']
            paths.append(path)
        runs[case] = run
    assert len({run['library_sha256'] for run in runs.values()}) == 1
    keys = ['G', 'K', 'K_s', 'Gc', 'ell_s', 'reference_solid_fraction', 'beta_s',
            'opening_scale', 'time_scale', 'radius', 'core_half_width', 'core_height',
            'cutoff_stretch', 'printed_trace', 'apparent_viscosity_geometry']
    for key in keys:
        assert len({run['parameters'][key] for run in runs.values()}) == 1, key
    assert runs[fine_prefix]['parameters']['spacing'] == runs[args.fine_partial]['parameters']['spacing']
    base = Path('build/reference-model/wilson-landis')
    fields = {case: base / (case + '.e') for case in runs}
    paths.extend(fields.values())
    for case, field in fields.items():
        assert sha(field) == runs[case]['bindings'][str(field)]
    with Dataset(fields[args.coarse_source]) as coarse, Dataset(fields[fine_prefix]) as old, Dataset(fields[args.fine_partial]) as partial:
        coarse_times = np.asarray(coarse['time_whole'][:], float)
        old_times = np.asarray(old['time_whole'][:], float)
        partial_times = np.asarray(partial['time_whole'][:], float)
        np.testing.assert_array_equal(coarse_times, old_times)
        for key in ['coordx', 'coordy', 'connect1']:
            np.testing.assert_array_equal(old[key][:], partial[key][:], err_msg=key)
        corners = np.unique(np.asarray(partial['connect1'][:, :4], int) - 1)
        bulk_nodes = np.unique(np.asarray(partial['connect1'][:], int) - 1)
        decode = lambda array: list(chartostring(array))
        old_nodal, new_nodal = [decode(f['name_nod_var'][:]) for f in [old, partial]]
        old_cell, new_cell = [decode(f['name_elem_var'][:]) for f in [old, partial]]
        old_global, new_global = [decode(f['name_glo_var'][:]) for f in [old, partial]]
        scalar_names = [name for name in old_global if name in ['pressure_gauge', 'normal_reaction_w']
                        or name.startswith('amplitudes_')]
        assert scalar_names and set(scalar_names).issubset(new_global)
        overlap = []
        for index, time in enumerate(partial_times):
            if time > old_times[-1]:
                continue
            matches = np.flatnonzero(old_times == time)
            assert len(matches) == 1
            previous_index = int(matches[0])
            errors = {}
            for name in ['ux', 'uy', 'qx', 'qy', 'd', 'pw']:
                nodes = corners if name in ['d', 'pw'] else bulk_nodes
                a = np.ma.asarray(old[f'vals_nod_var{old_nodal.index(name) + 1}'][previous_index])[nodes]
                b = np.ma.asarray(partial[f'vals_nod_var{new_nodal.index(name) + 1}'][index])[nodes]
                assert not np.ma.getmaskarray(a).any() and not np.ma.getmaskarray(b).any()
                np.testing.assert_array_equal(a, b, err_msg=f'{name}, time {time}')
                errors[name] = float(np.max(abs(a - b)))
            name = 'pressure_cell'
            a = old[f'vals_elem_var{old_cell.index(name) + 1}eb1'][previous_index]
            b = partial[f'vals_elem_var{new_cell.index(name) + 1}eb1'][index]
            np.testing.assert_array_equal(a, b, err_msg=f'{name}, time {time}')
            for name in scalar_names:
                a = old['vals_glo_var'][previous_index, old_global.index(name)]
                b = partial['vals_glo_var'][index, new_global.index(name)]
                np.testing.assert_array_equal(a, b, err_msg=f'{name}, time {time}')
            assert 'normal_reaction_w' in old_cell and 'normal_reaction_w' in new_cell
            boundary_keys = [key for key in old.variables
                             if key.startswith(f'vals_elem_var{old_cell.index("normal_reaction_w") + 1}eb')]
            assert boundary_keys
            for key in boundary_keys:
                block = key.split('eb')[-1]
                target_key = f'vals_elem_var{new_cell.index("normal_reaction_w") + 1}eb{block}'
                assert target_key in partial.variables
                np.testing.assert_array_equal(old[key][previous_index], partial[target_key][index],
                                              err_msg=f'normal_reaction_w, block {block}, time {time}')
            overlap.append(dict(time=float(time), old_state=previous_index, partial_state=index,
                                independent_nodal_differences=errors, enrichment_and_scalars_exact=True, boundary_reaction_exact=True))
        assert overlap and overlap[-1]['time'] == old_times[-1]
        appended = partial_times[partial_times > old_times[-1]]
        assert len(appended) > 0
        expected = np.concatenate([coarse_times, appended])
        assert np.all(np.diff(expected) > 0)
        np.testing.assert_array_equal(expected[-len(partial_times):], partial_times)
    result = dict(scope=__doc__, passed=True, coarse_source_case=args.coarse_source,
                  fine_prefix_case=fine_prefix, fine_partial_case=args.fine_partial,
                  previous_matched_comparison=args.previous_comparison,
                  old_physical_times=coarse_times.tolist(), partial_physical_times=partial_times.tolist(),
                  expected_physical_times=expected.tolist(), shared_states=overlap,
                  inherited_states=len(coarse_times), new_advances=len(appended),
                  fine_unloaded_reference_case=fine_prefix,
                  no_fields_interpolated_or_merged=True, no_native_checkpoint_created=True,
                  full_KGD_agreement_verified=False,
                  bindings={str(path): sha(path) for path in paths})
    output.write_text(json.dumps(result, indent=2) + '\n')
    print(output, len(coarse_times), len(appended), len(expected), flush=True)


if __name__ == '__main__':
    main()
