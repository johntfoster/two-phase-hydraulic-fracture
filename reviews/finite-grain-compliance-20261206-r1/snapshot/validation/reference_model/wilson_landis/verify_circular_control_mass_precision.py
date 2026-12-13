"""Check cancellation in the independent small-opening benchmark mass audit.

Retain the original mass-audit bytecode and all acceptance gates. Reconstruct
incompressible water volume from nodal displacement gradients in extended
precision, including the independently solved mineral root, and accumulate
mass matrices in that precision. Qualify this arithmetic against 70-digit
scalar roots. No application equation, field, time or solver tolerance changes.
"""
from pathlib import Path
import argparse
import hashlib
import json
import types

import mpmath as mp
import numpy as np

from audit_circular_native_control import ControlFields
import verify_circular_kgd_mass as original


def volume(H, damage, gradient, pressure, data, dtype=np.longdouble):
    H = np.asarray(H, dtype=dtype); d = np.asarray(damage, dtype=dtype)
    g = np.asarray(gradient, dtype=dtype); p = np.asarray(pressure, dtype=dtype)
    phi, K, Ks, Gc, ell = [dtype(float(getattr(data, key)[0]))
                          for key in ['phi0', 'K', 'Ks', 'Gc', 'ell']]
    dj = H[..., 0, 0]+H[..., 1, 1]+H[..., 0, 0]*H[..., 1, 1]-H[..., 0, 1]*H[..., 1, 0]
    J = 1+dj; assert np.all(J > 0)
    gx = ((1+H[..., 1, 1])*g[..., 0]-H[..., 1, 0]*g[..., 1])/J
    gy = (-H[..., 0, 1]*g[..., 0]+(1+H[..., 0, 0])*g[..., 1])/J
    h = Gc/2*(d*d/ell+ell*(gx*gx+gy*gy))
    chi = d*d*(3-2*d); C = (phi-K/Ks)/Ks*(1-chi); x = K/Ks*(1-chi)
    load = C*(p+h); target = x*np.log1p(dj)
    z = (target-load)/phi
    for _ in range(16):
        r = np.exp(z); derivative = phi+load*r; assert np.all(derivative > 0)
        z -= (phi*z+load*r-target)/derivative
    residual = phi*z+load*np.exp(z)-target
    assert np.all(np.isfinite(residual))
    return J-phi*np.exp(z), float(np.max(abs(residual)))


def qualify(data):
    assert np.finfo(np.longdouble).nmant >= 63
    mp.mp.dps = 70; random = np.random.default_rng(81213); rows = []
    phi, K, Ks, Gc, ell = [mp.mpf(float(getattr(data, key)[0]))
                          for key in ['phi0', 'K', 'Ks', 'Gc', 'ell']]
    for magnitude in [1e-10, 1e-7, 1e-3]:
        for damage in [0., .025, .5, .999, 1.]:
            H = random.normal(size=(2, 2))*magnitude
            g = random.normal(size=2)*.1; pressure = .01
            A = mp.eye(2)+mp.matrix([[mp.mpf(float(v)) for v in row] for row in H])
            J = mp.det(A); spatial = A.T**-1*mp.matrix([mp.mpf(float(v)) for v in g])
            d = mp.mpf(damage)
            h = Gc/2*(d*d/ell+ell*sum(v*v for v in spatial))
            chi = d*d*(3-2*d); C = (phi-K/Ks)/Ks*(1-chi); x = K/Ks*(1-chi)
            z = mp.findroot(lambda z: phi*z+C*(mp.mpf(pressure)+h)*mp.exp(z)-x*mp.log(J), 0)
            expected = J-phi*mp.exp(z)
            extended, residual = volume(H, damage, g, pressure, data)
            ordinary, _ = volume(H, damage, g, pressure, data, np.float64)
            ext_error = float(abs(mp.mpf(str(extended))-expected))
            double_error = float(abs(mp.mpf(float(ordinary))-expected))
            rows.append(dict(displacement_gradient_scale=magnitude, damage=damage,
                extended_absolute_error=ext_error, float64_absolute_error=double_error,
                extended_root_residual=residual))
    maximum = max(r['extended_absolute_error'] for r in rows)
    ordinary_maximum = max(r['float64_absolute_error'] for r in rows)
    passed = maximum < 5e-18 and ordinary_maximum > 5*maximum
    assert passed
    return dict(passed=passed, decimal_digits=70, longdouble_mantissa_bits=np.finfo(np.longdouble).nmant,
        absolute_root_volume_gate=5e-18, maximum_extended_error=maximum,
        maximum_float64_error=ordinary_maximum, records=rows)


class ExtendedFields(ControlFields):
    maximum_root_residual = 0.

    def state(self, k, elements, xi, eta, material=False, mobility=False, heating=False):
        s = super().state(k, elements, xi, eta, material, mobility, heating)
        if material or heating:
            e = np.atleast_1d(elements); ld = np.longdouble
            H = np.einsum('eni,enj->eij', self.u[k, e], s['G'], dtype=ld)
            d = np.einsum('en,en->e', s['P'], self.nodal['d'][k, self.conn[e, :4]], dtype=ld)
            grad = np.einsum('enj,en->ej', s['B'], self.nodal['d'][k, self.conn[e, :4]], dtype=ld)
            p = np.einsum('en,en->e', s['P'], self.nodal['pw'][k, self.conn[e, :4]], dtype=ld)
            p += np.asarray(self.cell['pressure_cell'][k, e], dtype=ld)
            s['water_volume'], residual = volume(H, d, grad, p, self.data)
            type(self).maximum_root_residual = max(type(self).maximum_root_residual, residual)
        return s


class PrecisionArrays:
    """Keep integrated mass and CG-row matrices in the declared precision."""
    def __getattr__(self, name):
        return getattr(np, name)

    def zeros(self, shape, *args, **kwargs):
        if isinstance(shape, tuple) and len(shape) == 2 and not args:
            kwargs.setdefault('dtype', np.longdouble)
        return np.zeros(shape, *args, **kwargs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case'); parser.add_argument('--damage-gate', required=True)
    parser.add_argument('--name', required=True); args = parser.parse_args()
    E = Path('validation/evidence/reference-model'); out = E/(args.name+'.json'); assert not out.exists()
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    damage = E/(args.damage_gate+'.json'); check = json.loads(damage.read_text())
    assert check['passed'] and check['case'] == args.case
    for p, h in check['bindings'].items():
        assert sha(p) == h, p
    control = ExtendedFields(args.case); qualification = qualify(control.data)
    print('70-digit qualification', qualification['maximum_extended_error'],
          qualification['maximum_float64_error'], flush=True)
    context = dict(original.audit.__globals__, Fields=ExtendedFields, np=PrecisionArrays())
    audit = types.FunctionType(original.audit.__code__, context)
    assert audit.__code__.co_code == original.audit.__code__.co_code
    result = audit(args.case)
    result.update(scope=__doc__, original_mass_audit_bytecode_unchanged=True,
        scalar_precision_qualification=qualification,
        maximum_extended_mineral_root_residual=ExtendedFields.maximum_root_residual,
        metadata_and_inherited_field_qualification=ControlFields.qualifications,
        independent_common_damage_gate=str(damage),
        original_failed_double_precision_audit_preserved=True,
        work_or_full_figure_agreement_established=False)
    paths = [Path(__file__), Path(original.__file__), damage, *ControlFields.dependencies]
    result['bindings'].update({str(p): sha(p) for p in paths})
    out.write_text(json.dumps(result, indent=2)+'\n')
    print(out, result['passed'], result['comparison_normalized_defects'], flush=True)
    assert result['passed'], 'Preserve failed mass evidence without relaxing gates.'


if __name__ == '__main__':
    main()
