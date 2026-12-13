"""Separate fixed-field tensile and compressive elastic quadrature sensitivity.

This is postprocessing of a qualified coarse field. No solved equation,
material coefficient, nonlinear tolerance or recorded balance is changed.
It does not establish the cause of a coupled pressure discrepancy.
"""
from pathlib import Path
import json
import os
import numpy as np
from circular_kgd_fields import Fields
from verify_kgd_bracket_prefix import checked, sha


def main():
    os.sched_setaffinity(0, {8})
    E = Path('validation/evidence/reference-model')
    name = 'KGD-first-row-split-quadrature-r1'
    out, plan = E / (name + '.json'), E / (name + '-plan.json')
    assert not out.exists() and not plan.exists()
    source = E / 'KGD-temporal-energy-quadrature-r1.json'
    previous = checked(source)
    assert previous['passed']
    f = Fields(previous['source_case'])
    centroid = f.X[:, :4].mean(axis=1)
    tip = checked(E / 'KGD-coarse-temporal-refinement-recovered-comparison-r2.json')['records'][-1]['half_damage_tip']
    cells = np.flatnonzero((abs(centroid[:, 1] - .25) < 1e-12) & (centroid[:, 0] < tip))
    assert len(cells) > 1 and 0 in cells
    paths = [Path(__file__), source, f.receipt_path, f.exodus,
             Path(__file__).with_name('circular_kgd_fields.py'),
             Path(__file__).with_name('batched_pressure_potential.py')]
    plan.write_text(json.dumps(dict(scope=__doc__, orders=[4, 12, 24, 48],
        hypotheses=[
            'Compressed portions of the quadratic displacement field dominate the elastic integration difference.',
            'The degraded tensile contribution instead dominates the difference.',
            'Neither component attribution proves a pressure-error cause.'
        ], selected_cells=cells.tolist(), single_logical_cpu=8,
        maximum_rule=48, additional_nonlinear_solves=0,
        bindings={str(p): sha(p) for p in paths}), indent=2) + '\n')
    paths.append(plan)
    G, K, shape = (float(getattr(f.data, key)[0]) for key in ['G', 'K', 'shape'])
    rows = []
    for order in [4, 12, 24, 48]:
        x, w = np.polynomial.legendre.leggauss(order)
        xi, eta = np.meshgrid(x, x)
        qw = np.outer(w, w).ravel()
        count = order * order
        elements = np.repeat(cells, count)
        s = f.state(-1, elements, np.tile(xi.ravel(), len(cells)),
                    np.tile(eta.ravel(), len(cells)), material=True)
        eigenvalues = np.linalg.eigvalsh(np.swapaxes(s['F'], -1, -2) @ s['F'])
        assert eigenvalues.min() > 0
        e = np.log(eigenvalues) / 2
        tr = e.sum(axis=1)
        lam = K - 2 * G / 3
        plus = lam * np.maximum(tr, 0)**2 / 2 + G * np.maximum(e, 0).__pow__(2).sum(axis=1)
        minus = lam * np.minimum(tr, 0)**2 / 2 + G * np.minimum(e, 0).__pow__(2).sum(axis=1)
        dev = 2 * (e - tr[:, None] / 3)
        drained = G * np.sum(np.expm1(dev) - dev, axis=1) / 2 + K * tr**2 / 2
        spectral = plus + minus
        ratio = np.ones_like(spectral)
        np.divide(drained, spectral, out=ratio, where=spectral >= 1e-24 * (K + G))
        degradation = -shape * np.expm1(np.log((shape-1)/shape) * (1-s['d'])**2)
        tensile = ratio * degradation * plus
        compressive = ratio * minus
        dv = np.tile(qw, len(cells)) * s['reference_det']
        te = (dv * tensile).reshape(len(cells), count).sum(axis=1)
        ce = (dv * compressive).reshape(len(cells), count).sum(axis=1)
        normal_compressed = s['F'][:, 1, 1] < 1
        row = dict(order=order, cells=len(cells), tensile_elastic_energy=float(te.sum()),
            compressive_elastic_energy=float(ce.sum()), elastic_energy=float((te+ce).sum()),
            first_cell_tensile_energy=float(te[0]), first_cell_compressive_energy=float(ce[0]),
            normal_compressed_reference_area=float(np.sum(dv * normal_compressed)),
            reference_area=float(dv.sum()), minimum_normal_stretch=float(s['F'][:, 1, 1].min()))
        if order in [4, 12]:
            with np.load(previous['per_cell_arrays']) as a:
                expected = float(a['order'+str(order)][cells, 1].sum())
            row['relative_total_elastic_reader_error'] = abs(row['elastic_energy'] / expected - 1)
            assert row['relative_total_elastic_reader_error'] < 1e-10
        rows.append(row)
        print(row, flush=True)
    u = f.u[-1, 0, :, 1]
    difference = float(u[3] - u[0])
    midpoint_ratio = float((u[7] - u[0]) / difference)
    zero = float((1 - 4*midpoint_ratio) / (4 - 8*midpoint_ratio))
    delta_t = rows[-1]['tensile_elastic_energy'] - rows[0]['tensile_elastic_energy']
    delta_c = rows[-1]['compressive_elastic_energy'] - rows[0]['compressive_elastic_energy']
    out.write_text(json.dumps(dict(scope=__doc__, passed=True, source_case=previous['source_case'],
        source_fields_unchanged=True, selected_cells=cells.tolist(), records=rows,
        order4_to48_signed_differences=dict(tensile_energy=delta_t, compressive_energy=delta_c,
            elastic_energy=delta_t+delta_c),
        first_cell_symmetry_trace=dict(normal_displacement_difference=difference,
            midpoint_ratio=midpoint_ratio, zero_normal_displacement_gradient_at_fraction=zero,
            this_trace_is_not_a_physical_opening=True),
        quadrature_convergence_claimed=False, pressure_error_cause_established=False,
        new_nonlinear_solves=False, physical_balance_gates_unchanged=True,
        bindings={str(p): sha(p) for p in paths}), indent=2) + '\n')
    print(out, flush=True)


if __name__ == '__main__':
    main()
