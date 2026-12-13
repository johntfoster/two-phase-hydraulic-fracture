"""Report instantaneous candidate and fixed-window fluxes without wall acceptance.

Fluxes keep their signs. Lab-frame and solid-relative fluxes are distinct;
neither is a mass ledger relative to the advancing section. Flow in the
surrounding porous matrix is allowed and is reported separately.
"""
from pathlib import Path
import argparse
import hashlib
import json


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('profiles')
    parser.add_argument('--fixed-window-reference', required=True)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    paths = [E/(name+'.json') for name in [args.profiles, args.fixed_window_reference]]
    flow, baseline = [json.loads(path.read_text()) for path in paths]
    assert flow['case'] == baseline['case'] and flow['phases'] == baseline['phases']
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    for record in [flow, baseline]:
        for p, h in record['bindings'].items():
            assert sha(p) == h, p
    windows = [r for r in flow['records'] if r.get('interval_kind') == 'sampling_window']
    reference = [r for r in baseline['records'] if r.get('interval_kind') == 'sampling_window']
    assert windows == reference, 'The fixed integration-window records changed.'
    run_path = E/(flow['case']+'.json')
    run = json.loads(run_path.read_text())
    units = run['parameters']['unit_scales_SI']
    L, T, density = [units[k] for k in ['length', 'time', 'density']]
    scales = dict(relative_volume_flux=L*L/T, absolute_volume_flux=L*L/T,
                  absolute_mass_flux=density*L*L/T)
    candidates = {(r['time'], r['reference_station']): r for r in flow['records']
                  if r.get('interval_kind') == 'candidate_opening'}
    rows = []
    for window in windows:
        candidate = candidates.get((window['time'], window['reference_station']))
        if candidate:
            low, high = candidate['profile']['geometry']['opening_interval']
            outer_low, outer_high = window['profile']['geometry']['opening_interval']
            assert outer_low <= low < high <= outer_high
        for index, phase in enumerate(flow['phases']):
            quantities = {}
            for key, scale in scales.items():
                wide = window['profile']['integrated'][key][index]*scale
                inner = candidate['profile']['integrated'][key][index]*scale if candidate else None
                quantities[key] = dict(fixed_window=wide, fitted_candidate=inner,
                    outside_fitted_candidate=wide-inner if inner is not None else None,
                    signed_outside_to_window_ratio=(wide-inner)/wide if inner is not None and wide != 0 else None,
                    fixed_window_quadrature8_to16_change=window['sample_quadrature8_to16_integral_differences'][key][index]*scale,
                    candidate_quadrature8_to16_change=candidate['sample_quadrature8_to16_integral_differences'][key][index]*scale if candidate else None)
            rows.append(dict(time_s=window['time']*T, phase=phase,
                reference_station_m=window['reference_station']*L,
                distance_behind_own_tip_m=window['own_tip_distance']['measured_current_distance']*L
                    if window.get('own_tip_distance') else None,
                candidate_available=candidate is not None, fluxes=quantities))
    output = E/(args.name+'.json')
    assert not output.exists()
    paths.extend([Path(__file__), run_path])
    output.write_text(json.dumps(dict(scope=__doc__, case=flow['case'], records=rows,
        fixed_window_records_exactly_reproduced=True,
        units=dict(relative_volume_flux='m^2/s per unit out-of-plane thickness',
                   absolute_volume_flux='m^2/s per unit out-of-plane thickness',
                   absolute_mass_flux='kg/(m s)'),
        signed_ratios_are_not_bounded_fractions=True,
        porous_matrix_flow_outside_candidate_is_permitted=True,
        moving_section_mass_ledger_established=False,
        physical_sides_accepted=False, slit_conductance_verified=False,
        physical_opening_resolution_verified=False, full_physics_acceptance_verified=False,
        bindings={str(p):sha(p) for p in paths}), indent=2)+'\n')
    print(output, 'fixed-window records unchanged:', len(windows), flush=True)


if __name__ == '__main__':
    main()
