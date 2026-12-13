"""Compare saved section integration and sampled localization in SI units.

All profiles must use identical saved fields and section geometry. Quadrature
refinement is separate from finite-element refinement and physical-side tests.
"""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--profiles', nargs='+', required=True)
    p.add_argument('--name', required=True)
    a = p.parse_args()
    E = Path('validation/evidence/reference-model')
    out = E/(a.name+'.json')
    assert not out.exists()
    sha = lambda path: hashlib.sha256(Path(path).read_bytes()).hexdigest()
    paths = [Path(__file__)]
    def read(path):
        d = json.loads(path.read_text())
        for src, digest in d['bindings'].items():
            assert sha(src) == digest, src
        paths.append(path)
        return d
    profiles = [read(E/(name+'.json')) for name in a.profiles]
    case = profiles[0]['case']
    run = read(E/(case+'.json'))
    U = run['parameters']['unit_scales_SI']
    L, T = U['length'], U['time']
    assert run['parameters']['grain_compliance_choice'] == 'physical'
    result = []
    geometry = {}
    orders = []
    for profile in profiles:
        assert profile['case'] == case and profile['phases'] == profiles[0]['phases']
        for row in profile['records']:
            if 'profile' not in row:
                continue
            q = row['profile']; order = q['quadrature_order']
            key = (row['time'], row['reference_station'], row['interval_kind'])
            if key in geometry:
                assert geometry[key] == q['geometry']
            else:
                geometry[key] = q['geometry']
            samples = q['samples']; weights = np.array([v['weight'] for v in samples])
            for i, phase in enumerate(profile['phases']):
                phase_d = row['phase_diagnostics'][i]
                widths = {field: (phase_d[field]['span_5_95'][1]-phase_d[field]['span_5_95'][0])*L
                          for field in ['velocity_gradient_localization', 'shear_heating_localization']}
                result.append(dict(order=order, time_s=row['time']*T,
                    reference_station_m=row['reference_station']*L,
                    interval_kind=row['interval_kind'], phase=phase,
                    relative_volume_flux_m2_per_s=q['integrated']['relative_volume_flux'][i]*L*L/T,
                    integrated_shear_heating_W_per_m2=float(weights@np.array([v['physical_shear_heating'][i] for v in samples]))*U['pressure']*L/T,
                    sampled_intrinsic_speed_maximum_m_per_s=max(abs(v['intrinsic_velocity'][i]) for v in samples)*L/T,
                    sampled_velocity_gradient_span_m=widths['velocity_gradient_localization'],
                    sampled_heating_span_m=widths['shear_heating_localization']))
            if order not in orders:
                orders.append(order)
    assert len(set(orders)) == len(profiles)
    out.write_text(json.dumps(dict(scope=__doc__, case=case, quadrature_orders=orders,
        records=result, mesh_convergence_verified=False, physical_walls_verified=False,
        physical_viscosity_verified_opening_range=None,
        bindings={str(path): sha(path) for path in paths}), indent=2)+'\n')
    print(out, flush=True)


if __name__ == '__main__':
    main()
