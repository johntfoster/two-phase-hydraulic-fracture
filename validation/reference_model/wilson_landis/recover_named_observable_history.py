"""Recover named Exodus observables and verify a native continuation's CSV.

This is a reporting check. It supplies no equilibrium, balance, profile or
benchmark-accuracy acceptance. Original execution receipts remain unchanged.
"""
from pathlib import Path
import argparse
import csv
import hashlib
import io
import json

import numpy as np
from netCDF4 import Dataset, chartostring


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def crosscheck(text, times, names, values):
    rows = list(csv.reader(io.StringIO(text)))
    assert rows and len(set(names)) == len(names)
    try:
        float(rows[0][0])
        headerless = True
    except ValueError:
        headerless = False
    if headerless:
        columns = ['time', *names]
    else:
        columns = rows.pop(0)
        assert len(columns) == len(set(columns))
        assert set(columns) == {'time', *names}
    assert rows and all(len(row) == len(columns) for row in rows)
    data = np.asarray(rows, float)
    assert np.isfinite(data).all()
    t = data[:, columns.index('time')]
    assert np.all(np.diff(t) > 0), 'Repeated or reversed CSV times.'
    indices = np.argmin(abs(t[:, None]-times[None, :]), axis=1)
    assert len(set(indices)) == len(indices)
    assert np.all(abs(t-times[indices]) <= 5e-13*np.maximum(1., abs(t)))
    actual = data[:, [columns.index(name) for name in names]]
    expected = values[indices]
    scale = np.maximum(abs(actual), abs(expected))
    allowed = 1e-24 + 5e-13*scale
    error = abs(actual-expected)
    assert np.all(error <= allowed), 'CSV column order or values disagree with named Exodus data.'
    return dict(headerless=headerless, rows=len(rows), matched_saved_states=indices.tolist(),
                maximum_fraction_of_value_tolerance=float(np.max(error/allowed)))


def controls():
    times = np.array([0., 1., 2.])
    names = ['pressure_continuous', 'pressure_enrichment']
    values = np.array([[0., 0.], [1., 3.], [2., 6.]])
    assert crosscheck('1,1,3\n2,2,6\n', times, names, values)['headerless']
    assert not crosscheck('pressure_enrichment,time,pressure_continuous\n3,1,1\n6,2,2\n', times, names, values)['headerless']
    rejected = []
    for label, text in [('missing-column', '1,1\n'), ('swapped-columns', '1,3,1\n'),
                        ('duplicate-time', '1,1,3\n1,1,3\n'),
                        ('changed-value', '1,1,3.01\n')]:
        try:
            crosscheck(text, times, names, values)
        except AssertionError:
            rejected.append(label)
        else:
            raise AssertionError(label)
    return dict(passed=True, negative_controls_rejected=rejected)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case'); parser.add_argument('--name', required=True)
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    B = Path('build/reference-model/wilson-landis')
    output = E/(args.name+'.json'); table = B/(args.name+'.csv')
    assert not output.exists() and not table.exists()
    receipt = E/(args.case+'.json'); run = json.loads(receipt.read_text())
    assert run['exit_code'] == 0 and run['all_ranks_library_verified']
    for path, digest in run['bindings'].items():
        assert sha(path) == digest, path
    exodus = B/(args.case+'.e'); raw_csv = B/(args.case+'.csv')
    assert run['bindings'][str(exodus)] == sha(exodus)
    assert run['bindings'][str(raw_csv)] == sha(raw_csv)
    with Dataset(exodus) as data:
        times = np.asarray(data['time_whole'][:], float)
        names = [str(x) for x in chartostring(data['name_glo_var'][:])]
        raw = data['vals_glo_var'][:]
        assert not np.ma.getmaskarray(raw).any()
        values = np.asarray(raw, float)
    assert np.isfinite(times).all() and np.all(np.diff(times) > 0)
    assert values.shape == (len(times), len(names)) and np.isfinite(values).all()
    check = crosscheck(raw_csv.read_text(), times, names, values)
    p = run['parameters']; eta = p['opening_scale']; scale = p['time_scale']
    assert eta > 0 and scale > 0 and abs(times[-1]-p['end']) < 1e-10
    pressure = (values[:, names.index('pressure_continuous')] +
                values[:, names.index('pressure_enrichment')])/eta
    with table.open('x') as stream:
        writer = csv.writer(stream)
        writer.writerow(['time', 'comparison_time', 'comparison_injected_volume',
                         'comparison_inlet_pressure', *names])
        for k, time in enumerate(times):
            writer.writerow([time, time/scale, time*p['Q_full_per_unit_height']/eta,
                             pressure[k], *values[k]])
    result = dict(scope=__doc__, case=args.case, passed=True, controls=controls(),
                  source_csv_check=check, complete_saved_states=len(times),
                  final_comparison_time=float(times[-1]/scale),
                  inlet_pressure_convention='Point-value continuous plus cell-enrichment pressure at reference origin, divided by opening scale.',
                  displacement_probe_convention='Fixed reference-height displacement; not an identified physical crack surface.',
                  scientific_field_acceptance=False, source_profile_agreement_verified=False,
                  bindings={str(path): sha(path) for path in
                            [Path(__file__), receipt, exodus, raw_csv, table]})
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(output, 'passed', check, flush=True)


if __name__ == '__main__':
    main()
