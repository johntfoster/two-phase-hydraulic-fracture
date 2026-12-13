"""Measure loaded damage profiles on an audited joint small-opening path.

This is a same-mesh, matched-loading diagnostic. Porosity, storage and the
aperture cutoff also change. It is not isolated strain convergence, a mesh
study, a physical aperture measurement or proof of a pressure-gap cause.
"""
from pathlib import Path
import argparse, gc, json, os
import numpy as np
from circular_kgd_fields import Fields
from rectangular_core_lookup import RectangularCore
from diagnose_kgd_first_cell_energy_r1 import coefficients
from verify_kgd_bracket_prefix import checked, sha


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--comparison', required=True)
    parser.add_argument('--name', required=True)
    parser.add_argument('--cpu', type=int, default=0)
    args = parser.parse_args()
    os.sched_setaffinity(0, {args.cpu})
    E = Path('validation/evidence/reference-model')
    source = E/(args.comparison+'.json')
    comparison = checked(source)
    assert comparison['passed'] and comparison['all_inherited_normalized_time_schedules_match']
    assert comparison['small_opening_comparison_changes_B0_porosity_and_storage_together']
    paths = [Path(__file__), source, Path(__file__).with_name('circular_kgd_fields.py'),
             Path(__file__).with_name('rectangular_core_lookup.py'),
             Path(__file__).with_name('diagnose_kgd_first_cell_energy_r1.py')]
    records = []
    for row in comparison['records']:
        f = Fields(row['case'])
        k, tip = row['state'], row['tip']
        core = RectangularCore(f.X, f.p['core_half_width'], f.p['core_height'])
        h, ell = f.p['spacing'], f.p['ell_s']
        c, cross, alpha, ratio = coefficients(h, ell)
        profiles = []
        for fraction in [.1, .25, .5, .75, .9]:
            y = np.array([0., h, .5*ell, ell, 1.5*ell, 2*ell])
            x = np.full_like(y, fraction*tip)
            e, xi, eta = core.locate(x, y)
            state = f.state(k, e, xi, eta)
            d = state['d']
            assert np.all(d > 0)
            u = np.einsum('en,eni->ei', state['N'], f.u[k, e])
            current = np.column_stack([x, y])+u
            tail = y[2:]+ell*np.log(d[2:]/d[0])
            profiles.append(dict(reference_x_over_own_half_damage_tip=fraction,
                                 reference_normal_positions=y.tolist(), damage=d.tolist(),
                                 tail_offsets=tail.tolist(), median_tail_offset=float(np.median(tail)),
                                 median_tail_offset_over_h=float(np.median(tail)/h),
                                 first_deformed_normal_spacing=float(current[1, 1]-current[0, 1]),
                                 first_deformed_chord=float(np.linalg.norm(current[1]-current[0])),
                                 unloaded_Q1_optimal_first_node=float(ratio*d[0]),
                                 idealized_fixed_first_pair_tail_energy=float(c*d[0]**2+cross*d[0]*d[1]+(c+alpha)*d[1]**2)))
        records.append(dict(case=row['case'], state=k, normalized_volume=row['matched_volume'],
                            opening_scale=f.p['opening_scale'], reference_spacing=h, damage_length=ell,
                            normalized_inlet_pressure=row['inlet_pressure_over_sigma0'],
                            whole_fracture_energy_ratio=row['damage_energy_per_contour_length_over_nominal_Gc'],
                            profiles=profiles))
        paths += [f.receipt_path, f.exodus]
        del f
        gc.collect()
    base, scaled = records
    assert base['reference_spacing'] == scaled['reference_spacing']
    changes = []
    for a, b in zip(base['profiles'], scaled['profiles']):
        assert a['reference_x_over_own_half_damage_tip'] == b['reference_x_over_own_half_damage_tip']
        changes.append(dict(reference_x_over_own_half_damage_tip=a['reference_x_over_own_half_damage_tip'],
                            first_off_axis_damage_change=b['damage'][1]-a['damage'][1],
                            median_tail_offset_change=b['median_tail_offset']-a['median_tail_offset'],
                            deformed_normal_spacing_change=b['first_deformed_normal_spacing']-a['first_deformed_normal_spacing'],
                            idealized_first_pair_tail_energy_change=b['idealized_fixed_first_pair_tail_energy']-a['idealized_fixed_first_pair_tail_energy']))
    result = dict(scope=__doc__, diagnostic_completed=True, records=records, changes=changes,
                  joint_small_opening_path=True, isolated_strain_refinement=False,
                  exact_loading_schedule_matched=True, same_reference_mesh_spacing=True,
                  mesh_causation_proven=False, critical_toughness_fitted=False,
                  full_Wilson_Landis_agreement_verified=False, physical_opening_identified=False,
                  canonical_manuscript_changed=False, bindings={str(p): sha(p) for p in paths})
    out = E/(args.name+'.json')
    assert not out.exists()
    out.write_text(json.dumps(result, indent=2)+'\n')
    print(out)
    for r in records:
        print(r['case'], r['whole_fracture_energy_ratio'], r['profiles'][2]['median_tail_offset'], r['profiles'][2]['damage'][1])
    print('middle station change', changes[2])


if __name__ == '__main__':
    main()
