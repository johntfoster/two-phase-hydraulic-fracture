"""Test framework projection of an out-of-bounds Newton predictor.

Solve a spatially uniform bounded scalar ODE, not fracture physics. The raw
third-step guess is1.1 with upper bound1. A logarithmic material guard is
finite through1 and invalid at1.1. The unbounded negative control must fail.
No accepted field is modified after solving.
"""
from pathlib import Path
import json,os,re,subprocess
import numpy as np
from netCDF4 import Dataset,chartostring
from verify_kgd_bracket_prefix import sha

def deck(bounded):
    bounds="""[Bounds]
  [lower]
    type = ConstantBounds
    variable = bounds_dummy
    bounded_variable = d
    bound_type = lower
    bound_value = 0
  []
  [upper]
    type = ConstantBounds
    variable = bounds_dummy
    bounded_variable = d
    bound_type = upper
    bound_value = 1
  []
[]
""" if bounded else ''
    return """[Problem]
  type = FractureProblem
  recover_function_domain_errors = true
[]
[Mesh]
  type = GeneratedMesh
  dim = 1
  nx = 1
[]
[Variables]
  [d]
    initial_condition = 0.2
  []
[]
[AuxVariables]
  [bounds_dummy]
  []
[]
[Kernels]
  [time]
    type = ADTimeDerivative
    variable = d
  []
  [drive]
    type = BodyForce
    variable = d
    value = 0.3
  []
  [domain_guard]
    type = ADMatReaction
    variable = d
    reaction_rate = guard
  []
[]
[Materials]
  [guard]
    type = ADParsedMaterial
    property_name = guard
    coupled_variables = d
    expression = '1e-30*log(1.000001-d)'
  []
[]
"""+bounds+"""[Executioner]
  type = Transient
  scheme = implicit-euler
  solve_type = NEWTON
  dt = 1
  end_time = 3
  nl_max_its = 8
  nl_abs_tol = 1e-12
  nl_rel_tol = 1e-13
  petsc_options_iname = '-snes_type -ksp_type -pc_type"""+(' -snes_vi_zero_tolerance' if bounded else '')+"""'
  petsc_options_value = '"""+('vinewtonrsls preonly lu 1e-12' if bounded else 'newtonls preonly lu')+"""'
  [Predictor]
    type = SimplePredictor
    scale = 1
  []
[]
[Outputs]
  exodus = true
  csv = true
[]
"""

def main():
    os.sched_setaffinity(0,{10});name='KGD-predictor-bound-projection-r1';E=Path('validation/evidence/reference-model');out=E/(name+'.json');assert not out.exists();root=Path('.agent-runtime/reference-model/wilson-landis')/name;root.mkdir(exist_ok=False)
    app=Path('.agent-runtime/damaged-grain-compliance-cohort-r1/moose_app/four_phase_fracture-opt').resolve();library=app.parent/'lib/libfour_phase_fracture-opt.so.0';digest=sha(library);runs=[];paths=[Path(__file__),app,library,Path('.agent-runtime/moose/framework/src/predictors/SimplePredictor.C'),Path('.agent-runtime/moose/framework/src/systems/NonlinearSystemBase.C')]
    for bounded in [True,False]:
        label='bounded' if bounded else 'unbounded_negative_control';folder=root/label;folder.mkdir();input_path=folder/'control.i';input_path.write_text(deck(bounded));base=folder/'solution';log=folder/'control.log';command=[str(app),'--n-threads=1','-i',str(input_path),'Outputs/file_base='+str(base)]
        with log.open('x') as f:run=subprocess.run(command,stdout=f,stderr=subprocess.STDOUT,timeout=30,env=dict(os.environ,OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1'))
        raw=re.sub(r'\x1b\[[0-9;]*m','',log.read_text());record=dict(label=label,exit_code=run.returncode,command=command,predictor_applied='Applying predictor with scale factor = 1' in raw)
        if base.with_suffix('.e').exists():
            with Dataset(base.with_suffix('.e')) as f:
                names=list(chartostring(f['name_nod_var'][:]));values=np.asarray(f['vals_nod_var'+str(names.index('d')+1)][:]);times=np.asarray(f['time_whole'][:]);record.update(saved_times=times.tolist(),values=values.tolist())
            paths.append(base.with_suffix('.e'))
        runs.append(record);paths += [input_path,log]
    success=runs[0];negative=runs[1];expected=np.minimum(.2+.3*np.array(success.get('saved_times',[])),1.)
    passed=bool(success['exit_code']==0 and success['saved_times']==[0.,1.,2.,3.] and success['predictor_applied'] and np.max(abs(np.array(success['values'])-expected[:,None]))<1e-10 and negative['exit_code']!=0 and negative['predictor_applied'])
    result=dict(scope=__doc__,passed=passed,raw_third_step_predictor=1.1,upper_bound=1.,runs=runs,physical_fracture_validation=False,accepted_solution_clipping_used=False,library_unchanged=sha(library)==digest,bindings={str(p):sha(p) for p in paths});out.write_text(json.dumps(result,indent=2)+'\n');print(out,passed);assert passed

if __name__=='__main__':main()
