"""Separate unloaded Q1 interpolation error from the loaded first-cell profile.

The variational comparison uses F=I, unit mineral volume and a semi-infinite
uniform Q1 line. It is not a bound on the full coupled finite-deformation
energy, a physical aperture, or a fitted fracture toughness.
"""
from pathlib import Path
import json
import numpy as np
from scipy.linalg import solve_banded
from verify_kgd_bracket_prefix import checked, sha


def coefficients(h, ell):
    c = h/(3*ell)+ell/h
    cross = h/(3*ell)-2*ell/h
    alpha = np.sqrt(1+h*h/(12*ell*ell))
    ratio = -cross/(2*(c+alpha))
    return c, cross, alpha, ratio


def controls():
    rows = []
    for h in [.2, .5, 1.]:
        ell = 2.
        c, cross, alpha, ratio = coefficients(h, ell)
        n = int(np.ceil(40*ell/h))
        matrix = np.zeros((3, n-1))
        matrix[1] = 2*c
        matrix[0, 1:] = cross/2
        matrix[2, :-1] = cross/2
        rhs = np.zeros(n-1)
        rhs[0] = -cross/2
        d = np.r_[1., solve_banded((1, 1), matrix, rhs), 0.]
        energy = np.sum(c*(d[:-1]**2+d[1:]**2)+cross*d[:-1]*d[1:])
        assert abs(energy-alpha) < 2e-13
        assert abs(d[1]-ratio) < 2e-13
        rows.append(dict(h=h, ell=ell, exact_unloaded_Q1_energy=alpha,
                         independent_finite_line_energy=float(energy),
                         exact_first_node=ratio, independent_first_node=float(d[1]),
                         relative_interpolation_excess=alpha-1))
    return rows


def main():
    E = Path('validation/evidence/reference-model')
    source = E/'KGD-loaded-damage-width-hypothesis-r1.json'
    old = checked(source)
    assert old['diagnostic_completed']
    h, ell = old['reference_spacing'], old['damage_length']
    c, cross, alpha, ratio = coefficients(h, ell)
    rows = []
    for row in old['records']:
        stations = []
        for p in row['profiles']:
            d0, d1 = p['peak_damage'], p['first_off_axis_damage']
            excess = (c+alpha)*(d1-ratio*d0)**2
            constrained = c*d0*d0+cross*d0*d1+(c+alpha)*d1*d1
            assert abs(constrained-(alpha*d0*d0+excess)) < 2e-14
            stations.append(dict(reference_x_over_half_damage_tip=p['reference_x_over_half_damage_tip'],
                                 measured_center_damage=d0, measured_first_node_damage=d1,
                                 unloaded_optimal_first_node=ratio*d0,
                                 unloaded_minimum_energy_over_Gc=alpha*d0*d0,
                                 measured_first_pair_with_optimal_remaining_tail_energy_over_Gc=constrained,
                                 excess_due_to_first_pair_over_unloaded_Q1_minimum=excess))
        rows.append(dict(state=row['state'], normalized_injected_volume=row['normalized_injected_volume'],
                         actual_whole_fracture_energy_ratio=row['actual_damage_energy_over_Gc_times_contour_length'],
                         stations=stations))
    out = E/'KGD-first-cell-energy-diagnostic-r1.json'
    assert not out.exists()
    result = dict(scope=__doc__, diagnostic_completed=True, analytical_controls=controls(),
                  uniform_Q1_minimum_energy_formula='sqrt(1+h^2/(12*ell^2))*d0^2',
                  extra_energy_at_fixed_first_pair_formula='(h/(3*ell)+ell/h+sqrt(1+h^2/(12*ell^2)))*(d1-r*d0)^2',
                  reference_spacing=h, damage_length=ell, records=rows,
                  interpretation='The unloaded interpolation floor and the loaded first-cell shape are distinct. Compare the latter at matched mesh stages before attributing it to discretization.',
                  actual_coupled_energy_lower_bound_claimed=False, mesh_causation_proven=False,
                  material_or_solver_changed=False, canonical_manuscript_changed=False,
                  bindings={str(p): sha(p) for p in [Path(__file__), source]})
    out.write_text(json.dumps(result, indent=2)+'\n')
    print(out)
    print('unloaded minimum', alpha, 'optimal first-node ratio', ratio)
    for row in rows:
        print(row['state'], row['stations'][2])


if __name__ == '__main__':
    main()
