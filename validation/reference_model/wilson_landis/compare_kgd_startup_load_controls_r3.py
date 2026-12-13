"""Compare one larger first increment with the audited KGD startup path.

Keep the same mesh, independently verified prepared fields, physical input
and nonlinear tolerances. Record fresh/native interpolation roundoff under
the existing prepared-state transfer gate.
Allow only the time-stepper, time cap and observational variable norms to
differ. Match geometry exactly across MPI numbering. This endpoint check
does not establish a temporal convergence rate or propagation accuracy.
"""
from pathlib import Path
import argparse
import json
import re
import numpy as np
from circular_kgd_fields import Fields
from verify_unused_gradient_coupled_parity import read
from compare_joint_startup_scales import checked, sha


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reference-summary', required=True)
    parser.add_argument('--candidate-summary', required=True)
    parser.add_argument('--same-history-control', action='store_true')
    parser.add_argument('--reference-initial-transfer')
    parser.add_argument('--candidate-initial-transfer')
    parser.add_argument('--name', required=True)
    a = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    out = E/(a.name+'.json')
    assert not out.exists()
    paths = [Path(__file__), Path(__file__).with_name('circular_kgd_fields.py'),
        Path(__file__).with_name('verify_unused_gradient_coupled_parity.py'),
        Path(__file__).with_name('compare_joint_startup_scales.py')]
    fields, raw, inputs = [], [], []
    for name in [a.reference_summary,a.candidate_summary]:
        path = E/(name+'.json')
        summary = checked(path)
        assert summary['passed'] and (summary.get('original_physical_gates_unchanged') or
            summary.get('damage_constraint_work_accounted'))
        rows = {r['label']:r for r in summary['stages']}
        assert set(rows) == {'common-damage','damage-history','mass','admissibility','work','matrix-storage'}
        for label, row in rows.items():
            gate = checked(Path(row['receipt']))
            assert gate['passed'] and gate['case'] == summary['case'] and row['exit_code'] == 0
            if label == 'common-damage':
                assert gate['gates']['common_scaled_inactive_damage_l2'] == 1e-12
            if label == 'damage-history':
                assert gate['all_noninitial_saved_states_selected'] and gate['all_requested_states_audited']
            if label == 'mass':
                assert gate['scalar_precision_qualification']['passed'] and gate['original_mass_audit_bytecode_unchanged']
            if label == 'work':
                assert gate['relative_work_gate'] == 2e-6
            if label == 'admissibility':
                assert gate['raw_fields_used_without_clipping']
            paths.append(Path(row['receipt']))
        f = Fields(summary['case'])
        run = checked(f.receipt_path)
        assert run['exit_code'] == 0 and run['all_ranks_library_verified']
        deck = Path(run['command'][run['command'].index('-i')+1])
        assert sha(deck) == run['input_sha256']
        fields.append(f)
        raw.append(read(summary['case'])[0])
        inputs.append(deck.read_text())
        paths += [path,f.receipt_path,f.exodus,deck]
    r, c = fields
    if a.same_history_control:
        assert r.receipt_path == c.receipt_path
    else:
        assert len(r.times) == 4 and len(c.times) == 2
    assert r.times[0] == c.times[0] == 0
    assert abs(r.times[-1]-c.times[-1]) < 1e-10
    assert r.p['prepared_case'] == c.p['prepared_case']
    assert r.receipt['library_sha256'] == c.receipt['library_sha256']
    assert r.p['beta_s'] == c.p['beta_s'] == 0
    assert r.p['nl_abs_tol'] == c.p['nl_abs_tol'] == 1e-12
    normalized = []
    for text in inputs:
        block = r'^  \[TimeStepper\]\n.*?^  \[\]\n'
        assert len(re.findall(block,text,re.M|re.S)) == 1
        debug = '[Debug]\n  show_var_residual_norms = true\n[]\n'
        assert text.count('[Debug]') == text.count(debug)
        text = text.replace(debug,'')
        tolerances = re.findall(r'^  timestep_tolerance = (.*)$',text,re.M)
        assert len(tolerances) <= 1 and all(float(v) == 1e-10 for v in tolerances)
        text = re.sub(block,'',text,flags=re.M|re.S)
        text = re.sub(r'^  (end_time|dtmax|timestep_tolerance) = .*\n','',text,flags=re.M)
        normalized.append(text)
    assert normalized[0] == normalized[1], 'Only the declared time controls and observational output may differ.'
    lookup = {tuple(point):i for i,point in enumerate(c.points)}
    assert len(lookup) == len(c.points) == len(r.points)
    nodes = np.array([lookup[tuple(point)] for point in r.points])
    np.testing.assert_array_equal(r.points,c.points[nodes])
    reverse = np.empty(len(nodes),dtype=int)
    reverse[nodes] = np.arange(len(nodes))
    mapped = reverse[c.conn]
    lookup = {tuple(sorted(row)):i for i,row in enumerate(mapped)}
    elements = np.array([lookup[tuple(sorted(row))] for row in r.conn])
    np.testing.assert_array_equal(r.conn,mapped[elements])
    if not a.same_history_control:
        assert a.reference_initial_transfer and a.candidate_initial_transfer
        for g, name in zip(fields,[a.reference_initial_transfer,a.candidate_initial_transfer]):
            path=E/(name+'.json');gate=checked(path)
            assert gate['passed'] and gate['case']==g.receipt_path.stem
            assert gate['prepared_case']==r.p['prepared_case'] and gate['own_prepared_state_used']
            paths.append(path)
    initial_differences={}
    for name in r.nodal:
        left,right=r.nodal[name][0],c.nodal[name][0,nodes]
        error=float(np.max(abs(left-right)));scale=float(np.max(abs(left)))
        # Use the existing SolutionIC/prepared-state gate. Independent fresh
        # interpolation is not a bitwise native-checkpoint copy.
        assert error<=1e-25+1e-8*scale,name
        if name in ['pw','qx','qy']:assert np.max(abs(left))==np.max(abs(right))==0
        initial_differences[name]=dict(maximum_absolute_difference=error,reference_maximum=scale)
    for name in r.cell:
        np.testing.assert_array_equal(r.cell[name][0],c.cell[name][0,elements],err_msg=name)
    for name in r.global_values:
        if name.startswith('modal_') or name.startswith('amplitudes_'):
            assert r.global_values[name][0] == c.global_values[name][0]
    # Match the initial masks and fields on every element block, including
    # the lower-dimensional normal-flux multiplier. Time grids may differ.
    all_elements = {}
    assert set(raw[0]['conn']) == set(raw[1]['conn'])
    for block, conn in raw[0]['conn'].items():
        mapped_block = reverse[raw[1]['conn'][block]-1]+1
        by_nodes = {tuple(sorted(v)):i for i,v in enumerate(mapped_block)}
        all_elements[block.removeprefix('connect')] = np.array([by_nodes[tuple(sorted(v))] for v in conn])
    np.testing.assert_array_equal(all_elements['1'],elements)
    assert set(raw[0]['masks']) == set(raw[1]['masks'])
    for name, mask in raw[0]['masks'].items():
        block = re.fullmatch(r'vals_elem_var\d+eb(\d+)',name)
        order = all_elements[block[1]] if block else nodes
        np.testing.assert_array_equal(mask[0],raw[1]['masks'][name][0,order])
    assert set(raw[0]['cell']) == set(raw[1]['cell'])
    for name, values in raw[0]['cell'].items():
        order = all_elements[name.rsplit('@eb',1)[1]]
        np.testing.assert_array_equal(values[0],raw[1]['cell'][name][0,order])
    sums = {}
    gauss, weights = np.polynomial.legendre.leggauss(3)
    for xi, wx in zip(gauss,weights):
        for eta, wy in zip(gauss,weights):
            values = []
            for g, ids in [(r,np.arange(len(r.conn))),(c,elements)]:
                s = g.state(len(g.times)-1,ids,xi,eta)
                du = np.einsum('en,eni->ei',s['N'],g.u[-1,ids]-g.u[0,ids])
                values.append(dict(pressure=s['pressure'],displacement_increment=du,
                    relative_volume_flux=s['q'],damage=s['d']))
            dv = wx*wy*s['reference_det']
            for key in values[0]:
                left, right = [v[key] for v in values]
                square = lambda v:np.sum(v*v,axis=-1) if v.ndim == 2 else v*v
                row = sums.setdefault(key,dict(error=0.,reference=0.,maximum_sampled_absolute_difference=0.))
                row['error'] += float(dv@square(right-left))
                row['reference'] += float(dv@square(left))
                row['maximum_sampled_absolute_difference'] = max(row['maximum_sampled_absolute_difference'],float(np.max(abs(right-left))))
    metrics = {key:dict(absolute_reference_volume_L2_difference=float(np.sqrt(v['error'])),
        reference_volume_L2_norm=float(np.sqrt(v['reference'])),
        relative_L2_difference=None if v['reference'] == 0 else float(np.sqrt(v['error']/v['reference'])),
        maximum_sampled_absolute_difference=v['maximum_sampled_absolute_difference']) for key,v in sums.items()}
    checks = {k:metrics[k]['relative_L2_difference'] is not None and metrics[k]['relative_L2_difference'] < .005
              for k in ['pressure','displacement_increment','relative_volume_flux']}
    checks['maximum_sampled_absolute_damage_difference'] = metrics['damage']['maximum_sampled_absolute_difference'] < .001
    if a.same_history_control:
        assert all(v['absolute_reference_volume_L2_difference'] == 0 for v in metrics.values())
    scalars = {}
    for key in ['inlet_pressure','upper_offset_displacement_increment']:
        values = []
        for g in fields:
            value = (g.global_values['pressure_continuous'][-1]+g.global_values['pressure_enrichment'][-1]
                     if key == 'inlet_pressure' else g.global_values['upper_displacement_probe'][-1]-g.global_values['upper_displacement_probe'][0])
            values.append(float(value))
        relative = None if values[0] == 0 else abs(values[1]-values[0])/abs(values[0])
        checks[key] = relative is not None and relative < .005
        scalars[key] = dict(reference=values[0],candidate=values[1],relative_difference=relative)
    result = dict(scope=__doc__,comparison_completed=True,passed=bool(all(checks.values())),
        same_history_control=a.same_history_control,reference_case=r.receipt_path.stem,candidate_case=c.receipt_path.stem,
        accepted_times=[r.times.tolist(),c.times.tolist()],
        matched_initial_fields_exact=all(v['maximum_absolute_difference']==0 for v in initial_differences.values()),
        initial_fields_within_existing_prepared_transfer_gate=True,
        prepared_transfer_gate=dict(absolute=1e-25,relative=1e-8),initial_field_differences=initial_differences,
        mesh_mapping_exact=True,only_input_differences='TimeStepper block, endpoint/cap and qualified stopping tolerance, built-in observational variable norms',
        metrics=metrics,scalars=scalars,all_initial_masks_and_element_blocks_matched=True,working_target_checks={k:bool(v) for k,v in checks.items()},
        primary_relative_target=.005,damage_absolute_target=.001,
        temporal_rate_established=False,full_KGD_agreement_verified=False,
        bindings={str(p):sha(p) for p in paths})
    out.write_text(json.dumps(result,indent=2)+'\n')
    print(out,result['passed'],flush=True)


if __name__ == '__main__':
    main()
