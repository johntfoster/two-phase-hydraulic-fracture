"""Compare conditioned profiles with a recorded same-field coarse measurement.

The recorded baseline is a numeric regression fixture. Any historical source
binding differences are reported; its old receipt is not recertified as a
current-source calculation. Both profiles must bind exactly the same Exodus.
"""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('baseline')
    parser.add_argument('current')
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    paths = [E/(stem+'.json') for stem in [args.baseline,args.current]]
    before, after = [json.loads(path.read_text()) for path in paths]
    sha = lambda path: hashlib.sha256(Path(path).read_bytes()).hexdigest()
    assert before['case'] == after['case'] and before['phases'] == after['phases']
    for path,digest in after['bindings'].items(): assert sha(path) == digest, path
    field = str(Path('build/reference-model')/(after['case']+'.e'))
    assert before['bindings'][field] == after['bindings'][field] == sha(field)
    historical_differences = {path:dict(expected=digest,current=sha(path) if Path(path).exists() else None)
                              for path,digest in before['bindings'].items()
                              if not Path(path).exists() or sha(path) != digest}
    key = lambda row: (row['time'],row['reference_station'],row.get('interval_kind'))
    old = {key(row):row for row in before['records']}
    records = []
    for row in after['records']:
        original = old.pop(key(row))
        assert 'profile' in row and 'profile' in original
        x,y = original['profile'],row['profile']
        assert x['quadrature_order'] == y['quadrature_order']
        assert [s['cell'] for s in x['samples']] == [s['cell'] for s in y['samples']]
        errors = {}
        for quantity,values in y['integrated'].items():
            a,b = np.asarray(x['integrated'][quantity]),np.asarray(values)
            errors['integrated_'+quantity] = float(np.max(abs(a-b))/max(np.max(abs(b)),np.finfo(float).tiny))
        for quantity in ['phi','intrinsic_velocity','relative_velocity','relative_volume_flux',
                         'absolute_volume_flux','physical_shear_heating',
                         'intrinsic_velocity_normal_gradient','relative_velocity_normal_gradient']:
            a,b = [np.asarray([s[quantity] for s in profile['samples']]) for profile in [x,y]]
            errors['sample_'+quantity] = float(np.max(abs(a-b))/max(np.max(abs(b)),np.finfo(float).tiny))
        records.append(dict(time=row['time'],reference_station=row['reference_station'],interval_kind=row['interval_kind'],relative_errors=errors))
    assert not old
    maximum = max(value for row in records for value in row['relative_errors'].values())
    out = E/(args.name+'.json')
    assert not out.exists()
    paths += [Path(__file__),Path(field)]
    out.write_text(json.dumps(dict(scope=__doc__,passed=maximum<2e-12,relative_gate=2e-12,
                                  maximum_peak_normalized_difference=maximum,records=records,
                                  historical_baseline_binding_differences=historical_differences,
                                  historical_baseline_current_source_acceptance=False,
                                  propagation_verified=False,
                                  bindings={str(path):sha(path) for path in paths}),indent=2)+'\n')
    print(out,maximum,flush=True)
    assert maximum<2e-12


if __name__ == '__main__':
    main()
