"""Measure actual deformation amplitudes in the matched finite-model benchmarks.

The scalar opening parameter is not itself a measured strain. Sample every
bulk cell at fifth-order volume points and reference corners/edge centers.
Compare Green strain with the infinitesimal strain of the same saved field.
These diagnostics do not establish convergence of the coupled solution.
"""
from pathlib import Path
import argparse, json, os
import numpy as np
from circular_kgd_fields import Fields
from verify_kgd_bracket_prefix import checked, sha


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cases', nargs='+', required=True)
    parser.add_argument('--name', required=True)
    parser.add_argument('--cpu', type=int, required=True)
    args = parser.parse_args()
    os.sched_setaffinity(0, {args.cpu})
    os.nice(10)
    E = Path('validation/evidence/reference-model')
    cases = args.cases
    q, _ = np.polynomial.legendre.leggauss(3)
    samples = [(x, y) for x in q for y in q] + [(x, y) for x in [-1., 0., 1.] for y in [-1., 0., 1.]]
    records = []
    paths = [Path(__file__), Path(__file__).with_name('circular_kgd_fields.py')]
    for case in cases:
        suite_path = E / (case + '-constraint-audits-r3-execution.json')
        suite = checked(suite_path)
        assert suite['passed'] and suite['physical_tolerances_unchanged']
        f = Fields(case)
        assert f.p['beta_s'] == 0 and f.p['water_bulk'] == 0
        paths += [suite_path, f.receipt_path, f.exodus]
        for row in suite['stages']:
            gate = checked(row['receipt'])
            assert gate['passed'] and gate['bindings'][str(f.exodus)] == sha(f.exodus)
        k = len(f.times)-1
        elements = np.arange(len(f.conn))
        Hmax = linear_max = correction_max = rotation_max = Jmax = 0.
        for xi, eta in samples:
            state = f.state(k, elements, xi, eta)
            H = state['F']-np.eye(3)
            transpose = H.swapaxes(-1, -2)
            linear = (H+transpose)/2
            correction = transpose@H/2
            Hmax = max(Hmax, float(np.max(np.linalg.norm(H, axis=(-2, -1)))))
            linear_max = max(linear_max, float(np.max(np.linalg.norm(linear, axis=(-2, -1)))))
            correction_max = max(correction_max, float(np.max(np.linalg.norm(correction, axis=(-2, -1)))))
            rotation_max = max(rotation_max, float(np.max(np.linalg.norm((H-transpose)/2, axis=(-2, -1)))))
            Jmax = max(Jmax, float(np.max(abs(state['J']-1))))
        records.append(dict(case=case, state=k, opening_scale=f.p['opening_scale'],
                            normalized_time=float(f.times[k]/f.p['time_scale']),
                            damaged_grain_compliance=f.p['beta_s'], bulk_cells=len(elements),
                            reference_sample_points_per_cell=len(samples),
                            maximum_sampled_F_minus_I_frobenius=Hmax,
                            maximum_sampled_infinitesimal_strain_frobenius=linear_max,
                            maximum_sampled_Green_minus_infinitesimal_strain_frobenius=correction_max,
                            quadratic_correction_over_maximum_linear_strain=correction_max/linear_max,
                            maximum_sampled_skew_displacement_gradient_frobenius=rotation_max,
                            maximum_sampled_absolute_J_minus_one=Jmax))
    result = dict(scope=__doc__, diagnostic_completed=True, records=records,
                  equation_trace='eq:ct-native-wl-kinematics; H=F-I, infinitesimal strain=sym H, Green strain=sym H+H^T H/2',
                  current_volume_potential_or_material_changed=False,
                  matched_benchmark_zero_damaged_grain_compliance_verified=True,
                  physical_finite_compliance_runs_required_to_match_Wilson_Landis=False,
                  case_selection_does_not_establish_an_isolated_strain_refinement=True,
                  sampled_maxima_are_not_certified_continuous_global_bounds=True,
                  coupled_small_strain_convergence_established=False, full_KGD_agreement_verified=False,
                  bindings={str(p): sha(p) for p in paths})
    out = E / (args.name + '.json')
    assert not out.exists()
    out.write_text(json.dumps(result, indent=2) + '\n')
    print(out)
    for row in records:
        print(row['case'], row['maximum_sampled_F_minus_I_frobenius'], row['quadratic_correction_over_maximum_linear_strain'])


if __name__ == '__main__':
    main()
