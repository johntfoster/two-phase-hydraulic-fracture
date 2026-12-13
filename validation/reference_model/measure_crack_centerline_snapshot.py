"""Saved QUAD9/Q1 seed-connected tip and current-distance candidates.

Restricted to a declared horizontal reference centerline on the rectangular
single-mesh fixture. Adjacent-row damage checks test whether it is a normal
ridge. This is not a general curved-crack tracker or propagation acceptance.
"""
from pathlib import Path
import argparse,hashlib,json
import numpy as np
from netCDF4 import Dataset,chartostring
from transverse_mesh import rectangular_layout
from wilson_landis.circular_mesh import shape
from crack_centerline import connected_interval,arclength,behind_right_tip
from accepted_history_snapshot import require_closed_history_data


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('case');p.add_argument('--name',required=True)
    p.add_argument('--center-y',type=float,default=3.);p.add_argument('--seed-x',type=float,default=3.)
    p.add_argument('--thresholds',nargs='+',type=float,default=[.25,.5,.75]);a=p.parse_args()
    E=Path('validation/evidence/reference-model');out=E/(a.name+'.json');assert not out.exists()
    receipt=E/(a.case+'.json');run=json.loads(receipt.read_text());assert require_closed_history_data(run)
    parameters=run['parameters'];assert parameters['material_interface']=='one_solid_s_g_w'
    exodus=Path('build/reference-model')/(a.case+'.e')
    with Dataset(exodus) as f:
        conn=np.asarray(f['connect1'][:],int)-1;points=np.column_stack([f['coordx'][:],f['coordy'][:]])
        times=np.asarray(f['time_whole'][:]);names=list(chartostring(f['name_nod_var'][:]))
        nod={n:np.asarray(f[f'vals_nod_var{names.index(n)+1}'][:])[:,conn] for n in ['ux','uy','d']}
    X=points[conn];layout=rectangular_layout(X);edges=layout['x_edges'];y=layout['y_edges'];grid=layout['grid']
    j=int(np.searchsorted(y,a.center_y,side='right')-1)
    if j<=0 or j>=len(y)-1 or y[j]!=a.center_y:raise ValueError('Require a mesh row on the declared interior centerline.')
    rows=[];initial={}
    for k,time in enumerate(times):
        u=np.stack([nod['ux'][k],nod['uy'][k]],axis=-1)
        def field(x):
            i=min(int(np.searchsorted(edges,x,side='right')-1),len(edges)-2);e=grid[(i,j)]
            xi=2*(x-edges[i])/layout['widths'][e]-1;N,G=shape(xi,-1.)
            return np.array([x,a.center_y])+N@u[e],np.array([1.,0.])+u[e].T@G[:,0]*2/layout['widths'][e]
        def path_damage(row,upper=False):
            values=[nod['d'][k,grid[(i,row)],3 if upper else 0] for i in range(len(edges)-1)]
            values.append(nod['d'][k,grid[(len(edges)-2,row)],2 if upper else 1]);return np.array(values)
        damage=path_damage(j);lower=path_damage(j-1);upper=path_damage(j,True)
        ridge_excess=float(max(np.max(lower-damage),np.max(upper-damage)))
        row=dict(time=float(time),adjacent_row_damage_excess=ridge_excess,
                 sampled_normal_ridge_passed=ridge_excess<=1e-12,global_ridge_witness_reference_x=float(edges[np.argmax(np.maximum(lower,upper)-damage)]),thresholds=[])
        for threshold in a.thresholds:
            interval=connected_interval(edges,damage,a.seed_x,threshold);record=dict(interval)
            if interval['left'] is not None and interval['right'] is not None and not interval['threshold_topology_ambiguous']:
                left,right=interval['left'],interval['right'];tangent=lambda x:field(x)[1]
                probes=np.r_[left,edges[(edges>left)&(edges<right)],right]
                excess=np.maximum(np.interp(probes,edges,lower),np.interp(probes,edges,upper))-np.interp(probes,edges,damage)
                record['component_normal_ridge_maximum_excess']=float(np.max(excess))
                record['component_normal_ridge_passed']=bool(np.max(excess)<=1e-12)
                low=arclength(edges,tangent,left,right,8);high=arclength(edges,tangent,left,right,16)
                assert abs(low-high)<2e-10*max(1.,high),(low,high)
                initial.setdefault(threshold,right)
                i=min(int(np.searchsorted(edges,right,side='right')-1),len(edges)-2)
                record.update(left_current_position=field(left)[0].tolist(),right_current_position=field(right)[0].tolist(),
                    current_connected_arclength=high,quadrature_difference=abs(low-high),
                    right_reference_advance_from_initial=right-initial[threshold],
                    right_reference_advance_over_local_cell=(right-initial[threshold])/(edges[i+1]-edges[i]),
                    stations=[behind_right_tip(edges,tangent,left,right,m*parameters['material']['length']) for m in [.25,.5,1.,2.,5.]])
                for station in record['stations']:
                    if station['available']:station['current_position']=field(station['reference_x'])[0].tolist()
            row['thresholds'].append(record)
        rows.append(row)
    paths=[Path(__file__),Path(__file__).with_name('crack_centerline.py'),receipt,exodus,Path(__file__).with_name('transverse_mesh.py'),Path(__file__).parent/'wilson_landis/circular_mesh.py']
    out.write_text(json.dumps(dict(scope=__doc__,case=a.case,records=rows,seed_x=a.seed_x,reference_center_y=a.center_y,
        centerline_trace='upper row bottom edge; conforming C0 displacement/damage',
        physical_propagation_or_opening_accepted=False,item9='outstanding',
        bindings={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),indent=2)+'\n');print(out)


if __name__=='__main__':main()
