"""Extract documented upper-side traces on a qualified graded circular core.

Figure7 plots surface uy, while Figure6 reports the full symmetric opening.
Fixed-reference-height traces below are observables, not identified physical
crack sides. Missing target lengths and incomplete x coverage remain explicit.
"""
from pathlib import Path
import argparse
import hashlib
import json

import numpy as np
from circular_kgd_fields import Fields
from rectangular_core_lookup import RectangularCore
from verify_kgd_bracket_prefix import checked as checked_record


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def tips(f, threshold):
    vertices = np.unique(f.conn[:, :4])
    ids = vertices[abs(f.points[vertices, 1]) < 1e-10]
    ids = ids[np.argsort(f.points[ids, 0])]; x = f.points[ids, 0]
    result = []
    for row in f.nodal['d']:
        d = row[ids]; assert d[0] >= threshold
        below = np.flatnonzero(d < threshold)
        if not len(below):
            result.append(None)
            continue
        j = int(below[0]); assert j > 0 and x[j] > x[j-1]
        result.append(float(x[j-1]+(x[j]-x[j-1])*(d[j-1]-threshold)/(d[j-1]-d[j])))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case'); parser.add_argument('--name', required=True)
    parser.add_argument('--mass', required=True); parser.add_argument('--work', required=True)
    parser.add_argument('--admissibility', required=True)
    parser.add_argument('--targets', nargs='+', type=float, default=[25.,50.,75.])
    parser.add_argument('--reference-case')
    parser.add_argument('--reference-state',type=int,default=0)
    a = parser.parse_args(); E = Path('validation/evidence/reference-model')
    output = E/(a.name+'.json'); assert not output.exists()
    f = Fields(a.case); paths = [Path(__file__), f.receipt_path, f.exodus,
                               Path(__file__).with_name('circular_kgd_fields.py')]
    for name in [a.mass,a.work,a.admissibility]:
        p = E/(name+'.json'); audit = json.loads(p.read_text())
        assert audit['passed'] and audit['case'] == a.case
        assert audit['bindings'][str(f.exodus)] == sha(f.exodus)
        assert all(sha(k) == h for k,h in audit['bindings'].items())
        paths.append(p)
    control = E/'graded-core-trace-lookup-controls-r2.json'
    checked = json.loads(control.read_text()); assert checked['passed']
    for path, digest in checked['bindings'].items(): assert sha(path)==digest, path
    paths += [control, Path(__file__).with_name('rectangular_core_lookup.py'),
              Path(__file__).resolve().parents[1]/'transverse_mesh.py']
    if 'beta_s' in f.p:
        assert f.p['beta_s']==0., 'This matched-law field reader requires explicit beta_s=0.'
    reference_case = a.reference_case or a.case
    reference = f if reference_case == a.case else Fields(reference_case)
    reference_index = a.reference_state
    assert reference_index == 0 and reference.times[reference_index] == 0, 'Use the unloaded original displacement reference.'
    np.testing.assert_array_equal(f.points,reference.points)
    np.testing.assert_array_equal(f.conn,reference.conn)
    if a.reference_case:
        reference_suite = E/(reference_case+'-constraint-audits-r3-execution.json')
        suite = checked_record(reference_suite)
        assert suite['passed'] and suite['physical_tolerances_unchanged'] and len(suite['stages']) == 6
        for row in suite['stages']:
            assert row['exit_code'] == 0 and checked_record(row['receipt'])['passed']
        assert sha(reference.exodus) == reference.receipt['bindings'][str(reference.exodus)]
        paths += [reference.receipt_path,reference.exodus,reference_suite]
    h = f.p['spacing']; width = f.p['core_half_width']; height = f.p['core_height']
    core = RectangularCore(f.X, width, height)
    eta = f.p.get('opening_scale',1.); x = np.linspace(0,min(100.,width),801)
    ys = sorted(set([min(h,height),min(2*h,height),min(1.,height),min(2.,height),height]))
    def sample(k,y,xx=x):
        elements,xi,zeta = core.locate(xx,y)
        s = f.state(k,elements,xi,zeta); N = s['N']
        u = np.einsum('en,eni->ei',N,f.u[k,elements])
        initial = np.einsum('en,eni->ei',N,reference.u[reference_index,elements])
        return dict(reference_y=y,reference_x=xx.tolist(),current_x=(xx+u[:,0]).tolist(),
            comparison_uy=(u[:,1]/eta).tolist(),
            comparison_uy_increment=((u[:,1]-initial[:,1])/eta).tolist(),
            twice_uy_is_not_an_independent_physical_aperture=True,
            comparison_pressure=(s['pressure']/eta).tolist(),damage=s['d'].tolist())
    # Check lookup/interpolation against actual Q2 node values, including midsides.
    nodal_error = 0.; nodal_checks = []
    for y in ys:
        ids = np.flatnonzero((abs(f.points[:,1]-y)<1e-10)&(f.points[:,0]<=width+1e-10))
        nodal_checks.append(dict(reference_y=y,coincident_nodes=len(ids)))
        if not len(ids):
            continue
        direct = f.nodal['uy'][-1,ids]/eta
        read = np.array(sample(len(f.times)-1,y,f.points[ids,0])['comparison_uy'])
        nodal_error = max(nodal_error,float(np.max(abs(direct-read))))
    assert any(r['coincident_nodes'] for r in nodal_checks) and nodal_error < 1e-12
    tip_history = {str(t):tips(f,t) for t in [.25,.5,.75]}
    primary = tip_history['0.5']; targets = []
    available = [(k,t) for k,t in enumerate(primary) if t is not None]
    for target in a.targets:
        row = dict(target_half_length=target,available=False)
        if available and min(t for _,t in available) <= target <= max(t for _,t in available):
            upper = next(k for k,t in available if t>=target)
            bracket = [max(upper-1,0),upper]
            k = min(bracket,key=lambda i:abs(primary[i]-target))
            row.update(available=True,selected_accepted_state=k,bracketing_states=bracket,
                actual_half_length=primary[k],length_mismatch=primary[k]-target,
                comparison_time=float(f.times[k])/f.p.get('time_scale',1.),
                comparison_injected_volume=float(f.times[k])*f.p['Q_full_per_unit_height']/eta,
                traces=[sample(k,y) for y in ys],states_interpolated=False)
        targets.append(row)
    final = len(f.times)-1
    result = dict(scope=__doc__,case=a.case,
        unloaded_displacement_reference=dict(case=reference_case,state=reference_index,time=float(reference.times[reference_index]),geometry_exact=True),qualified_by=[a.mass,a.work,a.admissibility],
        reference_coordinate_tip_threshold_histories=tip_history,
        actual_core_x_edges=core.x.tolist(),actual_core_y_edges=core.y.tolist(),
        interior_trace_convention='right and above; final core boundary uses the last core cell',
        tip_convention='first crossing on the seed-connected reference symmetry line; Q1 corner DOFs',
        target_profiles=targets,all_target_lengths_available=all(r['available'] for r in targets),
        full_source_x_extent_covered=width>=100.,lookup_vs_Q2_node_maximum_error=nodal_error,lookup_Q2_node_checks=nodal_checks,
        endpoint_diagnostic=dict(state=final,comparison_time=float(f.times[-1])/f.p.get('time_scale',1.),
            traces=[sample(final,y) for y in ys]),
        physical_surface_traces_identified=False,source_profile_agreement_verified=False,
        physical_viscosity_opening_resolution_verified=False,
        bindings={str(p):sha(p) for p in paths})
    output.write_text(json.dumps(result,indent=2)+'\n')
    print(output,'target availability',[r['available'] for r in targets],flush=True)


if __name__ == '__main__':
    main()
