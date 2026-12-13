"""Measure the damage-constraint work omitted by the short-run KGD auditor.

Equation trace: ct-irreversibility and the pressure-potential damage
derivative. At a backward-Euler endpoint the upper constraint can do
nonzero discrete work when a node first reaches one. Reconstruct its
unscaled nodal derivative independently; never infer it from the work
defect. This diagnostic does not replace any failed original audit.
"""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
from circular_kgd_fields import Fields
from pressure_potential_direction import directional


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case')
    parser.add_argument('--work', required=True)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    evidence = Path('validation/evidence/reference-model')
    work_path = evidence/(args.work+'.json')
    work = json.loads(work_path.read_text())
    assert work['case'] == args.case
    for p, digest in work['bindings'].items():
        assert sha(p) == digest, p
    f = Fields(args.case)
    assert f.p['beta_s'] == 0 and f.p.get('quadrature_order', 'FIFTH') == 'FIFTH'
    deck = Path(f.receipt['command'][f.receipt['command'].index('-i')+1])
    assert 'order = FIFTH' in deck.read_text()
    k = len(f.times)-1
    dt = f.times[k]-f.times[k-1]
    assert dt > 0
    elements = np.arange(len(f.conn))
    residual = np.zeros(len(f.points))
    vertices = np.unique(f.conn[:, :4])
    increment = f.nodal['d'][k]-f.nodal['d'][k-1]
    direct_damage_power = 0.
    q, w = np.polynomial.legendre.leggauss(3)
    for xi, wx in zip(q, w):
        for eta, wy in zip(q, w):
            s = f.state(k, elements, xi, eta)
            dv = wx*wy*s['reference_det']
            zF = np.zeros_like(s['F'])
            zg = np.zeros_like(s['grad_d'])
            for node in range(4):
                direction = zg.copy()
                direction[:, :2] = s['B'][:, node]
                slope = directional(s['F'], s['d'], s['grad_d'], s['pressure'],
                    f.data, zF, s['P'][:, node], direction)
                np.add.at(residual, f.conn[:, node], dv*slope)
            delta = increment[f.conn[:, :4]]
            dd = np.einsum('en,en->e', s['P'], delta)
            dg = zg.copy()
            dg[:, :2] = np.einsum('enj,en->ej', s['B'], delta)
            direct_damage_power += float(dv@directional(s['F'], s['d'],
                s['grad_d'], s['pressure'], f.data, zF, dd, dg))/dt
    d = f.nodal['d'][k, vertices]
    lower = f.nodal['d'][k-1, vertices]
    r = residual[vertices]
    velocity = increment[vertices]/dt
    fixed = ((abs(f.points[vertices, 1]) < 1e-10) &
             (f.points[vertices, 0] <= f.p['initial_half_length']+1e-10))
    upper = (d >= 1-1e-8) & (r < 0) & ~fixed
    lower_active = (d <= lower+1e-8) & (r > 0) & ~fixed
    inactive = ~(upper | lower_active | fixed)
    upper_power = float(r[upper]@velocity[upper])
    lower_power = float(r[lower_active]@velocity[lower_active])
    nodal_power = float(r@velocity)
    np.testing.assert_allclose(nodal_power, direct_damage_power, rtol=1e-10, atol=1e-28)
    record = work['records'][-1]
    assert abs(record['time']-f.times[-1]) < 1e-10
    raw = record['absolute_weak_work_defect']
    scale = abs(raw)/record['relative_weak_work_defect']
    corrected = raw+upper_power+lower_power
    result = dict(scope=__doc__, case=args.case, diagnostic_completed=True,
        endpoint_time=float(f.times[-1]), upper_active_vertices=int(upper.sum()),
        newly_upper_vertices=record['new_upper_bound_damage_vertices'],
        original_work_audit_passed=work['passed'], original_audit_unchanged=True,
        original_relative_weak_work_defect=record['relative_weak_work_defect'],
        upper_constraint_damage_test_power=upper_power,
        lower_constraint_damage_test_power=lower_power,
        nonnegative_upper_constraint_discrete_dissipation=-upper_power,
        inactive_damage_test_power=float(r[inactive]@velocity[inactive]),
        nodal_damage_test_power=nodal_power, direct_damage_test_power=direct_damage_power,
        constraint_accounted_absolute_work_defect=corrected,
        constraint_accounted_relative_work_defect=abs(corrected)/scale,
        original_relative_work_gate=work['relative_work_gate'],
        endpoint_constraint_accounted_gate_passed=bool(abs(corrected)/scale < work['relative_work_gate']),
        complete_history_or_propagation_accepted=False,
        bindings={str(p):sha(p) for p in [Path(__file__), work_path, f.receipt_path,
            f.exodus, Path(__file__).with_name('pressure_potential_direction.py'),
            Path(__file__).with_name('circular_kgd_fields.py'),
            Path(__file__).with_name('batched_pressure_potential.py')]})
    out = evidence/(args.name+'.json')
    assert not out.exists()
    out.write_text(json.dumps(result, indent=2)+'\n')
    print(out, result['constraint_accounted_relative_work_defect'], flush=True)


if __name__ == '__main__':
    main()
