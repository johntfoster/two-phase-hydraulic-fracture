"""Compare audited KGD displacements with elastic references at fixed inputs.

Use the measured pressure and damage-contour length without fitting either.
The separate nominal reference uses the injected volume and nominal toughness.
These sampled compliance diagnostics identify no physical crack walls or
critical energy release rate and establish no cause of the pressure gap.
"""
from pathlib import Path
import argparse, json, os
import numpy as np
from circular_kgd_fields import Fields
from quad9_reference_lookup import Quad9ReferenceLookup
from kgd_elastic_trace_reference import fields as elastic_fields
from kgd_reference import toughness_solution
from verify_kgd_bracket_prefix import checked, sha


def metrics(actual, reference):
    norm = float(np.linalg.norm(reference))
    assert norm > 0
    return dict(relative_sampled_displacement_difference=float(np.linalg.norm(actual-reference)/norm),
                displacement_amplitude_ratio=float(np.sum(actual*reference)/np.sum(reference*reference)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case')
    parser.add_argument('--profiles', required=True)
    parser.add_argument('--name', required=True)
    parser.add_argument('--cpu', type=int, default=0)
    args = parser.parse_args()
    os.sched_setaffinity(0, {args.cpu})
    os.nice(10)
    E = Path('validation/evidence/reference-model')
    suite_path = E / (args.case + '-constraint-audits-r3-execution.json')
    profile_path = E / (args.profiles + '.json')
    analytical = E / 'KGD-elastic-height-trace-reference-r1.json'
    geometry = E / 'quad9-extended-reference-lookup-controls-r1.json'
    suite, profile = checked(suite_path), checked(profile_path)
    assert suite['passed'] and suite['physical_tolerances_unchanged']
    assert checked(analytical)['passed'] and checked(geometry)['passed']
    f = Fields(args.case)
    assert f.p['beta_s'] == 0 and f.p['regime'] == 'toughness'
    assert profile['case'] == args.case
    paths = [Path(__file__), suite_path, profile_path, analytical, geometry, f.receipt_path, f.exodus]
    for row in suite['stages']:
        gate = checked(row['receipt'])
        assert gate['passed'] and gate['bindings'][str(f.exodus)] == sha(f.exodus)
        paths.append(Path(row['receipt']))
    p = f.p
    G, K = p['G'], p['K']
    nu = (3*K-2*G)/(2*(3*K+G))
    Eprime = 9*K*G/(3*K+G)/(1-nu*nu)
    assert abs(Eprime/p['Eprime']-1) < 1e-14 and abs(nu-p['nu']) < 1e-14
    lookup = Quad9ReferenceLookup(f.X, p['core_half_width'], p['core_height'])
    tip = np.asarray(profile['reference_coordinate_tip_threshold_histories']['0.5'])
    selected = sorted({len(f.times)-1, *[r['selected_accepted_state'] for r in profile['target_profiles'] if r['available']]})
    records = []
    for k in selected:
        a = float(tip[k])
        xx, yy = np.meshgrid(a*np.array([0., .25, .5, .75, 1., 1.25]), p['ell_s']*np.array([8., 16., 24.]))
        x, y = xx.ravel(), yy.ravel()
        assert np.max(np.hypot(x, y)) < .9*p['radius']
        eid, xi, eta = lookup.locate(x, y)
        state = f.state(k, eid, xi, eta)
        mapped = np.einsum('en,eni->ei', state['N'], f.X[eid])
        points = np.column_stack([x, y])
        roundtrip = float(np.max(abs(mapped-points))/p['radius'])
        assert roundtrip < 1e-11
        A = np.array([[.13, -.21], [.07, .31]])
        b = np.array([.5, -.2])
        interpolated = np.einsum('en,eni->ei', state['N'], f.X[eid]@A.T+b)
        affine_error = float(np.max(abs(interpolated-(points@A.T+b)))/p['radius'])
        assert affine_error < 1e-11
        actual = np.einsum('en,eni->ei', state['N'], f.u[k, eid]-f.u[0, eid])
        pressure = float(f.global_values['pressure_continuous'][k]+f.global_values['pressure_enrichment'][k])
        reference = elastic_fields(x, y, a, pressure, Eprime, nu)
        fixed = np.column_stack([reference['ux'], reference['uy']])
        volume = float(f.times[k]*p['Q_full_per_unit_height'])
        nominal = toughness_solution(np.array([volume]), p)
        nominal_a = float(nominal['length'][0])
        nominal_p = float(nominal['pressure'][0])*p['sigma0']
        ref = elastic_fields(x, y, nominal_a, nominal_p, Eprime, nu)
        nominal_u = np.column_stack([ref['ux'], ref['uy']])
        masks = []
        for threshold in [.001, .01, .05]:
            mask = state['d'] <= threshold
            assert np.count_nonzero(mask) >= 6
            masks.append(dict(maximum_damage=threshold, sampled_points=int(np.count_nonzero(mask)),
                              actual_pressure_and_contour_reference=metrics(actual[mask], fixed[mask]),
                              nominal_volume_toughness_reference=metrics(actual[mask], nominal_u[mask])))
        sharp_volume = 2*np.pi*pressure*a*a/Eprime
        indicator = np.pi*a*pressure*pressure/(Eprime*p['Gc'])
        records.append(dict(state=k, normalized_injected_volume=volume/(p['opening_scale']*p['ell0']**2),
                            half_damage_reference_tip=a, pressure_over_sigma0=pressure/p['sigma0'],
                            reference_points=points.tolist(), sampled_damage=state['d'].tolist(),
                            sampled_pressure_over_sigma0=(state['pressure']/p['sigma0']).tolist(),
                            displacement_increment=actual.tolist(),
                            reference_at_actual_pressure_and_contour=fixed.tolist(),
                            nominal_reference_displacement=nominal_u.tolist(),
                            nominal_reference_half_length=nominal_a,
                            nominal_reference_pressure_over_sigma0=nominal_p/p['sigma0'],
                            damage_filter_sensitivity=masks,
                            sharp_crack_volume_at_actual_pressure_and_contour_over_injected_volume=float(sharp_volume/volume),
                            pressure_contour_LEFM_indicator_over_nominal_Gc=float(indicator),
                            reference_map_roundtrip_over_radius=roundtrip,
                            affine_displacement_reconstruction_over_radius=affine_error))
    paths += [Path(__file__).with_name(n) for n in ['circular_kgd_fields.py', 'quad9_reference_lookup.py',
               'kgd_elastic_trace_reference.py', 'kgd_reference.py']]
    result = dict(scope=__doc__, diagnostic_completed=True, case=args.case, records=records,
                  sampling_norm='unweighted Euclidean norm on the explicitly retained reference sample points',
                  actual_pressure_and_contour_used_without_fitting=True, nominal_Gc_recalibrated=False,
                  critical_energy_release_rate_measured=False, physical_opening_identified=False,
                  pressure_gap_cause_proven=False, mesh_time_convergence_verified=False,
                  new_MOOSE_solve=False, canonical_manuscript_changed=False,
                  bindings={str(p): sha(p) for p in paths})
    out = E / (args.name + '.json')
    assert not out.exists()
    out.write_text(json.dumps(result, indent=2) + '\n')
    print(out)
    for row in records:
        print(row['state'], row['half_damage_reference_tip'], row['damage_filter_sensitivity'][1])


if __name__ == '__main__':
    main()
