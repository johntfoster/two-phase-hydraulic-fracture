"""Separate material damage-ridge growth from current tip advection in a straight crack."""
from pathlib import Path
import argparse,hashlib,json
import numpy as np
from netCDF4 import Dataset,chartostring
from straight_fracture_tips import connected_interval
from transverse_mesh import reference_shapes,rectangular_layout


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('case');p.add_argument('--name',required=True)
    p.add_argument('--straight-horizontal-symmetry',action='store_true',required=True);a=p.parse_args()
    E=Path('validation/evidence/reference-model');out=E/(a.name+'.json');assert not out.exists()
    receipt=E/(a.case+'.json');run=json.loads(receipt.read_text());par=run['parameters'];assert run['exit_code']==0 and par['material_interface']=='one_solid_s_g_w'
    exodus=Path('build/reference-model')/(a.case+'.e')
    with Dataset(exodus) as f:
        conn=np.asarray(f['connect1'][:],dtype=int)-1;X=np.column_stack([np.asarray(f['coordx'][:]),np.asarray(f['coordy'][:])])[conn]
        names=list(chartostring(f['name_nod_var'][:]));times=np.asarray(f['time_whole'][:])
        nod={name:np.asarray(f[f'vals_nod_var{names.index(name)+1}'][:])[:,conn] for name in ['ux','uy','d']}
    layout=rectangular_layout(X);grid=layout['grid'];x=layout['x_edges'];n=len(x)-1
    centers=np.flatnonzero(abs(layout['y_edges']-3.)<1e-12)
    if len(centers)!=1 or centers[0]>=len(layout['y_edges'])-1:raise ValueError('Require an interior reference edge at the declared horizontal centerline.')
    row=[grid[(i,int(centers[0]))] for i in range(n)]
    center_nodes=[0,4,1];assert np.max(abs(nod['uy'][:,row][:,:,center_nodes]))<1e-9
    history=[];initial={}
    for k,t in enumerate(times):
        d=np.r_[[nod['d'][k,e,0] for e in row],nod['d'][k,row[-1],1]];records=[]
        for threshold in [.25,.5,.75]:
            result=connected_interval(x,d,threshold,3.);current=[]
            for point in result['reference_interval']:
                i=min(int(np.searchsorted(x,point,side='right')-1),n-1);e=row[i];xi=2*(point-x[i])/layout['widths'][e]-1
                N=reference_shapes(X[e],xi,-1.)[0];u=np.column_stack([nod['ux'][k,e],nod['uy'][k,e]])
                current.append((N@(X[e]+u)).tolist())
            reference=result['reference_interval']
            if k==0:initial[threshold]=reference
            result.update(current_tips=current,current_tip_separation=current[1][0]-current[0][0],
                reference_tip_growth=[initial[threshold][0]-reference[0],reference[1]-initial[threshold][1]],
                tip_advection=[current[j][0]-reference[j] for j in [0,1]])
            records.append(result)
        history.append(dict(time=float(t),thresholds=records))
    paths=[Path(__file__),Path(__file__).with_name('straight_fracture_tips.py'),Path(__file__).with_name('transverse_mesh.py'),Path(__file__).parent/'wilson_landis/circular_mesh.py',receipt,exodus]
    out.write_text(json.dumps(dict(scope=__doc__,case=a.case,history=history,straight_horizontal_symmetry_explicit=True,
        ridge_convention='seed-connected Q1 damage threshold on the symmetric reference centerline; current tips use Q2 displacement',
        reference_geometry='actual_affine_QUAD9_rectangles',
        current_arclength_for_bent_cracks_established=False,opening_resolution_item9='outstanding',
        bindings={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),indent=2)+'\n');print(out)
    print('final',history[-1])


if __name__=='__main__':main()
