"""Extract documented upper-side traces from an independently qualified case.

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
    h = f.p['spacing']; width = f.p['core_half_width']; height = f.p['core_height']
    nx,ny = round(width/h),round(height/h); grid = {}
    # Validate the actual reference cells before using Cartesian lookup.
    for e, xy in enumerate(f.X):
        lo = xy[0]; expected = lo+np.array([[0,0],[h,0],[h,h],[0,h]])
        if np.max(abs(xy[:4]-expected)) < 1e-10 and lo[0] < width-1e-10 and lo[1] < height-1e-10:
            key = (round(lo[0]/h),round(lo[1]/h)); assert key not in grid
            grid[key] = e
    assert len(grid) == nx*ny
    eta = f.p.get('opening_scale',1.); x = np.linspace(0,min(100.,width),801)
    ys = sorted(set([h,2*h,min(1.,height),min(2.,height),height]))
    def sample(k,y,xx=x):
        ix = np.minimum(np.floor(xx/h).astype(int),nx-1)
        iy = min(int(np.floor(y/h)),ny-1)
        elements = np.array([grid[(int(i),iy)] for i in ix])
        xi = 2*(xx-ix*h)/h-1; zeta = np.full(len(xx),2*(y-iy*h)/h-1)
        s = f.state(k,elements,xi,zeta); N = s['N']
        u = np.einsum('en,eni->ei',N,f.u[k,elements])
        initial = np.einsum('en,eni->ei',N,f.u[0,elements])
        return dict(reference_y=y,reference_x=xx.tolist(),current_x=(xx+u[:,0]).tolist(),
            comparison_uy=(u[:,1]/eta).tolist(),
            comparison_uy_increment=((u[:,1]-initial[:,1])/eta).tolist(),
            twice_uy_is_not_an_independent_physical_aperture=True,
            comparison_pressure=(s['pressure']/eta).tolist(),damage=s['d'].tolist())
    # Check lookup/interpolation against actual Q2 node values, including midsides.
    nodal_error = 0.
    for y in ys:
        ids = np.flatnonzero((abs(f.points[:,1]-y)<1e-10)&(f.points[:,0]<=width+1e-10))
        direct = f.nodal['uy'][-1,ids]/eta
        read = np.array(sample(len(f.times)-1,y,f.points[ids,0])['comparison_uy'])
        nodal_error = max(nodal_error,float(np.max(abs(direct-read))))
    assert nodal_error < 1e-12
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
    result = dict(scope=__doc__,case=a.case,qualified_by=[a.mass,a.work,a.admissibility],
        reference_coordinate_tip_threshold_histories=tip_history,
        tip_convention='first crossing on the seed-connected reference symmetry line; Q1 corner DOFs',
        target_profiles=targets,all_target_lengths_available=all(r['available'] for r in targets),
        full_source_x_extent_covered=width>=100.,lookup_vs_Q2_node_maximum_error=nodal_error,
        endpoint_diagnostic=dict(state=final,comparison_time=float(f.times[-1])/f.p.get('time_scale',1.),
            traces=[sample(final,y) for y in ys]),
        physical_surface_traces_identified=False,source_profile_agreement_verified=False,
        physical_viscosity_opening_resolution_verified=False,
        bindings={str(p):sha(p) for p in paths})
    output.write_text(json.dumps(result,indent=2)+'\n')
    print(output,'target availability',[r['available'] for r in targets],flush=True)


if __name__ == '__main__':
    main()
