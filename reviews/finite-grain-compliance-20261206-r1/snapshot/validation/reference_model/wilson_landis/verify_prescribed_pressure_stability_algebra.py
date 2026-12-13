"""Check the prescribed exterior's pressure conjugate and fixed-pressure Hessian.

These exact finite-dimensional controls verify the stability protocol's algebra.
They do not test a fracture eigenmode or identify a propagation pressure.
"""
from pathlib import Path
import argparse
import hashlib
import json
import sympy as s


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    z = s.Matrix(s.symbols('z_1 z_2'))
    direction = s.Matrix(s.symbols('v_1 v_2'))
    p, t, dp = s.symbols('p t dp')
    L, D = s.diag(2, 3), s.diag(5, 7)
    M = s.Matrix([[1, 2], [-1, 3]])
    affine_moment = s.Matrix([2, -3])
    A = s.Matrix([[4, 1], [1, 6]])
    volume_gradient = s.Matrix([3, -2])
    storage = s.Rational(1, 7)
    c = L.inv()*(M*z-p*affine_moment)
    exterior = (c.T*L*D*c)[0]/2
    material = (z.T*A*z)[0]/2-p*(volume_gradient.T*z)[0]-storage*p*p/2
    potential = material+exterior
    water_volume = (volume_gradient.T*z)[0]+storage*p
    conjugate = water_volume+(c.T*D*affine_moment)[0]
    fixed_direction = c.subs(dict(zip(z, z+t*direction)), simultaneous=True).diff(t).subs(t, 0)
    moving_direction = c.subs(dict(zip(z, z+t*direction)) | {p: p+t*dp}, simultaneous=True).diff(t).subs(t, 0)
    checks = dict(
        pressure_conjugate=s.simplify(-s.diff(potential, p)-conjugate),
        fixed_pressure_modal_direction=list(s.simplify(fixed_direction-L.inv()*M*direction)),
        moving_background_correction=list(s.simplify(fixed_direction-moving_direction-L.inv()*affine_moment*dp)),
        exterior_displacement_hessian=list(s.simplify(s.hessian(exterior, z)-M.T*D*L.inv()*M)),
    )
    assert checks['pressure_conjugate'] == 0
    assert all(value == 0 for key in checks if key != 'pressure_conjugate' for value in checks[key])
    assert any(value != 0 for value in fixed_direction-moving_direction)

    # A stable quadratic example has a negative total load-conjugate slope.
    x, y = s.symbols('x y')
    example = (x*x+y*y)/2+((x-p)**2+y*y)/2
    equilibrium = {x: p/2, y: 0}
    hessian = s.hessian(example, (x, y))
    slope = s.diff((-s.diff(example, p)).subs(equilibrium), p)
    assert hessian == 2*s.eye(2) and slope == -s.Rational(1, 2)
    # One positive Rayleigh quotient cannot certify a Hessian.
    indefinite = s.diag(1, -1)
    assert (s.Matrix([1, 0]).T*indefinite*s.Matrix([1, 0]))[0] == 1
    assert (s.Matrix([0, 1]).T*indefinite*s.Matrix([0, 1]))[0] == -1
    paths = [Path(__file__), Path('references/notes/pressure-controlled-propagation-criterion.md'),
             Path('sections/reference_equations.tex')]
    out = Path('validation/evidence/reference-model')/(args.name+'.json')
    assert not out.exists()
    out.write_text(json.dumps(dict(scope=__doc__, passed=True,
        exact_checks={key: str(value) for key, value in checks.items()},
        stable_example=dict(hessian_eigenvalues=[2, 2], load_conjugate_slope=str(slope)),
        positive_single_direction_is_not_stability_certificate=True,
        propagation_threshold_established=False,
        authority=['eq:active-exterior-modal-norm', 'eq:active-exterior-energy',
                   'eq:active-exterior-particular-displacement'],
        bindings={str(path): hashlib.sha256(path.read_bytes()).hexdigest() for path in paths}), indent=2)+'\n')
    print(out, flush=True)


if __name__ == '__main__':
    main()
