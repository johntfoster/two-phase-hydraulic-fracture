"""Report qualified KGD pressure/length differences and reference-height profiles.

Published numerical curves and the sharp-crack inviscid reference remain
separate. Offset displacement traces cannot establish crack-surface opening
agreement. Missing stages and nonoverlapping source ranges stay unavailable.
"""
from pathlib import Path
import argparse
import hashlib
import json

import numpy as np
from circular_kgd_fields import Fields
from kgd_reference import toughness_solution
from kgd_elastic_trace_reference import fields as elastic_fields


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def checked(path):
    row = json.loads(Path(path).read_text())
    for file, digest in row['bindings'].items(): assert sha(file) == digest, file
    return row


def differences(x, actual, source_x, source_y, source_half_stroke):
    x = np.asarray(x); actual = np.asarray(actual, dtype=float)
    selected = np.isfinite(actual) & (x >= source_x[0]) & (x <= source_x[-1])
    if not selected.any():
        return dict(available=False, compared_saved_states=0, reason='No accepted state overlaps the published abscissa range; no extrapolation.')
    exact = np.interp(x[selected], source_x, source_y)
    uncertainty = np.interp(x[selected], source_x, source_half_stroke)
    delta = actual[selected]-exact
    denominator = np.max(abs(exact))
    return dict(available=True, compared_saved_states=int(selected.sum()), abscissa=x[selected].tolist(),
                actual=actual[selected].tolist(), source_center=exact.tolist(), source_half_stroke=uncertainty.tolist(),
                signed_differences=delta.tolist(), maximum_absolute_difference=float(max(abs(delta))),
                maximum_excess_outside_source_stroke=float(max(np.maximum(abs(delta)-uncertainty, 0))),
                root_mean_square_over_source_maximum=None if denominator == 0 else float(np.sqrt(np.mean(delta*delta))/denominator),
                source_values_linearly_interpolated=True, saved_fields_interpolated=False)


def pressure_volume_range_covered(volume, reference_volume):
    """Require both ends of the accepted history to cover the source interval."""
    volume = np.asarray(volume, dtype=float)
    reference_volume = np.asarray(reference_volume, dtype=float)
    assert len(volume) and len(reference_volume)
    assert np.all(np.diff(volume) > 0) and np.all(np.diff(reference_volume) > 0)
    return bool(volume[0] <= reference_volume[0] and volume[-1] >= reference_volume[-1])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case'); parser.add_argument('--profiles', required=True)
    parser.add_argument('--mass', required=True); parser.add_argument('--work', required=True)
    parser.add_argument('--admissibility', required=True); parser.add_argument('--name', required=True)
    a = parser.parse_args(); E = Path('validation/evidence/reference-model')
    target = E/(a.name+'.json'); assert not target.exists()
    f = Fields(a.case); p = f.p
    assert p['regime'] == 'toughness' and p['beta_s'] == 0
    paths = [Path(__file__),f.receipt_path,f.exodus,Path(__file__).with_name('circular_kgd_fields.py'),
             Path(__file__).with_name('kgd_reference.py'),Path(__file__).with_name('kgd_elastic_trace_reference.py')]
    analytical_gate = E/'KGD-elastic-height-trace-reference-r1.json'
    assert checked(analytical_gate)['passed']; paths.append(analytical_gate)
    for name in [a.mass, a.work, a.admissibility]:
        path = E/(name+'.json'); gate = checked(path)
        assert gate['passed'] and gate['case'] == a.case and gate['bindings'][str(f.exodus)] == sha(f.exodus)
        paths.append(path)
    profile_path = E/(a.profiles+'.json'); profiles = checked(profile_path)
    assert profiles['case'] == a.case and profiles['bindings'][str(f.exodus)] == sha(f.exodus)
    paths.append(profile_path)
    displacement_reference = profiles['unloaded_displacement_reference']
    assert displacement_reference['state'] == 0 and displacement_reference['time'] == 0
    eta = p['opening_scale']; ell0 = p['ell0']
    volume = f.times*p['Q_full_per_unit_height']/(eta*ell0**2)
    pressure = (f.global_values['pressure_continuous']+f.global_values['pressure_enrichment'])/p['sigma0']
    source_root = Path('references/data/wilson-landis-published-curves')
    source_pressure = source_root/('fig6-toughness-pressure-'+str(p['darcy_exponent'])+'.csv')
    source_length = source_root/('fig6-toughness-length-'+str(p['darcy_exponent'])+'.csv')
    assert source_pressure.exists() and source_length.exists(), 'Do not substitute another Darcy exponent silently.'
    sp = np.genfromtxt(source_pressure,delimiter=',',names=True); sl = np.genfromtxt(source_length,delimiter=',',names=True)
    assert np.all(np.diff(sp['volume']) > 0) and np.all(np.diff(sl['volume']) > 0)
    paths += [source_pressure,source_length]
    length_comparisons = {}
    for threshold, values in profiles['reference_coordinate_tip_threshold_histories'].items():
        actual = np.array([np.nan if v is None else v/ell0 for v in values])
        length_comparisons[threshold] = differences(volume,actual,sl['volume'],sl['value'],sl['half_stroke_width'])
    reference = toughness_solution(f.times*p['Q_full_per_unit_height'],p)
    # The reference uses its own length at the same injected volume, including
    # the nonpropagating fixed-seed stage. No opening is fitted to the solution.
    trace_comparisons = []
    for target_profile in profiles['target_profiles']:
        row = {key:value for key,value in target_profile.items() if key != 'traces'}
        if target_profile['available']:
            k = target_profile['selected_accepted_state']
            length = float(reference['length'][k]); load = float(reference['pressure'][k])*p['sigma0']
            entries = []
            for trace in target_profile['traces']:
                x = np.asarray(trace['reference_x']); height = trace['reference_y']
                exact = elastic_fields(x,height,length,load,p['Eprime'],p['nu'])['uy']/eta
                actual = np.asarray(trace['comparison_uy_increment'])
                surface = 2*load/p['Eprime']*np.sqrt(np.maximum(length*length-x*x,0))/eta
                delta = actual-exact
                entries.append(dict(reference_height=height, reference_x=x.tolist(),actual_increment_over_eta=actual.tolist(),
                    sharp_crack_same_height_over_eta=exact.tolist(),sharp_crack_surface_over_eta=surface.tolist(),
                    maximum_same_height_absolute_difference=float(np.max(abs(delta))),
                    relative_same_height_L2=None if np.max(abs(exact)) == 0 else float(np.linalg.norm(delta)/np.linalg.norm(exact)),
                    comparison_reference_half_length=length,comparison_reference_uniform_pressure=load,
                    physical_surface_agreement_verified=False))
            row['same_volume_elastic_reference_height_comparisons'] = entries
        trace_comparisons.append(row)
    result = dict(scope=__doc__,report_completed=True,case=a.case,parameters=p,comparison_injected_volume=volume.tolist(),
        inlet_pressure_over_sigma0=pressure.tolist(),source_pressure=differences(volume,pressure,sp['volume'],sp['value'],sp['half_stroke_width']),
        source_half_length_by_damage_threshold=length_comparisons,analytical_same_volume_reference={
            'half_length':np.asarray(reference['length']).tolist(),'pressure_over_sigma0':np.asarray(reference['pressure']).tolist(),
            'full_center_opening_over_eta':(np.asarray(reference['opening'])/eta).tolist()},
        target_profiles=trace_comparisons,all_target_profiles_available=profiles['all_target_lengths_available'],
        source_opening_comparison=dict(available=False,reason='Independent physical crack-surface displacement traces remain unidentified; offset probes are retained as offset probes.'),
        complete_published_pressure_volume_range_covered=pressure_volume_range_covered(volume, sp['volume']),
        accepted_volume_interval=[float(volume[0]),float(volume[-1])],
        unloaded_displacement_reference=displacement_reference,
        native_history_may_begin_at_a_loaded_state=bool(f.times[0] > 0),
        profile_reference_scope='Sharp-crack infinite-domain inviscid elastic solution at the same injected volume, evaluated at each recorded reference height.',
        finite_strain_mesh_time_and_boundary_convergence_verified=False,KGD_agreement_verified=False,
        bindings={str(path):sha(path) for path in paths})
    target.write_text(json.dumps(result,indent=2)+'\n');print(target,result['all_target_profiles_available'],result['source_pressure']['available'],flush=True)


if __name__ == '__main__': main()
