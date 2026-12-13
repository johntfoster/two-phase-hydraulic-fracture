"""Check actual graded-core maps and saved Q2/Q1 nodal traces.

This is postprocessing geometry evidence. It retains the executed material
scope and establishes neither propagation nor a physical crack-side trace.
"""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
from netCDF4 import Dataset, chartostring
from rectangular_core_lookup import RectangularCore
from circular_kgd_fields import basis


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('case');p.add_argument('--name',required=True);a=p.parse_args()
    E=Path('validation/evidence/reference-model');out=E/(a.name+'.json');assert not out.exists()
    receipt=E/(a.case+'.json');run=json.loads(receipt.read_text());assert run['exit_code']==0
    params=run['parameters'];exodus=Path('build/reference-model/wilson-landis')/(a.case+'.e')
    assert hashlib.sha256(exodus.read_bytes()).hexdigest()==run['bindings'][str(exodus)]
    control=E/'graded-core-trace-lookup-controls-r2.json';c=json.loads(control.read_text());assert c['passed']
    for name,digest in c['bindings'].items():assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==digest
    with Dataset(exodus) as f:
        conn=np.asarray(f['connect1'][:],int)-1;points=np.column_stack([f['coordx'][:],f['coordy'][:]])
        names=list(chartostring(f['name_nod_var'][:]));fields={n:np.asarray(f[f'vals_nod_var{names.index(n)+1}'][-1]) for n in ['ux','uy','d']}
    X=points[conn];core=RectangularCore(X,params['core_half_width'],params['core_height'])
    ids=np.unique(conn[core.elements]);xy=points[ids];e,xi,eta=core.locate(xy[:,0],xy[:,1]);N,_,_,_=basis(xi,eta)
    errors={'map':float(np.max(abs(np.einsum('en,eni->ei',N,X[e])-xy)))}
    for field in ['ux','uy']:
        errors[field]=float(np.max(abs(np.einsum('en,en->e',N,fields[field][conn[e]])-fields[field][ids])))
    vertices=np.unique(conn[core.elements,:4]);xy=points[vertices];e,xi,eta=core.locate(xy[:,0],xy[:,1]);_,_,P,_=basis(xi,eta)
    errors['damage_corner_DOF']=float(np.max(abs(np.einsum('en,en->e',P,fields['d'][conn[e,:4]])-fields['d'][vertices])))
    passed=max(errors.values())<1e-12
    paths=[Path(__file__),receipt,exodus,control,Path(__file__).with_name('rectangular_core_lookup.py'),Path(__file__).with_name('circular_kgd_fields.py'),Path(__file__).resolve().parents[1]/'transverse_mesh.py']
    out.write_text(json.dumps(dict(scope=__doc__,passed=passed,case=a.case,stage=params['stage'],
        core_cells=len(core.elements),core_nodes=len(ids),x_intervals=len(core.x)-1,y_intervals=len(core.y)-1,
        y_interval_minimum=float(np.min(np.diff(core.y))),y_interval_maximum=float(np.max(np.diff(core.y))),
        maximum_errors=errors,gate=1e-12,physical_surface_identification_verified=False,
        bindings={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),indent=2)+'\n')
    print(out,passed,errors);assert passed


if __name__=='__main__':main()
