"""Independent circular exterior elasticity reference, before MOOSE adoption.

Only the intact far field is linearized. This does not replace the active
finite interior solid or assert the published DtN implementation is matched.
"""
from pathlib import Path
import argparse
import hashlib
import json

import numpy as np
import sympy as sp


def restoring_matrix(n, G, lam, radius):
    if n == 0:
        return np.array([[2*G/radius]])
    kappa = (lam+3*G)/(lam+G)
    a, b = n+1+(n-1)/kappa, n+1-(n-1)/kappa
    return G/radius*np.array([[a, b], [b, a]])


def radial_basis(n, G, lam):
    return np.array([1-n, -1-n, n-1, n+1]), np.array([
        [(lam+G)*n+2*G, 1, 1, (lam+G)*n-2*G],
        [(lam+G)*n-2*lam-4*G, 1, -1, -(lam+G)*n-2*lam-4*G]])


def traction_column(n, G, lam, power, a, b):
    rr = 2*G*power*a+lam*((power+1)*a+n*b)
    rt = G*((power-1)*b-n*a)
    return np.array([rr, rt])


def symbolic_check():
    n, G, lam = sp.symbols('n G lambda', positive=True)
    powers, V = [1-n, -1-n, n-1, n+1], sp.Matrix([
        [(lam+G)*n+2*G, 1, 1, (lam+G)*n-2*G],
        [(lam+G)*n-2*lam-4*G, 1, -1, -(lam+G)*n-2*lam-4*G]])
    T = []
    for j, power in enumerate(powers):
        a, b = V[:, j]
        rr = 2*G*power*a+lam*((power+1)*a+n*b)
        tt = 2*G*(a+n*b)+lam*((power+1)*a+n*b)
        rt = G*((power-1)*b-n*a)
        assert sp.factor(power*rr+n*rt-tt) == 0
        assert sp.factor((power+1)*rt-n*tt) == 0
        T.append(sp.Matrix([rr, rt]))
    direct = -sp.Matrix.hstack(*T[:2])*V[:, :2].inv()
    kappa = (lam+3*G)/(lam+G)
    proposed = G*sp.Matrix([[n+1+(n-1)/kappa, n+1-(n-1)/kappa],
                            [n+1-(n-1)/kappa, n+1+(n-1)/kappa]])
    assert sp.simplify(direct-proposed) == sp.zeros(2)
    return dict(navier_equilibrium_all_four_powers_exact=True,
                decaying_basis_traction_identity_exact=True,
                unit_radius_matrix=str(proposed))


def exterior_energy(n, G, lam, radius, amplitude):
    """Integrate strain energy over R<r<infinity, 0<theta<pi/2.

    t=R/r maps the complete exterior to0<t<1. Angular squares have
    integral pi/4 for every retained nonzero even Fourier mode.
    """
    powers, basis = radial_basis(n, G, lam)
    powers, basis = powers[:2], basis[:, :2]
    coefficients = np.linalg.solve(basis, amplitude)
    nodes, weights = np.polynomial.legendre.leggauss(80)
    t, weights = (nodes+1)/2, weights/2
    radial = t[:, None]**(-powers[None, :])*coefficients[None, :]
    a, b = radial*basis[0], radial*basis[1]
    rr = np.sum(a*powers, axis=1)*t/radius
    tt = np.sum(a+n*b, axis=1)*t/radius
    rt = .5*np.sum((powers-1)*b-n*a, axis=1)*t/radius
    density = lam/2*(rr+tt)**2+G*(rr**2+tt**2+2*rt**2)
    return float(np.dot(weights, density*radius**2/t**3)*np.pi/4)


def clamped_annulus(n, G, lam, radius, ratio):
    if n == 0:
        return np.array([[2/radius*(G+(lam+G)/ratio**2)/(1-1/ratio**2)]])
    powers, V = radial_basis(n, G, lam)
    # Normalize growing coefficients at the outer circle for conditioning.
    inner = V.copy(); inner[:, 2:] *= ratio**(-powers[None, 2:])
    outer = V.copy(); outer[:, :2] *= ratio**powers[None, :2]
    T = np.column_stack([traction_column(n, G, lam, s, *V[:, j]) for j, s in enumerate(powers)])
    T[:, 2:] *= ratio**(-powers[None, 2:])
    coefficients = np.linalg.solve(np.vstack([inner, outer]), np.vstack([np.eye(2), np.zeros((2, 2))]))
    assert np.max(abs(np.vstack([inner, outer])@coefficients-np.vstack([np.eye(2), np.zeros((2, 2))]))) < 1e-12
    return -T@coefficients/radius


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--name', default='circular-exterior-reference-r1')
    args = parser.parse_args()
    evidence = Path('validation/evidence/reference-model')/(args.name+'.json')
    assert not evidence.exists()
    symbolic = symbolic_check()
    records, annuli = [], []
    for material, G, bulk in [('drained', .375, .625), ('sealed_reference', .375, 1.2824675324675325),
                              ('nearly_incompressible', .375, 125.)]:
        lam = bulk-2*G/3
        for radius in (1., 17.):
            for n in (2, 4, 8, 16):
                D = restoring_matrix(n, G, lam, radius)
                assert np.min(np.linalg.eigvalsh(D)) > 0
                for amplitude in (np.array([.3, -.7]), np.array([1., 1.]), np.array([1., -1.])):
                    volume = exterior_energy(n, G, lam, radius, amplitude)
                    work = .5*np.pi*radius/4*amplitude@D@amplitude
                    defect = abs(volume/work-1)
                    assert defect < 5e-12, (material, radius, n, defect)
                    # Dropping modal cross-coupling must be detected by work.
                    wrong_work = .5*np.pi*radius/4*amplitude@np.diag(np.diag(D))@amplitude
                    wrong_defect = abs(wrong_work/work-1)
                    assert wrong_defect > .005
                    records.append(dict(material=material, G=G, bulk=bulk, radius=radius, mode=n,
                                        amplitude=amplitude.tolist(), eigenvalues=np.linalg.eigvalsh(D).tolist(),
                                        exterior_volume_energy=volume, boundary_energy=float(work),
                                        relative_work_defect=defect, missing_coupling_relative_defect=wrong_defect))
            for n in (0, 2, 4, 8):
                D = restoring_matrix(n, G, lam, radius)
                previous = float('inf')
                for ratio in (2., 4., 8., 16., 32., 64.):
                    finite = clamped_annulus(n, G, lam, radius, ratio)
                    defect = np.linalg.norm(finite-D)/np.linalg.norm(D)
                    assert np.max(abs(finite-finite.T)) < 1e-12
                    assert np.min(np.linalg.eigvalsh(finite-D)) > -1e-12
                    assert defect <= previous+1e-12, (material, n, radius, ratio, defect, previous)
                    previous = defect
                    annuli.append(dict(material=material, radius=radius, mode=n, outer_to_inner_radius=ratio,
                                       relative_operator_defect=float(defect)))
    result = dict(scope='Independent circular elastic exterior reference for eventual boundary verification; no new MOOSE object, constitutive law, coupled-field result or source-DtN match.',
                  modes='Quarter symmetry: axisymmetric radial and even Fourier modes >=2; no rigid translation, rotation or remote load.',
                  scientific_limits='Linearization of intact far field only. Drained/sealed selection, pore-pressure loading, circle mesh coupling, finite-interior consistency and mode convergence remain unresolved before production adoption.',
                  symbolic=symbolic, work_checks=records, annulus_checks=annuli,
                  maximum_relative_work_defect=max(r['relative_work_defect'] for r in records),
                  minimum_negative_control_defect=min(r['missing_coupling_relative_defect'] for r in records),
                  driver_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    evidence.write_text(json.dumps(result, indent=2)+'\n')
    print(evidence, result['maximum_relative_work_defect'], result['minimum_negative_control_defect'])


if __name__ == '__main__':
    main()
