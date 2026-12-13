"""Measure fixed-field energy quadrature sensitivity without changing a solve.

The qualified coarse endpoint is held fixed. Reference bulk energy excludes
the exterior modal energy. Components use the existing independent material
reader. This diagnostic neither qualifies pressure convergence nor changes
the quadrature used by any recorded physical balance.
"""
from pathlib import Path
import json
import os
import numpy as np
from circular_kgd_fields import Fields
from verify_kgd_bracket_prefix import checked, sha


def main():
    os.sched_setaffinity(0, {12})
    E = Path('validation/evidence/reference-model')
    name = 'KGD-temporal-energy-quadrature-r1'
    out = E / (name + '.json')
    plan = E / (name + '-plan.json')
    arrays = Path('build/reference-model/wilson-landis') / (name + '.npz')
    assert not out.exists() and not plan.exists() and not arrays.exists()
    case = 'KGD-coarse-temporal-dt0p005-to0p292743-r1'
    comparison_path = E / 'KGD-coarse-temporal-refinement-recovered-comparison-r2.json'
    comparison = checked(comparison_path)
    assert comparison['passed']
    record = next(r for r in comparison['records'] if r['case'] == case)
    field = Fields(case)
    run = checked(field.receipt_path)
    assert run['passed'] and run['parameters']['beta_s'] == 0
    suite = E / (case + '-constraint-audits-r3-execution.json')
    assert checked(suite)['passed']
    native = E / (case + '-end-explicit-native-readback-r1.json')
    assert checked(native)['exact_native_replay_verified']
    paths = [Path(__file__), comparison_path, field.receipt_path, field.exodus,
             suite, native, Path(__file__).with_name('circular_kgd_fields.py'),
             Path(__file__).with_name('batched_pressure_potential.py')]
    plan.write_text(json.dumps(dict(scope=__doc__, source_case=case,
        orders=[3, 4, 5, 6, 8, 10, 12],
        hypotheses=[
            'The fixed-state bulk energy has appreciable spatial quadrature sensitivity.',
            'Component integrals distinguish elastic spectral integration from mineral/fracture terms.',
            'Any fixed-field sensitivity does not by itself identify a coupled-pressure cause.'
        ], source_fields_unchanged=True, new_nonlinear_solves=False,
        physical_gates_unchanged=True, quadrature_convergence_claimed=False,
        bindings={str(p): sha(p) for p in paths}), indent=2) + '\n')
    paths.append(plan)
    elements = np.arange(len(field.conn))
    data = field.data
    phi0, Gc, ell, K, Ks = (float(getattr(data, key)[0]) for key in ['phi0', 'Gc', 'ell', 'K', 'Ks'])
    saved = {}
    records = []
    for order in [3, 4, 5, 6, 8, 10, 12]:
        points, weights = np.polynomial.legendre.leggauss(order)
        integrated = np.zeros((len(elements), 4))
        for x, wx in zip(points, weights):
            for y, wy in zip(points, weights):
                s = field.state(-1, elements, x, y, material=True)
                spatial = np.einsum('eji,ej->ei', s['inverse'], s['grad_d'])
                h = Gc * (s['d']**2 / ell + ell * np.sum(spatial**2, axis=1)) / 2
                chi = s['d']**2 * (3 - 2 * s['d'])
                c = (phi0 - K / Ks) / Ks * (1 - chi)
                mineral = c * ((s['pressure'] + h) * s['mineral_volume'])**2 / 2
                fracture = phi0 * s['mineral_volume'] * h
                elastic = s['energy'] - mineral - fracture
                value = np.column_stack([s['energy'], elastic, mineral, fracture])
                assert np.isfinite(value).all()
                integrated += (wx * wy * s['reference_det'])[:, None] * value
        total = integrated.sum(axis=0)
        assert total[0] > 0
        assert abs(total[0] - sum(total[1:])) / total[0] < 1e-12
        saved['order' + str(order)] = integrated
        row = dict(order=order, reference_bulk_energy=float(total[0]),
            elastic_energy=float(total[1]), mineral_energy=float(total[2]),
            fracture_energy=float(total[3]))
        if order in [3, 5]:
            previous = next(r['quarter_reference_energy'] for r in record['energy'] if r['order'] == order)
            row['relative_reader_reproduction_error'] = abs(float(total[0]) / previous - 1)
            assert row['relative_reader_reproduction_error'] < 1e-12
        records.append(row)
        print(order, row, flush=True)
    np.savez_compressed(arrays, **saved)
    paths.append(arrays)
    comparisons = []
    for left, right in zip(records, records[1:]):
        comparisons.append(dict(from_order=left['order'], to_order=right['order'],
            relative_differences={key: (right[key] - left[key]) / right[key]
                for key in ['reference_bulk_energy', 'elastic_energy', 'mineral_energy', 'fracture_energy']}))
    signed = saved['order12'][:, 0] - saved['order4'][:, 0]
    indices = np.argsort(abs(signed))[::-1][:20]
    cell_report = [dict(element_index=int(i), reference_centroid=field.X[i, :4].mean(axis=0).tolist(),
        order4_to12_energy_difference=float(signed[i])) for i in indices]
    out.write_text(json.dumps(dict(scope=__doc__, passed=True, source_case=case,
        normalized_endpoint=record['normalized_endpoint'],
        records=records, adjacent_order_differences=comparisons,
        largest_cell_differences=cell_report, per_cell_arrays=str(arrays),
        source_fields_unchanged=True, physical_balance_gates_unchanged=True,
        new_nonlinear_solves=False, quadrature_convergence_claimed=False,
        pressure_gap_cause_established=False, physical_opening_qualified=False,
        bindings={str(p): sha(p) for p in paths}), indent=2) + '\n')
    print(out, flush=True)


if __name__ == '__main__':
    main()
