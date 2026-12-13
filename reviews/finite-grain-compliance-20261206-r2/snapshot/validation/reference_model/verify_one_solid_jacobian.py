"""PETSc finite-difference check of production volume constitutive FE blocks.

Artificial local phase-mass constraints keep pressure/saturation rows active;
this is a Jacobian fixture, not a transport verification problem.
"""
from pathlib import Path
import hashlib,json,os,re,subprocess
import numpy as np
from model import properties
from generate_one_solid_probe import reference_data
import argparse
from input_file import block,section


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--name',required=True);parser.add_argument('--app',default='moose_app/four_phase_fracture-opt');args=parser.parse_args()
    app=Path(args.app).resolve();library=(app.parent/'lib/libfour_phase_fracture-opt.so.0').resolve()
    evidence=Path('validation/evidence/reference-model')/(args.name+'.json');assert not evidence.exists()
    F=np.array([[1.08,.04,0],[-.02,.98,0],[0,0,1.]])
    target=properties(F,.35,np.zeros(3),.3,.25,reference_data())
    variables={'ux':{'order':'SECOND'},'uy':{'order':'SECOND'},'damage':{'initial_condition':.35},
        'pw':{'initial_condition':.31},'pressure_cell':{'family':'MONOMIAL','order':'CONSTANT'},
        'sg':{'initial_condition':.25},'saturation_cell':{'family':'MONOMIAL','order':'CONSTANT'}}
    functions={name:{'type':'ParsedFunction','expression':f"'{F[i,0]-(1 if i==0 else 0)}*x+{F[i,1]-(1 if i==1 else 0)}*y'"} for i,name in enumerate(('ux_exact','uy_exact'))}
    initials={name:{'type':'FunctionIC','variable':name,'function':name+'_exact'} for name in ('ux','uy')}
    params={'type':'ADReferenceDamageEnergy','displacements':"'ux uy'",'damage':'damage','pressure_w':'pw','pressure_enrichment':'pressure_cell','gas_saturation':'sg','saturation_enrichment':'saturation_cell',
        'G':"'3'",'K':"'8'",'K_s':str(8/.3),'reference_fraction':"'.8'",'reference_density':"'2 .8 1.2'",'fluid_bulk':"'4 8'",'toughness':"'.04'",'length':"'.6'",'degradation_shape':"'1.01'",'capillary_offset':.05,'capillary_curvature':.2}
    kernels={name:{'type':'ADFractureMixtureMomentum','variable':name,'component':i,'include_inertia':'false','fluid_phases':"''"} for i,name in enumerate(('ux','uy'))}
    kernels['damage']={'type':'ADFractureWeakBalance','variable':'damage','local':'fracture_damage_force','gradient':'fracture_microstress'}
    kernels['damage_source']={'type':'ADBodyForce','variable':'damage','value':target['fracture_damage_force']}
    for phase,fields in (('water',('pw','pressure_cell')),('gas',('sg','saturation_cell'))):
        name=f'fracture_{phase}_reference_mass'
        for field in fields:
            kernels[field]={'type':'ADFractureWeakBalance','variable':field,'local':name}
            kernels[field+'_source']={'type':'ADBodyForce','variable':field,'value':target[name]}
    bounds="'left right bottom top'"
    bcs={name:{'type':'FunctionDirichletBC','variable':name,'function':name+'_exact','boundary':bounds} for name in ('ux','uy')}
    for field,value in (('damage',.35),('pw',.3),('sg',.25)):
        bcs[field]={'type':'DirichletBC','variable':field,'value':value,'boundary':bounds}
    text='[Mesh]\n  type = GeneratedMesh\n  dim = 2\n  nx = 2\n  ny = 2\n  elem_type = QUAD9\n[]\n'
    for title,entries in (('Variables',variables),('Functions',functions),('ICs',initials),('Materials',{'active':params}),('Kernels',kernels),('BCs',bcs)):
        text+=section(title,[block(name,values) for name,values in entries.items()])
    text+='''[Executioner]
  type = Steady
  solve_type = NEWTON
  nl_abs_tol = 1e-11
  nl_rel_tol = 1e-9
  nl_max_its = 8
  petsc_options = '-snes_test_jacobian'
  petsc_options_iname = '-ksp_type -pc_type -pc_factor_mat_solver_type'
  petsc_options_value = 'preonly lu mumps'
[]
[Outputs]
  console = true
[]
'''
    path=Path('.agent-runtime/reference-model')/(args.name+'.i');assert not path.exists();path.write_text(text)
    log=path.with_suffix('.log')
    with log.open('w') as output:
        result=subprocess.run([str(app),'--n-threads=1','-i',str(path)],stdout=output,stderr=subprocess.STDOUT,env=dict(os.environ,LD_PRELOAD=str(library)))
    message=log.read_text()
    ratios=[float(value) for value in re.findall(r'\|\|J - Jfd\|\|_F/\|\|J\|\|_F\s*=\s*([0-9.eE+-]+)',message)]
    if result.returncode!=0 or not ratios or max(ratios)>2e-6:
        raise AssertionError((result.returncode,ratios,str(log)))
    out=evidence
    out.write_text(json.dumps({'scope':'one-solid production volume constitutive FE Jacobian, not DG face/transport verification',
        'relative_Frobenius_defects':ratios,'input_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
        'log_sha256':hashlib.sha256(log.read_bytes()).hexdigest(),
        'library_sha256':hashlib.sha256(library.read_bytes()).hexdigest()},indent=2)+'\n')
    print('Passed volume FE Jacobian',ratios)

if __name__=='__main__':main()
