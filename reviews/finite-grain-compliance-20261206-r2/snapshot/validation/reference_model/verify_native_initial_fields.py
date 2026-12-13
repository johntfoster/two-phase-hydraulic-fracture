"""Compare native initial nodal and elemental fields with the source endpoint.

Use the existing absolute native-transfer gate without interpolating the mesh.
This tests checkpoint initialization; subsequent mass and work audits are
required separately. Global postprocessors and iteration counters are outside
this field-transfer comparison.
"""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
from netCDF4 import Dataset


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source'); parser.add_argument('case'); parser.add_argument('--name', required=True)
    args = parser.parse_args(); evidence = Path('validation/evidence/reference-model')
    output = evidence/(args.name+'.json'); assert not output.exists()
    receipts = [evidence/(name+'.json') for name in [args.source, args.case]]
    runs = [json.loads(path.read_text()) for path in receipts]
    sha = lambda path: hashlib.sha256(Path(path).read_bytes()).hexdigest()
    for record in runs:
        assert record['exit_code'] == 0 and record['all_ranks_library_verified']
        for path, digest in record['bindings'].items():
            assert sha(path) == digest, path
    assert runs[1]['parameters']['native_restart_from'] == args.source
    assert runs[1]['parameters']['native_restart_receipt_sha256'] == sha(receipts[0])
    assert runs[0]['library_sha256'] == runs[1]['library_sha256']
    for key in ['material', 'gas', 'rate', 'dt', 'source_start_time', 'well_half_width',
                'quadrature_order', 'condense_solid_velocity', 'pressure_jump_evaluation']:
        assert runs[0]['parameters'][key] == runs[1]['parameters'][key], key
    fields = [Path('build/reference-model')/(name+'.e') for name in [args.source, args.case]]
    errors = {}
    with Dataset(fields[0]) as source, Dataset(fields[1]) as current:
        for key in ['coordx', 'coordy', 'name_nod_var', 'name_elem_var']:
            np.testing.assert_array_equal(source[key][:], current[key][:])
        source_connect = {key for key in source.variables if key.startswith('connect')}
        assert source_connect == {key for key in current.variables if key.startswith('connect')}
        for key in source_connect:
            np.testing.assert_array_equal(source[key][:], current[key][:])
        t0 = float(source['time_whole'][-1]); t1 = float(current['time_whole'][0])
        assert abs(t0-t1) < 1e-12
        keys = {key for key in current.variables if key.startswith(('vals_nod_var', 'vals_elem_var'))}
        assert keys == {key for key in source.variables if key.startswith(('vals_nod_var', 'vals_elem_var'))}
        assert keys
        for key in sorted(keys):
            before = source[key][-1]; after = current[key][0]
            assert not np.any(np.ma.getmaskarray(before)) and not np.any(np.ma.getmaskarray(after))
            assert np.all(np.isfinite(before)) and np.all(np.isfinite(after))
            errors[key] = float(np.max(abs(np.asarray(before)-np.asarray(after))))
    maximum = max(errors.values()); passed = maximum < 5e-11
    paths = receipts+fields+[Path(__file__)]
    output.write_text(json.dumps(dict(scope=__doc__, source=args.source, case=args.case,
        source_final_time=t0, native_initial_time=t1, errors=errors,
        maximum_absolute_field_difference=maximum, absolute_gate=5e-11, passed=passed,
        subsequent_history_verified=False, bindings={str(path): sha(path) for path in paths}), indent=2)+'\n')
    print(output, maximum, passed, flush=True)
    assert passed


if __name__ == '__main__':
    main()
