"""Audit accepted numerical initialization fields from a live-source snapshot.

A converged saved step may be inspected independently of the later source
exit. This checks only the frozen numerical prefix, not the original full
request or a physical equilibrium. No new application is run.
"""
from pathlib import Path
import argparse,json,os,sys
import numpy as np
from netCDF4 import Dataset,chartostring
from audit_static_proximal_initializer_r1 import assemble
sys.path.insert(0,str(Path(__file__).resolve().parent/'wilson_landis'))
from verify_kgd_bracket_prefix import checked,sha

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--snapshot',required=True);parser.add_argument('--name',required=True)
    parser.add_argument('--cpu',type=int,required=True)
    args=parser.parse_args();os.sched_setaffinity(0,{args.cpu})
    E=Path('validation/evidence/reference-model');proof=E/(args.snapshot+'.json');snapshot=checked(proof)
    assert snapshot['snapshot_integrity_verified'] and snapshot['source_application_exit_code'] is None
    assert not snapshot['producer_interrupted'] and not snapshot['physical_time_advanced']
    config_path=Path(snapshot['archived_config']);config=json.loads(config_path.read_text());p=config['parameters']
    assert p['stage']=='static_proximal_initializer' and p['quadrature_order']=='SEVENTH'
    assert p['numerical_proximal_coefficient']==1 and p['beta_s']==1/30000
    assert not p['physical_damage_viscosity_changed']
    field=Path(snapshot['archived_field'])
    def read(path):
        with Dataset(path) as f:
            points=np.column_stack([f['coordx'][:],f['coordy'][:]])
            conn=np.asarray(f['connect1'][:],int)-1
            names=list(chartostring(f['name_nod_var'][:]))
            values={n:np.asarray(f['vals_nod_var'+str(names.index(n)+1)][:]) for n in ['ux','uy','d','pw','sg']}
            return points,conn,values,np.asarray(f['time_whole'][:],float)
    points,conn,values,times=read(field)
    np.testing.assert_array_equal(times,snapshot['accepted_numerical_times'])
    assert len(times)==snapshot['accepted_numerical_steps']+1
    np.testing.assert_allclose(times,np.arange(len(times))*p['numerical_pseudo_dt'],rtol=0,atol=1e-14)
    assert np.max(abs(values['pw']))==np.max(abs(values['sg']))==0
    source_path=E/(p['preparation_initial_guess']+'.json');source=checked(source_path)
    assert source['exit_code']==0 and source['all_ranks_library_verified']
    assert source['parameters']['material']==p['material']
    original=Path('build/reference-model')/(p['preparation_initial_guess']+'.e')
    assert sha(original)==source['bindings'][str(original)]
    xp,xc,xv,xt=read(original);lookup={tuple(point):i for i,point in enumerate(xp)}
    assert len(lookup)==len(xp)==len(points)
    mapping=np.asarray([lookup[tuple(point)] for point in points],int)
    assert set(map(tuple,mapping[conn]))==set(map(tuple,xc))
    vertices=np.unique(conn[:,:4])
    initial_errors={n:float(np.max(abs(values[n][0]-xv[n][-1,mapping]))) for n in ['ux','uy']}
    initial_errors['d']=float(np.max(abs(values['d'][0,vertices]-xv['d'][-1,mapping[vertices]])))
    assert max(initial_errors.values())<5e-10
    rows=[]
    for k in range(len(times)):
        increment=np.zeros(len(points)) if k==0 else values['d'][k]-values['d'][k-1]
        result=assemble(points,conn,np.column_stack([values['ux'][k],values['uy'][k]]),values['d'][k],p['material'],p['beta_s'],increment,p['numerical_pseudo_dt'])
        compiled=float(snapshot['compiled_energy_history'][k]['energy']);error=abs(result['energy']/compiled-1)
        gates=dict(energy_reader=error<1e-10,bounds=result['damage_bounds_passed'],seed=result['fixed_seed_error']==0,rigid_pins=result['maximum_pin_displacement_error']<1e-12,domain=all(r['passed'] for r in result['sampled_domain'].values()))
        if k:gates.update(force=result['force_gate_passed'],proximal_damage=result['damage_KKT_gate_passed'],energy_descent=result['energy']+result['proximal_penalty']<=rows[-1]['independent_state']['energy']+1e-12)
        rows.append(dict(numerical_step=k,numerical_time=float(times[k]),independent_state=result,compiled_energy=compiled,relative_energy_error=error,gates=gates,passed=all(gates.values())))
        print('numerical step',k,gates,'original damage',result['original_damage_KKT_divided_by_reference_effective_Gc'],flush=True)
    passed=all(row['passed'] for row in rows)
    output=E/(args.name+'.json');assert not output.exists()
    paths=[Path(__file__),proof,config_path,field,source_path,original,Path('validation/reference_model/audit_static_proximal_initializer_r1.py'),Path('validation/reference_model/damaged_grain_field_reference.py'),Path('validation/reference_model/verify_traction_free_preparation_equilibrium_r2.py')]
    output.write_text(json.dumps(dict(scope=__doc__,passed=passed,case=snapshot['case'],accepted_numerical_prefix_only=True,accepted_numerical_steps=snapshot['accepted_numerical_steps'],original_requested_numerical_steps=snapshot['original_request_numerical_steps'],source_exit_status_at_capture=None,initial_source_field_differences=initial_errors,steps=rows,physical_initialization_qualified=False,physical_opening_gate9_qualified=False,physical_time_advanced=False,bindings={str(path):sha(path) for path in paths}),indent=2)+'\n');print(output,passed,flush=True);assert passed

if __name__=='__main__':main()
