"""Check block-state preservation at an independently qualified equilibrium.

These controls check field transfer and the held fields. They do not replace
full monolithic reconvergence or the independent physical equilibrium gates.
"""
from pathlib import Path
import json
import sys

import numpy as np
from netCDF4 import Dataset, chartostring
sys.path.insert(0, str(Path(__file__).resolve().parent / 'wilson_landis'))
from verify_kgd_bracket_prefix import checked, sha


def read(path):
    with Dataset(path) as f:
        points = np.column_stack([f['coordx'][:], f['coordy'][:]])
        conn = np.asarray(f['connect1'][:], int)
        names = list(chartostring(f['name_nod_var'][:]))
        fields = {v: np.asarray(f['vals_nod_var' + str(names.index(v) + 1)][:])
                  for v in ['ux', 'uy', 'd', 'pw', 'sg']}
    return points, conn, fields


def main():
    E = Path('validation/evidence/reference-model')
    output = E / 'moving-water-static-block-state-controls-r1.json'
    assert not output.exists()
    source = 'moving-water-normal106-traction-free-preparation-r1-prepare'
    source_path = E / (source + '.json')
    run = checked(source_path)
    equilibrium = E / 'moving-water-normal106-traction-free-preparation-r1-equilibrium-r1.json'
    assert checked(equilibrium)['passed']
    source_fields = Path('build/reference-model') / (source + '.e')
    X, conn, fields = read(source_fields)
    paths = [Path(__file__), source_path, equilibrium, source_fields,
             E / 'moving-water-static-block-initializer-r1-plan.json']
    records = []
    for block in ['damage', 'mechanics']:
        case = 'moving-water-block-' + block + '-equilibrium-control-r1'
        receipt = E / (case + '.json')
        current = checked(receipt)
        assert current['exit_code'] == 0 and current['all_ranks_library_verified']
        assert current['parameters']['partial_block'] == block
        field_path = Path('build/reference-model') / (case + '.e')
        x, c, values = read(field_path)
        np.testing.assert_array_equal(X, x)
        np.testing.assert_array_equal(conn, c)
        errors = {name: float(np.max(abs(values[name][-1] - fields[name][-1]))) for name in fields}
        held_errors = {}
        for name in current['parameters']['held_fields']:
            held_errors[name] = float(np.max(abs(values[name][-1] - values[name][0])))
            np.testing.assert_array_equal(values[name][-1], values[name][0])
        energy = float(current['history'][-1]['energy'])
        reference = float(run['history'][-1]['energy'])
        relative_energy = abs(energy - reference) / abs(reference)
        records.append(dict(case=case, block=block, maximum_field_differences=errors,
            held_field_changes=held_errors, relative_energy_difference=relative_energy,
            passed=max(errors.values()) < 5e-11 and relative_energy < 1e-10))
        paths.extend([receipt, field_path])
    passed = all(record['passed'] for record in records)
    output.write_text(json.dumps(dict(scope=__doc__, passed=passed, records=records,
        held_fields_unchanged=True, field_gate=5e-11, relative_energy_gate=1e-10,
        full_monolithic_reconvergence_and_independent_gates_still_required=True,
        nonlinear_splitting_convergence_proven=False, physical_opening_verified=False,
        bindings={str(path): sha(path) for path in paths}), indent=2) + '\n')
    print(output, passed, records, flush=True)
    assert passed


if __name__ == '__main__':
    main()
