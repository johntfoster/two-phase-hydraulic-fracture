"""Check that the parameterized shear-group fixture replays its unit baseline."""
from pathlib import Path
import hashlib
import json
import numpy as np
from netCDF4 import Dataset


def main():
    root = Path('validation/evidence/reference-model')
    names = ['explicit-grain-WL-reservoir-smoke-r1',
             'explicit-grain-WL-reservoir-shear-parity-r2']
    sources = [root / (name + '.json') for name in names]
    audits = [root / (name + '-mass-reservoir.json') for name in names]
    runs = [json.loads(path.read_text()) for path in sources]
    gates = [json.loads(path.read_text()) for path in audits]
    sha = lambda path: hashlib.sha256(Path(path).read_bytes()).hexdigest()
    for record in [*runs, *gates]:
        for path, expected in record.get('bindings', record.get('sha256', {})).items():
            assert sha(path) == expected, path
    assert all(run['exit_code'] == 0 and run['all_ranks_library_verified']
               and run['library_unchanged'] for run in runs)
    assert all(gate['passed'] for gate in gates)
    assert runs[0]['input_sha256'] == runs[1]['input_sha256']
    assert runs[0]['library_sha256'] == runs[1]['library_sha256']
    fields = [Path('build/reference-model/wilson-landis') / (name + '.e') for name in names]
    errors = {}
    with Dataset(fields[0]) as old, Dataset(fields[1]) as new:
        assert set(old.variables) == set(new.variables)
        for key in new.variables:
            if key.startswith(('vals_nod_var', 'vals_elem_var', 'vals_glo_var')):
                a, b = old[key][:], new[key][:]
                np.testing.assert_array_equal(np.ma.getmaskarray(a), np.ma.getmaskarray(b))
                delta = np.ma.asarray(a) - np.ma.asarray(b)
                assert np.all(np.isfinite(np.ma.compressed(delta)))
                errors[key] = float(np.max(abs(np.ma.compressed(delta))))
            elif key.startswith(('coord', 'connect', 'name_')) or key == 'time_whole':
                np.testing.assert_array_equal(old[key][:], new[key][:])
    maximum = max(errors.values()); assert maximum < 5e-11
    shared = set(gates[0]) & set(gates[1])
    diagnostic_changes = {key: abs(gates[0][key] - gates[1][key]) for key in shared
                          if isinstance(gates[0][key], (float, int))
                          and not isinstance(gates[0][key], bool)}
    paths = [Path(__file__), *sources, *audits, *fields]
    output = root / 'explicit-grain-WL-reservoir-shear-group-parity-r2.json'
    assert not output.exists()
    output.write_text(json.dumps(dict(scope=__doc__, passed=True,
        input_bytes_identical=True, maximum_absolute_field_difference=maximum,
        field_gate=5e-11, field_errors=errors, scalar_audit_changes=diagnostic_changes,
        bindings={str(path): sha(path) for path in paths},
        nonunit_coefficients_verified=False, exact_published_recovery_established=False),
        indent=2) + '\n')
    print(output, maximum)


if __name__ == '__main__':
    main()
