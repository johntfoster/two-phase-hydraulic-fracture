"""Audit discrete damage-constraint work in a completed KGD history.

Equation trace: ct-irreversibility. For unscaled damage derivative r_i,
r_i + lambda_i^+ - lambda_i^- = 0. The endpoint cone work in a finite
backward-Euler advance is D_c = -sum_active r_i (d_i-d_i_old)/dt.
It vanishes for continuous admissible evolution, but can be positive when
an endpoint first reaches the upper bound. Reconstruct it from the damage
derivative, independently of the measured aggregate work discrepancy.
Retain the original weak-work tolerance, all signed material BE remainders,
and every failed short-run work record.
"""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
from circular_kgd_fields import Fields
from pressure_potential_direction import directional
from kgd_seed_correction_work import seed_correction_power
from kgd_prescribed_seed_equivalence import canonical_bounds


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def checked(p):
    d = json.loads(Path(p).read_text())
    for source, digest in d['bindings'].items():
        assert sha(source) == digest, source
    return d


def constraint_power(f, k, bound_tolerance):
    dt = f.times[k]-f.times[k-1]
    assert dt > 0
    elements = np.arange(len(f.conn))
    residual = np.zeros(len(f.points))
    vertices = np.unique(f.conn[:, :4])
    increment = f.nodal['d'][k]-f.nodal['d'][k-1]
    direct = 0.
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
            direct += float(dv@directional(s['F'], s['d'], s['grad_d'],
                s['pressure'], f.data, zF, dd, dg))/dt
    d = f.nodal['d'][k, vertices]
    lower = f.nodal['d'][k-1, vertices]
    r = residual[vertices]
    velocity = increment[vertices]/dt
    fixed = ((abs(f.points[vertices, 1]) < 1e-10) &
             (f.points[vertices, 0] <= f.p['initial_half_length']+1e-10))
    explicit_seed = False
    if np.max(abs(increment[vertices[fixed]])) != 0:
        deck = Path(f.receipt['command'][f.receipt['command'].index('-i')+1])
        _, explicit_seed = canonical_bounds(deck.read_text())
        assert f.p.get('prescribed_seed_lower_bound_explicit') is True
    seed = seed_correction_power(d[fixed], lower[fixed], r[fixed], dt,
        first_step=(k == 1 and f.times[k-1] == 0),
        explicit_unit_seed_bound=explicit_seed, bound_tolerance=bound_tolerance)
    upper = (d >= 1-1e-8) & (r < 0) & ~fixed
    lower_active = (d <= lower+1e-8) & (r > 0) & ~fixed
    inactive = ~(upper | lower_active | fixed)
    nodal = float(r@velocity)
    np.testing.assert_allclose(nodal, direct, rtol=1e-9, atol=1e-28)
    return dict(**seed, upper_active_vertices=int(upper.sum()),
        upper_test_power=float(r[upper]@velocity[upper]),
        lower_test_power=float(r[lower_active]@velocity[lower_active]),
        inactive_test_power=float(r[inactive]@velocity[inactive]),
        nodal_test_power=nodal, direct_test_power=direct)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case')
    parser.add_argument('--work', required=True)
    parser.add_argument('--damage-history', required=True)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    work_path = E/(args.work+'.json')
    history_path = E/(args.damage_history+'.json')
    work, history = checked(work_path), checked(history_path)
    assert work['case'] == history['case'] == args.case
    assert history['passed'] and history['all_noninitial_saved_states_selected']
    assert history['all_requested_states_audited']
    assert work['relative_work_gate'] == 2e-6
    assert work['scalar_precision_qualification']['passed']
    assert work['audit_bytecode_unchanged']
    f = Fields(args.case)
    assert f.receipt['exit_code'] == 0 and f.receipt['all_ranks_library_verified']
    assert f.p['beta_s'] == 0 and f.p.get('quadrature_order', 'FIFTH') == 'FIFTH'
    deck = Path(f.receipt['command'][f.receipt['command'].index('-i')+1])
    assert 'order = FIFTH' in deck.read_text() and 'rate_coefficient' not in deck.read_text()
    assert len(work['records']) == len(f.times)-1
    rows = []
    for k, old in enumerate(work['records'], 1):
        assert abs(old['time']-f.times[k]) < 1e-10
        damage_record = history['records'][k-1]
        assert damage_record['passed'] and damage_record['state'] == k
        assert damage_record['fixed_seed_error'] == 0
        c = constraint_power(f, k, damage_record['gates']['maximum_bound_violation'])
        scale = max(abs(old['source_power']), abs(old['physical_heating']),
            abs(old['numerical_pressure_work']), abs(old['pressure_potential_direction_power']+
            old['endpoint_pressure_storage_work']), abs(old['exterior_traction_power']),
            work['opening_scale']**5*1e-20)
        cone_work = -c['upper_test_power']-c['lower_test_power']
        defect = old['absolute_weak_work_defect']-cone_work+c['fixed_seed_test_power']
        passed = abs(defect)/scale < 2e-6 and cone_work/scale >= -2e-6
        row = dict(time=float(f.times[k]), comparison_time=old['comparison_time'],
            original_short_run_gate_passed=old['passed'],
            original_relative_weak_work_defect=old['relative_weak_work_defect'],
            discrete_constraint_work=cone_work,
            constraint_accounted_absolute_work_defect=defect,
            constraint_accounted_relative_work_defect=abs(defect)/scale,
            wrong_constraint_sign_relative_defect=abs(old['absolute_weak_work_defect']+cone_work+c['fixed_seed_test_power'])/scale,
            omitted_seed_correction_relative_defect=abs(old['absolute_weak_work_defect']-cone_work)/scale,
            wrong_seed_correction_sign_relative_defect=abs(old['absolute_weak_work_defect']-cone_work-c['fixed_seed_test_power'])/scale,
            passed=bool(passed), **c)
        rows.append(row)
        print(k, row['passed'], row['constraint_accounted_relative_work_defect'], flush=True)
    boundary_passed = (work['comparison_normalized_modal_projection_defect'] < 2e-10 and
                      work['comparison_normalized_mean_normal_flux'] < 3e-8)
    paths = [Path(__file__), work_path, history_path, f.receipt_path, f.exodus, deck,
        Path(__file__).with_name('pressure_potential_direction.py'),
        Path(__file__).with_name('circular_kgd_fields.py'),
        Path(__file__).with_name('batched_pressure_potential.py'),
        Path(__file__).with_name('kgd_seed_correction_work.py'),
        Path(__file__).with_name('kgd_prescribed_seed_equivalence.py')]
    result = dict(scope=__doc__, case=args.case, passed=bool(boundary_passed and all(r['passed'] for r in rows)),
        relative_work_gate=2e-6, signed_initial_prescribed_seed_correction_accounted=True,
        physical_heat_unchanged=True, all_noninitial_saved_states_audited=True,
        original_short_run_work_gate_passed=work['passed'], original_records_unchanged=True,
        boundary_work_and_flux_gates_passed=boundary_passed, records=rows,
        total_rows=len(rows), full_KGD_agreement_verified=False,
        physical_opening_resolution_verified=False,
        bindings={str(p):sha(p) for p in paths})
    out = E/(args.name+'.json')
    assert not out.exists()
    out.write_text(json.dumps(result, indent=2)+'\n')
    print(out, result['passed'], flush=True)
    assert result['passed']


if __name__ == '__main__':
    main()
