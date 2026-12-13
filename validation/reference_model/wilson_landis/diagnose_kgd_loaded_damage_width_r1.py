"""Test a loaded damage-band width explanation without fitting toughness.

A unit-peak profile constant over half-width b and exponential beyond it has
two-sided AT2 energy Gc(1+b/ell). This is an analytical diagnostic, not a new
constitutive law, physical opening, critical toughness or mesh correction.
"""
from pathlib import Path
import json, os
import numpy as np
from scipy.integrate import quad
from circular_kgd_fields import Fields
from rectangular_core_lookup import RectangularCore
from verify_kgd_bracket_prefix import checked, sha


def main():
    os.sched_setaffinity(0, {0})
    os.nice(10)
    E = Path('validation/evidence/reference-model')
    ep = E / 'KGD-three-target-pressure-damage-energy-r1.json'
    energy = checked(ep)
    assert energy['passed']
    case = energy['case']
    f = Fields(case)
    wp = E / (case + '-stable-enrichment-work-r1.json')
    work = checked(wp)
    op = E / (case + '-qualified-observables-r1.json')
    observables = checked(op)
    assert work['case'] == observables['case'] == case
    assert work['bindings'][str(f.exodus)] == sha(f.exodus)
    core = RectangularCore(f.X, f.p['core_half_width'], f.p['core_height'])
    ell, h = f.p['ell_s'], f.p['spacing']
    controls = []
    for b in [0., .2, .5]:
        flat = quad(lambda y: 1/ell, 0, b)[0]
        tail = quad(lambda y: 2*np.exp(-2*(y-b)/ell)/ell, b, b+40*ell, epsabs=1e-12)[0]
        exact = 1+b/ell
        assert abs(flat+tail-exact) < 1e-12
        controls.append(dict(half_plateau_width=b, numerical_energy_over_Gc=flat+tail,
                             exact_energy_over_Gc=exact))
    records = []
    for old in energy['records']:
        k = old['state']
        if k == 0:
            continue
        a = old['half_damage_reference_tip']
        profiles = []
        for fraction in [.1, .25, .5, .75, .9]:
            y = np.array([0., h, 1., 2., 3., 4.])
            eid, xi, eta = core.locate(np.full_like(y, fraction*a), y)
            d = f.state(k, eid, xi, eta)['d']
            assert np.min(d) > 0 and d[0] > 0
            offsets = y[2:]+ell*np.log(d[2:]/d[0])
            profiles.append(dict(reference_x_over_half_damage_tip=fraction,
                                 reference_normal_positions=y.tolist(), damage=d.tolist(),
                                 peak_damage=float(d[0]), first_off_axis_damage=float(d[1]),
                                 exponential_tail_offsets=offsets.tolist(),
                                 median_tail_offset=float(np.median(offsets)),
                                 median_tail_offset_over_reference_spacing=float(np.median(offsets)/h),
                                 plateau_tail_model_energy_over_Gc=float(d[0]**2*(1+np.median(offsets)/ell))))
        row = work['records'][k-1]
        pressure = observables['inlet_pressure_over_sigma0'][k]
        inviscid = observables['analytical_same_volume_reference']['pressure_over_sigma0'][k]
        records.append(dict(state=k, normalized_injected_volume=old['normalized_time'],
                            half_damage_reference_tip=a, profiles=profiles,
                            actual_damage_energy_over_Gc_times_contour_length=old['two_sided_energy_per_contour_length_over_nominal_Gc'],
                            energy_equivalent_unit_peak_plateau_offset=ell*(old['two_sided_energy_per_contour_length_over_nominal_Gc']-1),
                            inlet_minus_first80percent_mean_over_inlet=old['inlet_minus_mean_over_sigma0']/pressure,
                            total_fluid_heating_over_source_power=row['physical_heating']/row['source_power'],
                            numerical_pressure_work_over_source_power=row['numerical_pressure_work']/row['source_power'],
                            inlet_pressure_over_inviscid_reference=pressure/inviscid))
    paths = [Path(__file__), ep, wp, op, f.receipt_path, f.exodus,
             Path(__file__).with_name('circular_kgd_fields.py'), Path(__file__).with_name('rectangular_core_lookup.py')]
    out = E / 'KGD-loaded-damage-width-hypothesis-r1.json'
    assert not out.exists()
    result = dict(scope=__doc__, diagnostic_completed=True, case=case, records=records,
                  reference_spacing=h, damage_length=ell, analytical_controls=controls,
                  current_interpretation='Loaded damage profiles and excess surface-energy component are consistent with a near-plateau on the coarse normal mesh; causation remains unproven.',
                  discriminating_prediction='At matched histories and stages, test whether the tail offset scales with normal element spacing. A converged physical offset would contradict a purely mesh-width explanation.',
                  next_comparison='Corrected r2 exact-history coarse/fine replay and its separate wake/spacing measurement',
                  physical_opening_inferred=False, critical_toughness_measured=False, nominal_Gc_recalibrated=False,
                  original_target_definition_or_pressure_history_changed=False, mesh_causation_proven=False,
                  canonical_manuscript_changed=False, bindings={str(p): sha(p) for p in paths})
    out.write_text(json.dumps(result, indent=2) + '\n')
    print(out)
    for row in records:
        middle = row['profiles'][2]
        print(row['state'], middle['median_tail_offset'], row['energy_equivalent_unit_peak_plateau_offset'],
              row['inlet_minus_first80percent_mean_over_inlet'], row['total_fluid_heating_over_source_power'])


if __name__ == '__main__':
    main()
