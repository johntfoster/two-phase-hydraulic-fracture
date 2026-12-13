"""Tabulate own-tip opening, current spacing and separate localization widths.

Read existing bound section diagnostics without identifying physical walls or
accepting a propagation or conductance range. All dimensional widths use the
recorded physical length scale. Flux localization refers to the full window.
"""
from pathlib import Path
import argparse, csv, hashlib, json


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--opening', required=True)
    p.add_argument('--flow', required=True)
    p.add_argument('--name', required=True)
    a = p.parse_args()
    E = Path('validation/evidence/reference-model')
    paths = [E/(a.opening+'.json'), E/(a.flow+'.json')]
    opening, flow = [json.loads(path.read_text()) for path in paths]
    assert opening['case'] == flow['case']
    run_path = E/(flow['case']+'.json'); paths.append(run_path)
    run = json.loads(run_path.read_text())
    assert run['exit_code'] == 0 and run['all_ranks_library_verified']
    assert flow['grain_compliance_choice'] == 'physical'
    sha = lambda path: hashlib.sha256(Path(path).read_bytes()).hexdigest()
    for record in [opening, flow, run]:
        for path, digest in record['bindings'].items(): assert sha(path) == digest, path
    units = run['parameters']['unit_scales_SI']
    L, T = units['length'], units['time']; Q = L*L/T
    out = E/(a.name+'.json'); table = Path('build/reference-model')/(a.name+'.csv')
    assert not out.exists() and not table.exists()
    groups = {}
    for record in flow['records']:
        groups.setdefault((record['time'], record['reference_station']), {})[record['interval_kind']] = record
    def span(diagnostic):
        if diagnostic is None: return None
        values = diagnostic['span_5_95']
        return (values[1]-values[0])*L if values else None
    rows = []
    for record in opening['records']:
        group = groups[(record['time'], record['reference_station'])]
        full, candidate = group['sampling_window'], group['candidate_opening']
        distance = record['own_tip_distance']; assert distance['available']
        assert full['own_tip_distance'] == distance == candidate['own_tip_distance']
        geometry = record['candidate_opening_current_geometry']
        for index, phase in enumerate(flow['phases']):
            diagnostic = full['phase_diagnostics'][index]; assert diagnostic['phase'] == phase
            q = full['profile']['integrated']['relative_volume_flux'][index]*Q
            qc = candidate['profile']['integrated']['relative_volume_flux'][index]*Q
            width50 = [v['current_width'] for v in record['damage_band_widths'] if v['damage_threshold'] == .5]
            assert len(width50) == 1
            rows.append(dict(case=flow['case'], phase=phase,
                time_s=record['time']*T, reference_station_m=record['reference_station']*L,
                own_tip_current_distance_m=distance['measured_current_distance']*L,
                opening_candidate_m=geometry['opening']*L,
                current_normal_spacing_minimum_m=geometry['current_spacing_minimum']*L,
                current_normal_spacing_maximum_m=geometry['current_spacing_maximum']*L,
                effective_current_elements=geometry['effective_current_elements'],
                damage_half_level_width_m=None if width50[0] is None else width50[0]*L,
                positive_excess_normal_strain_span_5_95_m=span(record.get('excess_normal_strain_localization')),
                excess_normal_strain_localization_error=record.get('excess_normal_strain_localization_error'),
                phase_volume_flux_span_5_95_m=span(diagnostic['volume_flux_localization']),
                intrinsic_velocity_gradient_span_5_95_m=span(diagnostic['velocity_gradient_localization']),
                shear_heating_span_5_95_m=span(diagnostic['shear_heating_localization']),
                sampling_window_relative_volume_flux_m2_per_s=q,
                candidate_relative_volume_flux_m2_per_s=qc,
                signed_outside_candidate_fraction=(q-qc)/q if q else None,
                physical_sides_accepted=record['physical_side_identification_accepted'],
                slit_conductance_verified=diagnostic['slit_assumptions_verified']))
    assert rows
    with table.open('x') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader(); writer.writerows(rows)
    paths += [Path(__file__), table]
    out.write_text(json.dumps(dict(scope=__doc__, case=flow['case'], records=rows,
        CSV=str(table), own_tip_threshold=opening['own_tip_threshold'],
        propagation_verified=False, opening_refinement_verified=False,
        physical_viscosity_opening_range=None, item9_complete=False,
        bindings={str(path): sha(path) for path in paths}), indent=2)+'\n')
    print(out, table, flush=True)


if __name__ == '__main__':
    main()
