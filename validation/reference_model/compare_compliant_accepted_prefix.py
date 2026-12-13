"""Compare a successful tolerance control with accepted states of a failed run.

The reference execution keeps its failed status. Only its recorded, saved
accepted states are eligible for comparison. Retain the native restart field
gate; this comparison does not replace independent mass, work or domain audits.
"""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
from netCDF4 import Dataset, chartostring


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('reference')
    parser.add_argument('case')
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    evidence = Path('validation/evidence/reference-model')
    output = evidence/(args.name+'.json')
    assert not output.exists()
    receipts = [evidence/(name+'.json') for name in [args.reference, args.case]]
    runs = [json.loads(path.read_text()) for path in receipts]
    sha = lambda path: hashlib.sha256(Path(path).read_bytes()).hexdigest()
    assert runs[0]['exit_code'] != 0 and runs[1]['exit_code'] == 0
    for run in runs:
        assert run['all_ranks_library_verified']
        for path, digest in run['bindings'].items():
            assert sha(path) == digest, path
        params = run['parameters']
        assert params['grain_compliance_choice'] == 'physical'
        assert params['beta_s'] == 1/params['material']['K_s']
    assert runs[0]['library_sha256'] == runs[1]['library_sha256']
    for key in ['material', 'gas', 'rate', 'dt', 'source_start_time',
                'well_half_width', 'quadrature_order', 'condense_solid_velocity',
                'pressure_jump_evaluation', 'native_restart_from',
                'native_checkpoint_base', 'start_time']:
        assert runs[0]['parameters'][key] == runs[1]['parameters'][key], key
    fields = [Path('build/reference-model')/(name+'.e')
              for name in [args.reference, args.case]]
    errors, counters = {}, {}
    with Dataset(fields[0]) as reference, Dataset(fields[1]) as current:
        for key in ['connect1', 'coordx', 'coordy']:
            np.testing.assert_array_equal(reference[key][:], current[key][:])
        times = np.asarray(current['time_whole'][:])
        reference_times = np.asarray(reference['time_whole'][:])
        for dataset_times, run in zip([reference_times, times], runs):
            accepted = np.asarray([float(row['time']) for row in run['history']])
            np.testing.assert_allclose(dataset_times, accepted, rtol=0, atol=1e-12)
            assert np.all(np.diff(dataset_times) > 0)
        assert reference_times[-1] < runs[0]['parameters']['end']
        assert abs(times[-1]-runs[1]['parameters']['end']) < 1e-12
        selected = [int(np.argmin(abs(reference_times-value))) for value in times]
        np.testing.assert_allclose(reference_times[selected], times, rtol=0, atol=1e-12)
        assert len(times) >= 2
        for key in ['name_nod_var', 'name_elem_var', 'name_glo_var']:
            np.testing.assert_array_equal(reference[key][:], current[key][:])
        for key in current.variables:
            if not key.startswith(('vals_nod_var', 'vals_elem_var', 'vals_glo_var')):
                continue
            first, second = reference[key][selected], current[key][:]
            for values in [first, second]:
                assert not np.any(np.ma.getmaskarray(values)), key
                assert np.all(np.isfinite(values)), key
            if key == 'vals_glo_var':
                names = list(chartostring(current['name_glo_var'][:]))
                for index, name in enumerate(names):
                    u, v = np.asarray(first)[:, index], np.asarray(second)[:, index]
                    if name in ['linear_iterations', 'nonlinear_iterations']:
                        counters[name] = dict(reference=u.tolist(), current=v.tolist())
                    else:
                        errors['global_'+name] = float(np.max(abs(u-v)))
            else:
                errors[key] = float(np.max(abs(np.asarray(first)-np.asarray(second))))
    maximum = max(errors.values())
    passed = maximum < 5e-11
    paths = [Path(__file__), *receipts, *fields]
    result = dict(scope=__doc__, passed=passed, reference=args.reference,
                  case=args.case, source_execution_exit_code=runs[0]['exit_code'],
                  source_execution_receipt_unchanged=True,
                  reference_full_requested_interval_complete=False,
                  candidate_execution_exit_code=runs[1]['exit_code'],
                  times=times.tolist(), absolute_gate=5e-11,
                  maximum_absolute_field_difference=maximum,
                  field_errors=errors, solver_counters=counters,
                  independent_mass_work_domain_gates_established=False,
                  propagation_verified=False,
                  bindings={str(path): sha(path) for path in paths})
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(output, passed, maximum, flush=True)
    assert passed


if __name__ == '__main__':
    main()
