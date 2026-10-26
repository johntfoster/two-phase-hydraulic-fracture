#!/usr/bin/env python3
"""Local symbolic and finite-deformation checks, not coupled PDE verification.

Run from any directory with Python, NumPy and SymPy. JSON goes to stdout;
redirect it to a new evidence file to preserve an earlier result.
"""

import hashlib
import json
import platform
from pathlib import Path

import numpy as np
import sympy as s


ROOT = Path(__file__).resolve().parents[1]
checks = []


def zero(name, expression):
    result = s.simplify(expression)
    if result != 0:
        raise AssertionError(f"{name}: {result}")
    checks.append({"name": name, "category": "symbolic_identity", "residual": "0"})


a, b, ca, cb, dilation = s.symbols("rho_A rho_B source_A source_B dilation")
c = b / (a + b)
zero("composition_A_partial", s.diff(c, a) + c / (a + b))
zero("composition_B_partial", s.diff(c, b) - (1 - c) / (a + b))
zero("composition_source_rate", s.diff(c, a) * (ca - a * dilation)
     + s.diff(c, b) * (cb - b * dilation) - ((1 - c) * cb - c * ca) / (a + b))
psi = s.Function("Psi")
storage = (a + b) * psi(c)
zero("mass_weighted_Euler_homogeneity", a * s.diff(storage, a)
     + b * s.diff(storage, b) - storage)
r, toughness_density = s.symbols("intrinsic_density toughness_density", positive=True)
specific = toughness_density / r
zero("phase_volume_fracture_pressure", r**2 * s.diff(specific, r) + toughness_density)
zero("phase_volume_fracture_mass_potential", specific + r * s.diff(specific, r))

# A polynomial surrogate tests cross-phase differentiation and mass weights.
# It is deliberately not claimed to satisfy the elastic/distension restrictions.
pa, pb, ra, rb, damage, zsq = s.symbols("phi_A phi_B r_A r_B damage zsq", positive=True)
zeta = pb * rb / (pa * ra + pb * rb)
length = 1 + zeta / 5
degradation = (1 - damage)**2 * (1 + zeta)
fracture = (2 + zeta**2) * (damage**2 / (2 * length) + length * zsq / 2)
energies = [degradation * (ra**2 + 2) + fracture / ra,
            degradation * (2 * rb**2 + 3) + fracture / rb]
phis, rs = [pa, pb], [ra, rb]
weights = [pa * ra, pb * rb]
total = sum(w * e for w, e in zip(weights, energies))
for i in range(2):
    h_r = sum(w * s.diff(e, rs[i]) for w, e in zip(weights, energies))
    h_p = sum(w * s.diff(e, phis[i]) for w, e in zip(weights, energies))
    pi = rs[i] * h_r
    mu = s.diff(total, rs[i]) / phis[i]
    zero(f"phase_{i}_transported_weight_density", h_r - s.diff(total, rs[i])
         + phis[i] * energies[i])
    zero(f"phase_{i}_extended_Euler_identity", mu - energies[i] - pi / weights[i])
    factor = 1 if i == 0 else 2
    zero(f"phase_{i}_fraction_cross_term_cancellation",
         h_p - pi / phis[i] + degradation * 2 * factor * rs[i]**3 - fracture)

# Integration by parts with variable gradient coefficient and nonzero boundary work.
x = s.symbols("X")
k = 1 + x**2
dfield, test = x**2 + x, x**3 - 2 * x + 1
microstress = k * s.diff(dfield, x)
weak = s.integrate(microstress * s.diff(test, x), (x, 0, 1))
bulk = s.integrate(-s.diff(microstress, x) * test, (x, 0, 1))
boundary = (microstress * test).subs(x, 1) - (microstress * test).subs(x, 0)
zero("variable_microstress_boundary_identity", weak - bulk - boundary)


def local_energy(densities, z, d):
    """Dimensionless nonhomogeneous density/gradient surrogate."""
    rho_a, rho_b = densities
    rho_s = rho_a + rho_b
    fraction = rho_b / rho_s
    value = (1 + 0.2 * fraction) * d*d + (0.7 + 0.3 * fraction**2) * (z @ z) / 2
    return rho_s * value + 0.07 * rho_a**2


def derivatives(densities, z, d):
    rho_a, rho_b = densities
    rho_s = rho_a + rho_b
    fraction = rho_b / rho_s
    value = (1 + 0.2 * fraction) * d*d + (0.7 + 0.3 * fraction**2) * (z @ z) / 2
    value_c = 0.2 * d*d + 0.3 * fraction * (z @ z)
    f_rho = np.array([value - fraction * value_c + 0.14 * rho_a,
                      value + (1 - fraction) * value_c])
    f_z = rho_s * (0.7 + 0.3 * fraction**2) * z
    f_d = 2 * rho_s * (1 + 0.2 * fraction) * d
    return f_rho, f_z, f_d


def ref_energy(F, masses, q, d):
    jacobian = np.linalg.det(F)
    return jacobian * local_energy(masses / jacobian, np.linalg.solve(F.T, q), d)


def central(function, array, h=1e-6):
    out = np.empty_like(array, dtype=float)
    for index in np.ndindex(array.shape):
        left, right = array.copy(), array.copy()
        left[index] -= h
        right[index] += h
        out[index] = (function(right) - function(left)) / (2 * h)
    return out


states = [
    np.array([[1.3, 0.2, -0.1], [0.1, 0.85, 0.15], [0.0, -0.08, 1.1]]),
    np.array([[0.75, -0.15, 0.12], [0.1, 1.15, 0.02], [-0.03, 0.11, 0.92]]),
]
masses, q, d = np.array([1.7, 0.8]), np.array([0.31, -0.43, 0.22]), 0.37
for number, F in enumerate(states):
    J = np.linalg.det(F)
    rho = masses / J
    z = np.linalg.solve(F.T, q)
    f = local_energy(rho, z, d)
    f_rho, f_z, f_d = derivatives(rho, z, d)
    exact_F = J * ((f - rho @ f_rho) * np.eye(3) - np.outer(z, f_z)) @ np.linalg.inv(F).T
    exact_q = J * np.linalg.solve(F, f_z)
    computed = {
        "F": (central(lambda arg: ref_energy(arg, masses, q, d), F), exact_F),
        "q": (central(lambda arg: ref_energy(F, masses, arg, d), q), exact_q),
        "masses": (central(lambda arg: ref_energy(F, arg, q, d), masses), f_rho),
        "damage": (central(lambda arg: ref_energy(F, masses, q, arg[0]), np.array([d])),
                   np.array([J * f_d])),
    }
    for variable, (observed, expected) in computed.items():
        error = float(np.max(np.abs(observed - expected)))
        tolerance = 2e-8
        if error >= tolerance:
            raise AssertionError((number, variable, error))
        checks.append({"name": f"finite_deformation_{number}_{variable}",
                       "category": "finite_difference_derivative", "J": float(J),
                       "max_absolute_error": error, "tolerance": tolerance,
                       "perturbation": 1e-6})


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


manifest = json.loads((ROOT / "provenance/parent-theory.json").read_text())
matched = 0
for entry in manifest["files"]:
    path = ROOT / "references/parent-theory" / entry["path"]
    if digest(path) != entry["sha256"]:
        raise AssertionError(f"Parent source mismatch: {entry['path']}")
    matched += 1

print(json.dumps({
    "scope": "Local identities and dimensionless derivative surrogates only",
    "command": "python3 validation/check_fracture_contract.py",
    "python": platform.python_version(), "numpy": np.__version__, "sympy": s.__version__,
    "source_hashes": {str(path.relative_to(ROOT)): digest(path) for path in [
        Path(__file__).resolve(), ROOT / "references/notes/source-specialization-contract.md",
        ROOT / "provenance/parent-theory.json"]},
    "parent_revision": manifest["revision"], "parent_files_matched": matched,
    "passed": len(checks), "checks": checks,
    "not_performed": ["full constitutive compatibility", "capillary force/power clearance",
                      "coupled PDE solve", "convergence", "physical validation",
                      "candidate fidelity audit", "scientific acceptance"],
}, indent=2))
