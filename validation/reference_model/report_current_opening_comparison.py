"""Report matched current-section errors, injected volumes and tip positions in SI.

Read a qualified numerical comparison and independent tip records. Retain
reference damage-contour advance separately from current tip motion. This
report does not establish physical sides, crack propagation or slit validity.
"""
from pathlib import Path
import argparse
import hashlib
import json

E = Path('validation/evidence/reference-model')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('comparison'); p.add_argument('--coarse-tip', required=True)
    p.add_argument('--fine-tip', required=True); p.add_argument('--name', required=True)
    args = p.parse_args(); output = E/(args.name+'.json'); assert not output.exists()
    paths = [Path(__file__)]
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    def read(stem):
        path = E/(stem+'.json'); record = json.loads(path.read_text())
        for q, h in record.get('bindings', {}).items(): assert sha(q) == h, q
        paths.append(path); return record
    comparison = read(args.comparison); assert comparison['passed']
    assert comparison['matched_time_and_injected_mass']
    cases = [comparison[key] for key in ['coarse', 'fine']]
    runs = [read(case) for case in cases]
    tips = [read(stem) for stem in [args.coarse_tip, args.fine_tip]]
    units = comparison['unit_scales_SI']; L, T, R = [units[k] for k in ['length','time','density']]
    assert min(L,T,R) > 0
    assert all(run['parameters']['unit_scales_SI'] == units for run in runs)
    time = comparison['time']; loading = []; tip_records = []
    for case, run, tip, masses in zip(cases, runs, tips, comparison['cumulative_injected_phase_masses_nd']):
        assert tip['case'] == case
        density = run['parameters']['material']['reference_density']
        assert density[1] > 0 and density[2] > 0
        loading.append(dict(case=case, cumulative_injected_phase_mass_kg_per_m_thickness={f:masses[f]*R*L*L for f in ['g','w']},
            cumulative_injected_phase_volume_at_reference_density_m2={f:masses[f]/density[i]*L*L for f,i in [('g',1),('w',2)]}))
        matches = [row for row in tip['records'] if abs(row['time']-time)<1e-12]; assert len(matches)==1
        record = matches[0]; thresholds = []
        for row in record['thresholds']:
            result = dict(damage_threshold=row['threshold'], threshold_topology_ambiguous=row['threshold_topology_ambiguous'],
                reference_right_crossing_m=None if row['right'] is None else L*row['right'])
            if 'right_current_position' in row:
                result.update(current_right_crossing_m=[L*v for v in row['right_current_position']],
                    current_connected_arclength_m=L*row['current_connected_arclength'],
                    reference_right_advance_from_initial_m=L*row['right_reference_advance_from_initial'],
                    reference_advance_over_local_cell=row['right_reference_advance_over_local_cell'],
                    component_normal_ridge_passed=row['component_normal_ridge_passed'])
            thresholds.append(result)
        tip_records.append(dict(case=case, thresholds=thresholds,
            global_adjacent_row_ridge_passed=record['sampled_normal_ridge_passed']))
    records=[]
    for row in comparison['records']:
        record=dict(distance_behind_own_tip_m=L*row['distance_behind_own_tip'], interval_kind=row['interval_kind'],compared=row['compared'])
        if not row['compared']:
            record['reason']=row['reason'];records.append(record);continue
        raw=row['comparison'];geometry=row['current_opening_geometry']
        record.update(candidate_openings_m=[None if g is None else L*g['opening'] for g in geometry],
            full_current_normal_spacings_m=[None if g is None else {key:L*g['current_spacing_'+key] for key in ['minimum','median','maximum']} for g in geometry],
            effective_current_elements=[None if g is None else g['effective_current_elements'] for g in geometry],
            side_fit_candidate_ranges_m=[[L*v for v in values] for values in row['side_fit_candidate_ranges']],
            measured_opening_relative_difference=row['measured_opening_relative_difference'],
            working_spatial_targets=row['working_spatial_targets'], phase_velocity_and_flux_errors_SI={},
            sampling_widths_m=[L*raw['coarse_width'],L*raw['fine_width']])
        for key, values in raw['quantities'].items():
            converted=[]
            for phase in values:
                result=dict(phase)
                for quantity in ['normalized_L2_absolute','normalized_L2_reference','pointwise_absolute_difference_peak','coarse_absolute_peak','fine_absolute_peak','absolute_peak_magnitude_change']:
                    result[quantity]=phase[quantity]*L/T
                result['fine_measure_L2_absolute']=phase['fine_measure_L2_absolute']*L/T*L**.5
                converted.append(result)
            record['phase_velocity_and_flux_errors_SI'][key]=dict(units='m/s; physical-line L2 uses m^(3/2)/s',phases=converted)
        record['integrated_phase_flux_errors_SI']={}
        for key, values in raw['integrals'].items():
            assert key in ['relative_volume_flux','absolute_volume_flux','absolute_mass_flux']
            factor=L*L/T*(R if key=='absolute_mass_flux' else 1.)
            record['integrated_phase_flux_errors_SI'][key]=dict(units='kg/(m s)' if key=='absolute_mass_flux' else 'm^2/s',phases=[dict(v,**{q:v[q]*factor for q in ['coarse','fine','signed_difference','absolute_difference']}) for v in values])
        records.append(record)
    result=dict(passed=True,scope=__doc__,coarse=cases[0],fine=cases[1],phases=comparison['phases'],time_s=time*T,
        same_case_diagnostic=comparison['same_case_diagnostic'],loading=loading,tip_records=tip_records,records=records,
        physical_sides_accepted=False,resolved_propagation_verified=False,physical_opening_range_verified=None,
        reference_crossing_advance_is_distinct_from_current_tip_motion=True,
        bindings={str(path):sha(path) for path in paths})
    output.write_text(json.dumps(result,indent=2)+'\n');print(output)


if __name__ == '__main__':main()
