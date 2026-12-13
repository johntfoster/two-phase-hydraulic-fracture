"""Check the reversible pressure weak-work identity on a finite Q2 map.

Prescribed positive gas/water fractions and EG1 pressures exercise volume,
interior-face and exterior-traction work. No constitutive or PDE solution
is claimed. The active shear potential and mass fluxes are unchanged.
"""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np


def state(cell, x, y, phase):
    F = np.array([[1+.06*x+.04*y, .04*x], [-.01*y, 1+.04*y-.01*x]])
    if cell:
        bubble, derivative = (x-1)*(2-x), 3-2*x
        F[0,0] += .02*derivative
        F[1,0] += .01*derivative*y*(1-y)
        F[1,1] += .01*bubble*(1-2*y)
    assert np.linalg.det(F) > 0
    cofactor = np.array([[F[1,1], -F[1,0]], [-F[0,1], F[0,0]]])
    pore = .23+.03*np.sin(.7*x)+.02*np.cos(.8*y)
    grad_pore = np.array([.021*np.cos(.7*x), -.016*np.sin(.8*y)])
    saturation = .25+.03*x-.02*y+.01*x*y+.03*cell
    grad_saturation = np.array([.03+.01*y, -.02+.01*x])
    pw = .3+.02*x+.03*y+.04*x*y+.07*cell
    grad_pw = np.array([.02+.04*y, .03+.04*x])
    if phase == 'g':
        phi = pore*saturation
        grad_phi = grad_pore*saturation+pore*grad_saturation
        pressure = pw+.2*saturation
        grad_pressure = grad_pw+.2*grad_saturation
    else:
        assert phase == 'w'
        phi = pore*(1-saturation)
        grad_phi = grad_pore*(1-saturation)-pore*grad_saturation
        pressure, grad_pressure = pw, grad_pw
    assert 0 < phi < 1 and 0 < saturation < 1
    test = np.array([.2+.05*x+.03*y*y, -.1+.02*x*y])
    grad_test = np.array([[.05, .06*y], [.02*y, .02*x]])
    return dict(F=F, cofactor=cofactor, phi=phi, grad_phi=grad_phi,
                pressure=pressure, grad_pressure=grad_pressure,
                test=test, grad_test=grad_test)


def integrate(order, phase):
    nodes, weights = np.polynomial.legendre.leggauss(order)
    nodes, weights = (nodes+1)/2, weights/2
    old_gradient = old_fraction = old_face = 0.
    new_volume = new_face = boundary = 0.
    for cell in (0, 1):
        for x, wx in zip(nodes+cell, weights):
            for y, wy in zip(nodes, weights):
                s = state(cell, x, y, phase)
                old_gradient -= wx*wy*s['pressure']*s['phi']*np.sum(s['cofactor']*s['grad_test'])
                old_fraction -= wx*wy*s['pressure']*np.dot(s['cofactor']@s['grad_phi'], s['test'])
                new_volume += wx*wy*s['phi']*np.dot(s['cofactor']@s['grad_pressure'], s['test'])
        # Include each outer boundary once; the interface is handled below.
        faces = [(cell, None, [-1.,0.])] if cell == 0 else [(cell+1, None, [1.,0.])]
        faces += [(None, 0., [0.,-1.]), (None, 1., [0.,1.])]
        for x0, y0, normal in faces:
            for z, w in zip(nodes, weights):
                x, y = (x0, z) if x0 is not None else (cell+z, y0)
                s = state(cell, x, y, phase)
                boundary -= w*s['pressure']*s['phi']*np.dot(s['cofactor']@normal, s['test'])
    normal_cofactor_error = 0.
    normal_F_jump = 0.
    for y, w in zip(nodes, weights):
        l, r = state(0, 1., y, phase), state(1, 1., y, phase)
        ln, rn = l['cofactor']@np.array([1.,0.]), r['cofactor']@np.array([1.,0.])
        normal_cofactor_error = max(normal_cofactor_error, float(np.max(abs(ln-rn))))
        normal_F_jump = max(normal_F_jump, float(np.max(abs(l['F']-r['F']))))
        traction_test = np.dot(ln, l['test'])
        old_face += w*(l['pressure']+r['pressure'])/2*(l['phi']-r['phi'])*traction_test
        new_face -= w*(l['phi']+r['phi'])/2*(l['pressure']-r['pressure'])*traction_test
    old = old_gradient+old_fraction+old_face
    new = new_volume+new_face+boundary
    assert normal_cofactor_error < 1e-14 and normal_F_jump > .01
    return dict(order=order, phase=phase, old_gradient_work=float(old_gradient),
        old_fraction_gradient_work=float(old_fraction), old_face_work=float(old_face),
        transformed_volume_work=float(new_volume), transformed_face_work=float(new_face),
        exterior_pressure_traction_work=float(boundary), old_work=float(old), new_work=float(new),
        absolute_identity_error=float(abs(old-new)), normal_cofactor_jump=normal_cofactor_error,
        normal_deformation_gradient_jump=normal_F_jump)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    output = Path('validation/evidence/reference-model')/(args.name+'.json')
    assert not output.exists()
    records = [integrate(order, phase) for order in (2, 4, 6, 8, 12) for phase in ('g', 'w')]
    negative = {}
    for phase in ('g', 'w'):
        row = next(r for r in records if r['phase'] == phase and r['order'] == 12)
        assert row['absolute_identity_error'] < 2e-13
        low = next(r for r in records if r['phase'] == phase and r['order'] == 2)
        assert low['absolute_identity_error'] > 100*max(row['absolute_identity_error'], 1e-17)
        negative[phase] = {
            'omit_old_fraction_gradient': abs(row['old_fraction_gradient_work']),
            'omit_old_fraction_face': abs(row['old_face_work']),
            'omit_transformed_pressure_face': abs(row['transformed_face_work']),
            'omit_exterior_traction': abs(row['exterior_pressure_traction_work']),
            'reverse_transformed_face_sign': 2*abs(row['transformed_face_work'])}
        assert all(value > 1e-5 for value in negative[phase].values())
    paths = [Path(__file__), Path('moose_app/src/materials/ADFractureFluidBalance.C'),
             Path('moose_app/src/dgkernels/ADFracturePressureFractionFace.C')]
    result = dict(passed=True, scope=__doc__, records=records, negative_control_work_defects=negative,
        governing_terms=['eq:ct-tractions', 'eq:ct-flow-reference-weak'],
        mapped_geometry='Continuous tensor Q2 displacement; discontinuous normal derivative, common cofactor normal.',
        pressure_space='CG1 plus cell constants, p_g=p_w+0.2S_g',
        transformed_terms='phi cof(F) grad_X(p) dot test; minus average(phi) jump(p) cof(F)N dot test; minus exterior phi p cof(F)N dot test.',
        active_intrinsic_shear_or_constitutive_law_changed=False,
        compiled_assembly_or_PDE_equivalence_verified=False, physical_opening_resolution_verified=False,
        bindings={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})
    with output.open('x') as stream:
        stream.write(json.dumps(result, indent=2)+'\n')
    print(output, max(r['absolute_identity_error'] for r in records if r['order'] == 12), flush=True)


if __name__ == '__main__':
    main()
