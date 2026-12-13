"""Check preparation transfer and source-free stationarity before fluid injection."""
from pathlib import Path
from accepted_history_snapshot import require_closed_history_data
import argparse,hashlib,json
import numpy as np
from netCDF4 import Dataset,chartostring


def read(path):
    with Dataset(path) as f:
        names=list(chartostring(f['name_nod_var'][:]));en=list(chartostring(f['name_elem_var'][:])) if 'name_elem_var' in f.variables else []
        conn=np.asarray(f['connect1'][:],dtype=int)-1
        points=np.column_stack([np.asarray(f['coordx'][:]),np.asarray(f['coordy'][:])])
        nod={n:np.asarray(f[f'vals_nod_var{names.index(n)+1}'][:]) for n in names}
        cell={n:np.asarray(f[f'vals_elem_var{en.index(n)+1}eb1'][:]) for n in ['pressure_cell','saturation_cell'] if n in en}
        times=np.asarray(f['time_whole'][:])
    return dict(conn=conn,points=points,nod=nod,cell=cell,times=times)


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('case');parser.add_argument('--name',required=True);parser.add_argument('--require-exact-boundary',action='store_true');parser.add_argument('--require-exact-seed',action='store_true');a=parser.parse_args()
    E=Path('validation/evidence/reference-model');target=E/(a.name+'.json');assert not target.exists()
    receipt=E/(a.case+'.json');run=json.loads(receipt.read_text());p=run['parameters'];assert require_closed_history_data(run)
    prepname=p['prepared_from'];preppath=E/(prepname+'.json');prep=json.loads(preppath.read_text());assert prep['exit_code']==0
    flow_file=Path('build/reference-model')/(a.case+'.e');prep_file=Path('build/reference-model')/(prepname+'.e')
    flow,old=read(flow_file),read(prep_file)
    assert np.array_equal(flow['conn'],old['conn']) and np.array_equal(flow['points'],old['points'])
    assert len(flow['times'])>1 and abs(flow['times'][1]-p['dt'])<1e-12
    source_free=np.flatnonzero(flow['times']<=p['source_start_time']+1e-12)
    assert len(source_free)>1, 'Require at least one source-free step.'
    vertices=np.unique(flow['conn'][:,:4]);errors={}
    for field in ['ux','uy','d']:
        selected=vertices if field=='d' else np.arange(len(flow['points']))
        errors['initial_'+field]=float(np.max(abs(flow['nod'][field][0,selected]-old['nod'][field][-1,selected])))
        errors['source_free_'+field]=float(np.max(abs(flow['nod'][field][source_free][:,selected]-flow['nod'][field][0,selected])))
    conn=flow['conn'][:,:4]
    pw=flow['nod']['pw'][:,conn]+flow['cell']['pressure_cell'][:,:,None]
    S=flow['nod']['sg'][:,conn]+(flow['cell']['saturation_cell'][:,:,None] if 'saturation_cell' in flow['cell'] else 0.)
    errors['source_free_pressure']=float(np.max(abs(pw[source_free])))
    errors['source_free_saturation']=float(np.max(abs(S[source_free]-p['gas'])))
    phases=['g','w'] if p['gas'] else ['w']
    errors['source_free_fluid_velocity']=max(float(np.max(abs(flow['nod']['v'+phase+axis][source_free]))) for phase in phases for axis in ['x','y'])
    gates={key:(1e-9 if key in ['source_free_pressure','source_free_saturation'] else 1e-10) for key in errors}
    boundary=np.any((abs(flow['points'])<1e-12)|(abs(flow['points']-6)<1e-12),axis=1)
    boundary_max=max(float(np.max(abs(flow['nod'][field][source_free][:,boundary]))) for field in ['ux','uy'])
    exact_boundary=boundary_max==0.
    seed=vertices[(abs(flow['points'][vertices,1]-3)<1e-8)&(flow['points'][vertices,0]>=2-1e-12)&(flow['points'][vertices,0]<=4+1e-12)]
    assert len(seed)>0
    seed_error=float(np.max(abs(flow['nod']['d'][:,seed]-1.)))
    exact_seed=seed_error==0.
    passed=all(value<gates[key] for key,value in errors.items()) and (exact_boundary or not a.require_exact_boundary) and (exact_seed or not a.require_exact_seed)
    paths=[Path(__file__),receipt,preppath,flow_file,prep_file]
    target.write_text(json.dumps(dict(passed=passed,scope=__doc__,case=a.case,prepared_from=prepname,\
        source_run_completion_verified=run['exit_code']==0,accepted_history_snapshot=bool(run.get('accepted_history_snapshot')),
        source_free_first_step=float(flow['times'][1]),source_free_last_step=float(flow['times'][source_free[-1]]),source_free_states_checked=len(source_free),exact_seed_required=a.require_exact_seed,maximum_fixed_seed_damage_error=seed_error,exact_seed_passed=exact_seed,exact_boundary_required=a.require_exact_boundary,initial_and_first_step_boundary_displacement_maximum=boundary_max,exact_boundary_passed=exact_boundary,errors=errors,gates=gates,raw_non_DOF_damage_output_is_not_the_test=True,
        physical_opening_or_propagation_agreement_established=False,bindings={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),indent=2)+'\n')
    print(target,passed,errors);assert passed,'Preserve failed stationarity/transfer evidence.'


if __name__=='__main__':main()
