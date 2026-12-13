"""Check a point-inlet flux-norm witness and retain measured exterior errors.

The analytical witness concerns the continuum reference volume flux near a
two-dimensional point source with integrable storage. It does not identify
the cause of a finite-mesh discrepancy or change any acceptance criterion.
"""
from pathlib import Path
import argparse
import json
import numpy as np

from verify_kgd_bracket_prefix import checked, sha


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name', required=True)
    parser.add_argument('--localizations', nargs='+', required=True)
    args = parser.parse_args()
    evidence = Path('validation/evidence/reference-model')
    output = evidence / (args.name + '.json')
    assert not output.exists()
    # Normalized radial witness: Div(W)=-storage away from the corner source.
    angle, rate, storage, outer = np.pi / 2, 1., .25, 1.
    nodes, weights = np.polynomial.legendre.leggauss(96)
    records = []
    for level in range(1, 17):
        inner = 2. ** -level
        lo, hi = np.log(inner), np.log(outer)
        radius = np.exp((hi + lo) / 2 + nodes * (hi - lo) / 2)
        radial = rate / (angle * radius) - storage * radius / 2
        quadrature = float((hi - lo) / 2 * weights @
                           (angle * radius ** 2 * radial ** 2))
        exact = (rate ** 2 / angle * np.log(outer / inner)
                 - rate * storage / 2 * (outer ** 2 - inner ** 2)
                 + storage ** 2 * angle / 16 * (outer ** 4 - inner ** 4))
        np.testing.assert_allclose(quadrature, exact, rtol=2e-13, atol=1e-14)
        records.append(dict(inner_radius=inner, squared_L2_norm=quadrature,
                            independent_antiderivative=float(exact)))
    increments = np.diff([row['squared_L2_norm'] for row in records])
    asymptotic = rate ** 2 / angle * np.log(2.)
    np.testing.assert_allclose(increments[-1], asymptotic, rtol=1e-8)
    exterior = []
    paths = [Path(__file__)]
    for name in args.localizations:
        path = evidence / (name + '.json')
        data = checked(path)
        assert data['diagnostic_completed']
        bins = data['partition_by_reference_x']
        assert bins[0]['reference_x_range'] == [0., 1.]
        assert bins[1]['reference_x_range'][0] == 1.
        error = sum(row['squared_error'] for row in bins[1:])
        norm = sum(row['fine_squared_norm'] for row in bins[1:])
        all_error = sum(row['squared_error'] for row in bins)
        all_norm = sum(row['fine_squared_norm'] for row in bins)
        np.testing.assert_allclose(np.sqrt(all_error / all_norm),
                                   data['global_relative_flux_L2_difference'],
                                   rtol=2e-13)
        exterior.append(dict(localization=name,
            actual_normalized_times=data['actual_normalized_times'],
            reference_x=[1., 40.], reference_y=[0., 4.],
            squared_flux_difference=float(error), fine_squared_flux_norm=float(norm),
            relative_flux_L2_difference=float(np.sqrt(error / norm))))
        paths.append(path)
    result = dict(scope=__doc__, passed=True,
        analytical_assumptions=[
            'Nonzero point volume rate at the reference wedge corner',
            'Impermeable straight wedge sides away from the source',
            'Locally integrable reference-volume storage rate',
            'Reference flux with normal traces on almost every inlet-centered arc'],
        theorem='Cauchy-Schwarz gives an annular lower bound proportional to log(r0/epsilon).',
        current_flux_norm_equivalence_condition='F/J and its inverse locally bounded',
        normalized_witness=dict(wedge_angle=angle, rate=rate, storage=storage,
                                outer_radius=outer, records=records,
                                asymptotic_squared_norm_increment=float(asymptotic)),
        measured_exterior_mesh_differences=exterior,
        finite_mesh_discrepancy_cause_proved=False,
        finite_mesh_temporal_gate_invalidated=False,
        acceptance_gates_changed=False, convergence_verified=False,
        physical_opening_resolution_verified=False,
        manuscript_claim_changed=False,
        bindings={str(p): sha(p) for p in paths})
    output.write_text(json.dumps(result, indent=2) + '\n')
    print(output, flush=True)


if __name__ == '__main__':
    main()
