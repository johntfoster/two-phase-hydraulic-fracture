"""Compare far-intact water inventory with the finite law's Biot linearization.

This diagnostic uses solved frozen fields. It does not assert that a prefix
reproduces KGD or that matrix storage is the sole cause of a discrepancy.
"""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
from circular_kgd_fields import basis


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('capture')
    parser.add_argument('--name', required=True)
    a = parser.parse_args()
    evidence = Path('validation/evidence/reference-model')
    target = evidence / (a.name + '.json')
    assert not target.exists()
    source = evidence / (a.capture + '.json')
    capture = json.loads(source.read_text())
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    assert capture['passed']
    for path, digest in capture['bindings'].items():
        assert sha(path) == digest, path
    packet = Path(capture['packet'])
    f = np.load(packet)
    p = capture['parameters']
    conn = f['connectivity']
    X = f['points'][conn]
    # A tighter subset than the inventory partition excludes the damage tail.
    damage = f['nodal_d'][[0, -1]][:, conn[:, :4]]
    selected = np.max(damage, axis=(0, 2)) < 1e-6
    assert selected.any()
    B = 1 - p['K'] / p['K_s']
    storage = (p['reference_solid_fraction'] - p['K'] / p['K_s']) / p['K_s']
    assert B > 0 and storage > 0
    area = np.zeros(len(conn))
    pressure_term = np.zeros(len(conn))
    strain_term = np.zeros(len(conn))
    z, weights = np.polynomial.legendre.leggauss(3)
    for x, wx in zip(z, weights):
        for y, wy in zip(z, weights):
            _, G, P, _ = basis(x, y)
            jac = np.einsum('eni,nj->eij', X, G[0])
            det = np.linalg.det(jac)
            assert det.min() > 0
            dN = np.einsum('ni,eij->enj', G[0], np.linalg.inv(jac))
            weight = wx * wy * det
            area += weight
            for state, sign in [(0, -1), (-1, 1)]:
                u = np.stack([f['nodal_' + v][state, conn] for v in ['ux', 'uy']], axis=-1)
                gradient = np.einsum('eni,enj->eij', u, dN)
                pressure = (np.einsum('n,en->e', P[0], f['nodal_pw'][state, conn[:, :4]])
                            + f['cell_pressure_cell'][state])
                strain_term += sign * weight * B * np.trace(gradient, axis1=1, axis2=2)
                pressure_term += sign * weight * storage * pressure
    solved = (f['cell_water_mass_cell'][-1] - f['cell_water_mass_cell'][0]) * area
    linear = pressure_term + strain_term
    error = solved - linear
    integrated = float(solved[selected].sum())
    denominator = float(np.abs(solved[selected]).sum())
    assert denominator > 0
    expected = p['source_quarter_rate'] * (f['times'][-1] - f['times'][0])
    result = dict(
        diagnostic_completed=True, scope=__doc__, capture=str(source),
        regime=p['regime'], reference_storage=storage, intact_B=B,
        equation='Delta m_w/rho_w0 = B div_X(Delta u) + c Delta p + higher-order terms, in far-intact cells',
        selected_cells=int(selected.sum()), selected_reference_area=float(area[selected].sum()),
        maximum_corner_damage=1e-6,
        solved_inventory_increment=integrated,
        linear_pressure_increment=float(pressure_term[selected].sum()),
        linear_strain_increment=float(strain_term[selected].sum()),
        linear_prediction_increment=float(linear[selected].sum()),
        integrated_difference=float(error[selected].sum()),
        sum_absolute_cell_difference_over_absolute_inventory=float(np.abs(error[selected]).sum()/denominator),
        selected_inventory_fraction_of_injection=float(integrated/expected),
        KGD_agreement_verified=False, sole_cause_of_discrepancy_established=False,
        bindings={str(path): sha(path) for path in [Path(__file__), source, packet,
                  Path(__file__).with_name('circular_kgd_fields.py')]})
    target.write_text(json.dumps(result, indent=2) + '\n')
    print(target, json.dumps({k: v for k, v in result.items() if k != 'bindings'}), flush=True)


if __name__ == '__main__':
    main()
