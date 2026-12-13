"""Compare a matched KGD interval through the first upper damage-bound event.

Require fully audited endpoints, exact inherited fields, the same native
source and identical input apart from the time-stepper block. Verify any
zero-advance closure against every saved source variable. Use the original
0.5 percent field/scalar and 0.001 absolute damage targets. Report discrete
constraint work separately. No saved field is interpolated.
"""
from pathlib import Path
import argparse
import json
import re
import numpy as np
from netCDF4 import Dataset
from circular_kgd_fields import Fields
from compare_joint_startup_scales import checked, sha
from extract_graded_circular_kgd_profiles import tips


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--coarse-summary', required=True)
    parser.add_argument('--fine-summary', required=True)
    parser.add_argument('--name', required=True)
    a = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    out = E/(a.name+'.json')
    assert not out.exists()
    fields, params, decks, work = [], [], [], []
    paths = [Path(__file__), Path(__file__).with_name('circular_kgd_fields.py'),
        Path(__file__).with_name('compare_joint_startup_scales.py'),
        Path(__file__).with_name('extract_graded_circular_kgd_profiles.py')]
    for name in [a.coarse_summary, a.fine_summary]:
        path = E/(name+'.json')
        s = checked(path)
        assert s['passed'] and s['damage_constraint_work_accounted']
        assert s['physical_tolerances_unchanged']
        rows = {r['label']:r for r in s['stages']}
        assert set(rows) == {'common-damage','damage-history','mass','admissibility','work','matrix-storage'}
        for key, row in rows.items():
            g = checked(row['receipt'])
            assert row['exit_code'] == 0 and g['passed'] and g['case'] == s['case']
            if key == 'common-damage':
                assert g['gates']['common_scaled_inactive_damage_l2'] == 1e-12
            if key == 'damage-history':
                assert g['all_noninitial_saved_states_selected'] and g['all_requested_states_audited']
            if key == 'mass':
                assert g['scalar_precision_qualification']['passed'] and g['original_mass_audit_bytecode_unchanged']
            if key == 'admissibility':
                assert g['raw_fields_used_without_clipping']
            if key == 'work':
                assert g['relative_work_gate'] == 2e-6 and g['all_noninitial_saved_states_audited']
                work.append(g)
            paths.append(Path(row['receipt']))
        f = Fields(s['case'])
        r = checked(f.receipt_path)
        assert r['exit_code'] == 0 and r['all_ranks_library_verified']
        p = dict(f.p)
        if p.get('endpoint_closure_only'):
            assert r['zero_new_advances_and_all_saved_variables_identical']
            source = Path(r['original_trajectory_receipt'])
            old = checked(source)
            assert old['exit_code'] == r['original_execution_exit_code'] != 0
            original_field = Path('build/reference-model/wilson-landis')/(source.stem+'.e')
            with Dataset(original_field) as left, Dataset(f.exodus) as right:
                assert set(left.variables) == set(right.variables)
                for key in left.variables:
                    np.testing.assert_array_equal(left[key][:], right[key][:], err_msg=key)
            p = r['closed_trajectory_parameters']
            for key in old['parameters']:
                if key not in ['end','comparison_end','expected_new_advances']:
                    assert p[key] == old['parameters'][key], key
            assert p['end'] == float(f.times[-1])
            paths += [source, original_field]
        assert p['nl_abs_tol'] == 1e-12 and p['beta_s'] == 0
        if p['expected_new_advances'] is None:
            assert p['adaptive_profile_exploration']
            assert p['time_stepper'] == 'IterationAdaptiveDT'
        else:
            assert len(f.times) == p['native_recovery_inherited_frames']+p['expected_new_advances']
        deck = Path(r['command'][r['command'].index('-i')+1])
        assert sha(deck) == r['input_sha256']
        decks.append(deck.read_text())
        fields.append(f)
        params.append(p)
        paths += [path, f.receipt_path, f.exodus, deck]
    c, f = fields
    p, q = params
    assert p['native_recovery_from'] == q['native_recovery_from']
    assert p['native_recovery_inherited_frames'] == q['native_recovery_inherited_frames']
    assert p['opening_scale'] == q['opening_scale']
    assert c.receipt['library_sha256'] == f.receipt['library_sha256']
    np.testing.assert_array_equal(c.points, f.points)
    np.testing.assert_array_equal(c.conn, f.conn)
    n = p['native_recovery_inherited_frames']
    np.testing.assert_array_equal(c.times[:n], f.times[:n])
    assert c.times[-1] == f.times[-1]
    for key in c.nodal:
        np.testing.assert_array_equal(c.nodal[key][:n], f.nodal[key][:n])
    for key in c.cell:
        np.testing.assert_array_equal(c.cell[key][:n], f.cell[key][:n])
    for key in c.global_values:
        np.testing.assert_array_equal(c.global_values[key][:n], f.global_values[key][:n])
    pattern = r'^  \[TimeStepper\]\n.*?^  \[\]\n'
    normalized = [re.sub(pattern, '  [TimeStepper]\n    CONTROL\n  []\n', s, flags=re.M|re.S) for s in decks]
    assert all(len(re.findall(pattern, s, re.M|re.S)) == 1 for s in decks)
    assert normalized[0] == normalized[1], 'Only the timestep controller may differ.'
    steps = [np.diff(g.times[n-1:]) for g in fields]
    assert len(steps[0]) == 1 and len(steps[1]) == 4
    np.testing.assert_allclose(steps[1], steps[0][0]/4, rtol=1e-12, atol=1e-10)
    elements = np.arange(len(c.conn))
    nodes, weights = np.polynomial.legendre.leggauss(3)
    sums = {}
    for xi, wx in zip(nodes, weights):
        for eta, wy in zip(nodes, weights):
            vals = []
            for g in fields:
                s = g.state(len(g.times)-1, elements, xi, eta)
                vals.append(dict(pressure=s['pressure'], damage=s['d'],
                    displacement_increment=np.einsum('en,eni->ei', s['N'], g.u[-1]-g.u[0]),
                    relative_volume_flux=s['q']))
            dv = wx*wy*s['reference_det']
            for key in vals[0]:
                left, right = [v[key] for v in vals]
                square = lambda v: np.sum(v*v, axis=-1) if v.ndim == 2 else v*v
                row = sums.setdefault(key, dict(error=0., fine=0., maximum_absolute_difference=0.))
                row['error'] += float(dv@square(left-right))
                row['fine'] += float(dv@square(right))
                row['maximum_absolute_difference'] = max(row['maximum_absolute_difference'], float(np.max(abs(left-right))))
    metrics = {key:dict(absolute_reference_volume_L2_difference=float(np.sqrt(v['error'])),
        fine_reference_volume_L2_norm=float(np.sqrt(v['fine'])),
        relative_L2_difference=None if v['fine'] == 0 else float(np.sqrt(v['error']/v['fine'])),
        maximum_absolute_difference=v['maximum_absolute_difference']) for key, v in sums.items()}
    checks = {k:metrics[k]['relative_L2_difference'] is not None and metrics[k]['relative_L2_difference'] < .005
              for k in ['pressure','displacement_increment','relative_volume_flux']}
    checks['maximum_absolute_damage_difference'] = metrics['damage']['maximum_absolute_difference'] < .001
    scalars = {}
    for key in ['inlet_pressure','upper_offset_displacement_increment']:
        values = []
        for g in fields:
            v = (g.global_values['pressure_continuous'][-1]+g.global_values['pressure_enrichment'][-1]
                 if key == 'inlet_pressure' else g.global_values['upper_displacement_probe'][-1]-g.global_values['upper_displacement_probe'][0])
            values.append(float(v))
        relative = None if values[1] == 0 else abs(values[0]-values[1])/abs(values[1])
        scalars[key] = dict(coarse=values[0], fine=values[1], relative_difference=relative)
        checks[key] = relative is not None and relative < .005
    accumulated = []
    for g, w in zip(fields, work):
        rows = w['records'][n-1:]
        dt = np.diff(g.times[n-1:])
        assert len(rows) == len(dt)
        accumulated.append(float(dt@np.asarray([r['discrete_constraint_work'] for r in rows])))
    result = dict(scope=__doc__, comparison_completed=True, passed=bool(all(checks.values())),
        coarse_case=c.receipt_path.stem, fine_case=f.receipt_path.stem,
        comparison_interval=[float(c.times[n-1]/p['time_scale']), float(c.times[-1]/p['time_scale'])],
        comparison_steps=[float(v[0]/p['time_scale']) for v in steps],
        native_inherited_fields_identical=True, only_input_difference='TimeStepper block',
        metrics=metrics, scalars=scalars, working_target_checks={k:bool(v) for k,v in checks.items()},
        primary_relative_target=.005, damage_absolute_target=.001,
        accumulated_discrete_constraint_work=accumulated,
        own_tip_threshold_0p5=[float(tips(g,.5)[-1]) for g in fields],
        temporal_rate_established=False, full_KGD_agreement_verified=False,
        bindings={str(p):sha(p) for p in paths})
    out.write_text(json.dumps(result, indent=2)+'\n')
    print(out, result['passed'], flush=True)


if __name__ == '__main__':
    main()
