"""Elastic upper-half-plane traces for a uniformly pressurized central crack.

This analytical reference resolves the difference between crack-surface
opening and displacement at a documented height. It supplies no alternative
MOOSE solid and does not identify physical sides in a diffuse crack.

For the upper surface, uy(x,0)=2p/Eprime sqrt(a^2-x^2) inside the crack.
Fourier transformation of the plane-strain Navier equations with zero shear
traction gives uy_hat(k,y)=[1+|k|y/(2(1-nu))] exp(-|k|y) uy_hat(k,0).
The Laplace transform of J1(a k)/k evaluates the inverse in closed form.
"""
from pathlib import Path
import argparse
import hashlib
import json

import numpy as np
from scipy.integrate import quad
from scipy.special import j1


def fields(x, y, half_length, pressure, Eprime, nu):
    x, y = np.broadcast_arrays(np.asarray(x, dtype=float), np.asarray(y, dtype=float))
    assert all(np.isfinite(v).all() for v in [x, y]) and np.min(y) >= 0
    assert np.isfinite([half_length, pressure, Eprime, nu]).all()
    assert half_length > 0 and Eprime > 0 and -1 < nu < .5
    s = y-1j*x
    root = np.sqrt(s*s+half_length**2)
    assert np.min(abs(root)) > 0, 'Exact tip stress is singular; retain it as unavailable.'
    A = half_length**2/(root+s)
    B = 1-s/root
    derivative_B = -half_length**2/root**3
    c = 1/(2*(1-nu)); factor = 2*pressure/Eprime
    ux = -factor*c*np.imag((1-2*nu)*A-y*B)
    uy = factor*np.real(A+c*y*B)
    ux_x = -factor*c*np.real((1-2*nu)*B+y*derivative_B)
    ux_y = factor*np.imag(B+c*y*derivative_B)
    uy_x = -factor*np.imag(B-c*y*derivative_B)
    uy_y = factor*np.real((c-1)*B+c*y*derivative_B)
    G = Eprime*(1-nu)/2
    lam = 2*G*nu/(1-2*nu)
    trace = ux_x+uy_y
    return dict(ux=ux, uy=uy, ux_x=ux_x, ux_y=ux_y, uy_x=uy_x, uy_y=uy_y,
                sigma_xx=lam*trace+2*G*ux_x, sigma_yy=lam*trace+2*G*uy_y,
                sigma_xy=G*(ux_y+uy_x))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name', required=True)
    a = parser.parse_args()
    target = Path('validation/evidence/reference-model')/(a.name+'.json')
    assert not target.exists()
    length, pressure, Eprime, nu = 2.3, .017, 1., .25
    checks = {}
    x = np.array([-.99, -.7, 0, .4, .95])*length
    surface = fields(x, 0, length, pressure, Eprime, nu)
    exact_uy = 2*pressure/Eprime*np.sqrt(length*length-x*x)
    checks['surface_displacement_relative'] = float(np.max(abs(surface['uy']-exact_uy))/(2*abs(pressure)*length/Eprime))
    checks['surface_normal_traction_relative'] = float(np.max(abs(surface['sigma_yy']+pressure))/abs(pressure))
    outside = fields(np.array([1.1, 2, 4])*length, 0, length, pressure, Eprime, nu)
    checks['unopened_ligament_displacement_relative'] = float(np.max(abs(outside['uy']))/(2*pressure*length/Eprime))
    checks['whole_line_zero_shear_relative'] = float(max(np.max(abs(surface['sigma_xy'])), np.max(abs(outside['sigma_xy'])))/pressure)
    volume = 4*quad(lambda xx: float(fields(xx, 0, length, pressure, Eprime, nu)['uy']), 0, length, epsabs=1e-12)[0]
    exact_volume = 2*np.pi*pressure*length*length/Eprime
    checks['full_crack_volume_relative'] = float(abs(volume-exact_volume)/exact_volume)
    derivative_defects = []; equilibrium_defects = []; transform_defects = []
    step = length*1e-4
    for xx, yy in [(0, .2), (.3, .1), (.9, .05), (1.1, .1), (2, .7)]:
        xx *= length; yy *= length
        row = fields(xx, yy, length, pressure, Eprime, nu)
        def diff(key, direction):
            delta = np.eye(2)[direction]*step
            values = [fields(xx+n*delta[0], yy+n*delta[1], length, pressure, Eprime, nu)[key] for n in [-2, -1, 1, 2]]
            return (values[0]-8*values[1]+8*values[2]-values[3])/(12*step)
        for component in ['ux', 'uy']:
            for direction, axis in enumerate(['x', 'y']):
                derivative_defects.append(abs(diff(component, direction)-row[component+'_'+axis])/(pressure/Eprime))
        equilibrium_defects += [abs(diff('sigma_xx', 0)+diff('sigma_xy', 1))/(pressure/length),
                                abs(diff('sigma_xy', 0)+diff('sigma_yy', 1))/(pressure/length)]
        # Independent exponentially damped Fourier inversion at y/a>=0.1.
        if yy/length >= .1:
            Y, X = yy/length, xx/length
            integral = quad(lambda t: (0.5 if t == 0 else j1(t)/t)*(1+t*Y/(2*(1-nu)))*np.exp(-Y*t)*np.cos(X*t),
                            0, np.inf, epsabs=1e-10, epsrel=1e-10, limit=2000)[0]
            transform_defects.append(abs(float(row['uy'])-2*pressure*length/Eprime*integral)/(2*pressure*length/Eprime))
    checks['analytical_gradient_vs_fourth_order_difference'] = float(max(derivative_defects))
    checks['normalized_stress_divergence'] = float(max(equilibrium_defects))
    checks['closed_form_vs_independent_Fourier_integral'] = float(max(transform_defects))
    heights = [.1, .5, 1., 2., 4.]
    biases = []
    for length in [5., 25., 50., 75.]:
        for fraction in [0., .5, .9, .99]:
            exact = float(fields(fraction*length, 0, length, pressure, Eprime, nu)['uy'])
            for height in heights:
                value = float(fields(fraction*length, height, length, pressure, Eprime, nu)['uy'])
                biases.append(dict(half_length=length, x_over_half_length=fraction, reference_height=height,
                                   trace_over_surface_displacement=value/exact, relative_trace_bias=(value-exact)/exact))
    gates = {key: 1e-8 for key in checks}
    passed = all(value < gates[key] for key, value in checks.items())
    paths = [Path(__file__), Path(__file__).with_name('kgd_reference.py'),
             Path(__file__).with_name('FULL_KGD_SEQUENCE.md')]
    result = dict(scope=__doc__, passed=passed, checks=checks, gates=gates,
                  sampling_height_biases=biases, material='infinite-domain isotropic linear plane strain',
                  loading='uniform pressure on sharp crack faces; no matrix storage or hydraulic solve',
                  derivative_difference_step=step, physical_surface_identification_verified=False,
                  diffuse_fracture_or_KGD_propagation_verified=False,
                  bindings={str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})
    target.write_text(json.dumps(result, indent=2)+'\n')
    print(target, passed, checks, flush=True)
    assert passed, 'Preserve a failed reference check.'


if __name__ == '__main__':
    main()
