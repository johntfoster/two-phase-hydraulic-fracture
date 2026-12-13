"""Verify discrete moving-solid velocity data and its AD boundary Jacobian."""
from pathlib import Path
import argparse,json,os,re,subprocess,sys,types
import numpy as np
from input_file import block,section
import mpi_case_runner as runner
sys.path.insert(0,str(Path(__file__).resolve().parent/'wilson_landis'))
from verify_kgd_bracket_prefix import checked,sha

def deck_text(power,dt,amplitude,wrong=False,probe=False):
 values={}
 shapes={'x':'x+0.2*y','y':'-0.5*x+0.3*y+1'}
 for axis,spatial in shapes.items():
  a=amplitude if axis=='x' else -.7*amplitude
  values['u_'+axis]=dict(type='ParsedFunction',expression="'"+str(a)+'*t^'+str(power)+'*('+spatial+")'")
  values['v_'+axis]=dict(type='ParsedFunction',expression="'"+str(a)+'*(t^'+str(power)+'-(t-'+str(dt)+')^'+str(power)+')/'+str(dt)+'*('+spatial+")'")
 objects=dict(Mesh=dict(type='GeneratedMesh',dim=2,nx=2,ny=2,elem_type='QUAD9'),
  Variables={n:dict(order='SECOND') for n in ['ux','uy','vwx','vwy']},Functions=values,
  Materials={axis:dict(type='ADParsedMaterial',coupled_variables='u'+axis,property_name='identity_'+axis,expression='u'+axis) for axis in ['x','y']},
  Kernels={},BCs={},Postprocessors={},Preconditioning=dict(smp=dict(type='SMP',full='true')),
  Executioner=dict(type='Transient',scheme='implicit-euler',dt=dt,end_time=.3,timestep_tolerance='1e-10',solve_type='NEWTON',nl_abs_tol='1e-13',nl_rel_tol='1e-13',nl_max_its=10,
   petsc_options_iname="'-snes_type -ksp_type -pc_type -pc_factor_mat_solver_type'",petsc_options_value="'newtonls preonly lu mumps'"),Outputs=dict(csv='true',exodus='true'))
 for axis in ['x','y']:
  u='u'+axis;v='vw'+axis
  objects['Kernels'][u]=dict(type='ADFractureWeakBalance',variable=u,local='identity_'+axis)
  objects['Kernels'][u+'_forcing']=dict(type='ADBodyForce',variable=u,function='u_'+axis)
  objects['Kernels'][v]=dict(type='ADDiffusion',variable=v)
  objects['BCs'][v]=dict(type='ADFunctionDirichletBC',variable=v,boundary="'left right top bottom'",function='u_'+axis) if wrong else dict(type='ADFluidFollowsSolidBC',variable=v,boundary="'left right top bottom'",displacement=u)
  for n,f in [(u,'u_'+axis),(v,'v_'+axis)]:objects['Postprocessors'][n+'_error']=dict(type='ElementL2Error',variable=n,function=f,execute_on="'INITIAL TIMESTEP_END'")
 if probe:objects['Problem']=dict(type='FractureJacobianProbeProblem',probe_variables="'ux uy'",probe_steps="'1e-6 1e-7'",probe_row_blocks='true')
 simple={'Mesh','Problem','Executioner','Outputs'}
 return ''.join(section(k,[f'  {name} = {value}' for name,value in obj.items()]) if k in simple else section(k,[block(name,params) for name,params in obj.items()]) for k,obj in objects.items())

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--ranks',type=int,choices=[1,2],required=True);p.add_argument('--name',required=True);a=p.parse_args()
 E=Path('validation/evidence/reference-model');output=E/(a.name+'.json');assert not output.exists()
 app=Path('.agent-runtime/solid-following-fluid-boundary-cohort-r1/moose_app/four_phase_fracture-opt').resolve();library=app.parent/'lib/libfour_phase_fracture-opt.so.0'
 build=Path('.agent-runtime/solid-following-fluid-boundary-cohort-r1/build-execution-r1.json');assert checked(build)['compiled'];digest=sha(library)
 os.sched_setaffinity(0,{14,15});os.nice(10);launcher=Path(sys.prefix)/'bin/mpiexec';assert 'Open MPI) 5.0.8' in subprocess.check_output([str(launcher),'--version'],text=True)
 def launch(command,**kwargs):
  command[:]=['/usr/bin/timeout','60',str(launcher),'--bind-to','none',*command[1:]];return subprocess.Popen(command,**kwargs)
 runner.RANKS=a.ranks;runner.subprocess=types.SimpleNamespace(Popen=launch,STDOUT=subprocess.STDOUT)
 records=[];paths=[Path(__file__),build,library]
 for label,power,dt,amplitude,wrong,probe in [('linear-dt0p1',1,.1,.1,False,False),('quadratic-dt0p1',2,.1,.1,False,False),('linear-dt0p05',1,.05,.1,False,False),('quadratic-dt0p05',2,.05,.1,False,False),('zero-motion',2,.1,0.,False,False),('wrong-displacement-data',2,.1,.1,True,False),('boundary-Jacobian',2,.1,.1,False,True)]:
  case=a.name+'-'+label;runtime=Path('.agent-runtime/reference-model')/case;runtime.mkdir(exist_ok=False);deck=runtime/'control.i';deck.write_text(deck_text(power,dt,amplitude,wrong,probe))
  try:runner.run(app,deck,runtime/'result',runtime,case,dict(app=str(app),stage='discrete moving-solid boundary control',mpi_entrypoint_source=str(Path(__file__))))
  except RuntimeError:pass
  receipt=E/(case+'.json');run=checked(receipt);log=runtime/(case+'.log');content=log.read_text();assert run['all_ranks_library_verified'] and run['library_sha256']==digest
  if probe:
   actions=[dict(variable=v,step=float(h),action_norm=float(n),relative_error=float(e)) for v,h,n,e in re.findall(r'JACOBIAN_ACTION variable=(\w+) step=(\S+) action_norm=(\S+) fd_norm=\S+ error_norm=\S+ relative_error=(\S+)',content)]
   blocks=[dict(column=v,row=r,step=float(h),action_norm=float(n),error_norm=float(e)) for v,r,h,n,e in re.findall(r'JACOBIAN_ROW column=(\w+) row=(\w+) step=(\S+) action_norm=(\S+) error_norm=(\S+)',content)]
   assert run['exit_code']!=0 and 'JACOBIAN_ACTION_PROBE_COMPLETE' in content and len(actions)==4 and len(blocks)==16
   errors=[v['relative_error'] for v in actions];cross=[v for v in blocks if (v['column'],v['row']) in [('ux','vwx'),('uy','vwy')]]
   valid=max(errors)<1e-7 and len(cross)==4 and min(v['action_norm'] for v in cross)>.01
   record=dict(case=label,passed=valid,intentional_probe_exit=run['exit_code'],actions=actions,blocks=blocks)
  else:
   assert run['exit_code']==0 and len(run['history'])>=4
   errors={n:max(float(r[n+'_error']) for r in run['history'][1:]) for n in ['ux','uy','vwx','vwy']}
   valid=max(errors.values())<1e-11 if not wrong else max(errors['ux'],errors['uy'])<1e-11 and min(errors['vwx'],errors['vwy'])>1e-3
   record=dict(case=label,passed=valid,expected_wrong_data_rejection=wrong,maximum_noninitial_L2_errors=errors,saved_states=len(run['history']))
  records.append(record);paths.extend([receipt,deck,log]);print(label,record['passed'],flush=True)
 assert sha(library)==digest
 result=dict(scope=__doc__,passed=all(r['passed'] for r in records),mpi_ranks=a.ranks,records=records,library_sha256=digest,
  nonlinear_history_interpolation='Quadratic displacement and intrinsic velocity; backward Euler',
  no_physical_fracture_or_transport_verification_implied=True,production_adoption=False,
  bindings={str(p):sha(p) for p in paths})
 output.write_text(json.dumps(result,indent=2)+'\n');print(output,result['passed'],flush=True);assert result['passed']
if __name__=='__main__':main()
