"""Bounded shared-damage evolution versus independent scalar energy minimization."""
from pathlib import Path
import csv,hashlib,json,subprocess
import numpy as np
from scipy.optimize import minimize_scalar
from input_file import block,section
from model import Data,evaluate


def main():
    path=Path('.agent-runtime/reference-model/damage-history.i');base=Path('build/reference-model/damage-history')
    eta=.1;dt=.1
    entries={
        'Variables':{'d':{}},
        'AuxVariables':{'disp':{'order':'SECOND'},'pw':{},'sg':{'initial_condition':.25},'bounds_dummy':{}},
        'Functions':{'extension':{'type':'ParsedFunction','expression':"'if(t<=.3,.4*t,.24-.4*t)*x'"}},
        'AuxKernels':{'extension':{'type':'FunctionAux','variable':'disp','function':'extension','execute_on':"'INITIAL TIMESTEP_BEGIN'"}},
        'Materials':{'active':{'type':'ADReferenceDamageEnergy','displacements':'disp','damage':'d','pressure_w':'pw','gas_saturation':'sg',
            'G':"'1.2 .8'",'K':"'3 2'",'K_s':"'30 25'",'reference_fraction':"'.4 .3'",'reference_density':"'2 3 .8 1.2'",'fluid_bulk':"'4 8'",'toughness':"'.04 .06'",'length':"'.6 .8'",'degradation_shape':"'1.01 1.02'"}},
        'Kernels':{'damage':{'type':'ADFractureWeakBalance','variable':'d','local':'fracture_damage_force','gradient':'fracture_microstress','rate_coefficient':eta,'rate_weight':'fracture_J'}},
        'Bounds':{'lower':{'type':'VariableOldValueBounds','variable':'bounds_dummy','bounded_variable':'d','bound_type':'lower'},
            'upper':{'type':'ConstantBounds','variable':'bounds_dummy','bounded_variable':'d','bound_type':'upper','bound_value':1}},
        'Postprocessors':{'damage':{'type':'ElementAverageValue','variable':'d'},'damage_min':{'type':'NodalExtremeValue','variable':'d','value_type':'min'},'damage_max':{'type':'NodalExtremeValue','variable':'d','value_type':'max'}}}
    text='[Mesh]\n  type = GeneratedMesh\n  dim = 1\n  nx = 3\n  elem_type = EDGE3\n[]\n'
    for title,objects in entries.items():text+=section(title,[block(name,values) for name,values in objects.items()])
    text+='''[Executioner]
  type = Transient
  scheme = implicit-euler
  solve_type = NEWTON
  dt = .1
  end_time = .6
  nl_abs_tol = 1e-12
  petsc_options_iname = '-snes_type -ksp_type -pc_type'
  petsc_options_value = 'vinewtonrsls preonly lu'
  [Quadrature]
    order = FIFTH
  []
[]
[Outputs]
  csv = true
[]
'''
    path.write_text(text)
    with path.with_suffix('.log').open('w') as log:
        subprocess.run(['moose_app/four_phase_fracture-opt','--n-threads=1','-i',str(path),'Outputs/file_base='+str(base)],stdout=log,stderr=subprocess.STDOUT,check=True)
    rows=list(csv.DictReader(base.with_suffix('.csv').open()));data=Data(capillary_offset=0,capillary_curvature=0);old=0.;records=[]
    for row in rows:
        t=float(row['time'])
        if t==0:continue
        F=np.eye(3);F[0,0]+= .4*t if t<=.3+1e-12 else .24-.4*t
        J=np.linalg.det(F)
        def functional(d):return evaluate(F,d,np.zeros(3),0,.25,data)['potential']+eta*J/(2*dt)*(d-old)**2
        solution=minimize_scalar(functional,bounds=(old,1),method='bounded',options={'xatol':1e-13})
        expected=min((old,solution.x,1.),key=functional)
        actual=float(row['damage']);defect=abs(actual-expected)
        assert defect<2e-7,(t,actual,expected)
        assert actual>=old-1e-10 and float(row['damage_max'])-float(row['damage_min'])<1e-9,row
        records.append({'time':t,'damage':actual,'independent_damage':expected,'defect':defect,'current_volume':J})
        old=actual
    assert records[2]['damage']>records[0]['damage']+1e-3,records
    assert abs(records[-1]['damage']-records[-2]['damage'])<1e-9,records
    receipt={'scope':'homogeneous finite-extension and unloading with shared irreversible damage, both mineral laws, fixed pressure and current-volume viscous resistance','eta':eta,'dt':dt,'cases':records,'input_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'library_sha256':hashlib.sha256(Path('moose_app/lib/libfour_phase_fracture-opt.so.0').read_bytes()).hexdigest()}
    Path('validation/evidence/reference-model/damage-history.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print('Passed finite-extension shared-damage evolution, current-volume viscosity and irreversible unloading.')

if __name__=='__main__':main()
