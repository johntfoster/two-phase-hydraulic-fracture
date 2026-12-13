"""Fully coupled closed compression box: both fluids, mechanics, mass and viscous work."""
from pathlib import Path
import argparse,csv,hashlib,json,re,subprocess,os
import numpy as np
from scipy.optimize import root
from input_file import block,section
from model import evaluate
from generate_one_solid_probe import reference_data


def make(path,jacobian=False,relative_flux=False,condensed=False):
    bounds="'left right bottom top'";rate=.01
    variables={name:{'order':'SECOND'} for name in ('ux','uy','vsx','vsy','qgx','qgy','qwx','qwy')}
    variables.update({'pw':{'initial_condition':.3},'pressure_cell':{'family':'MONOMIAL','order':'CONSTANT'},
        'sg':{'initial_condition':.25},'saturation_cell':{'family':'MONOMIAL','order':'CONSTANT'},
        'pressure_gauge':{'family':'SCALAR','order':'FIRST'},'saturation_gauge':{'family':'SCALAR','order':'FIRST'}})
    if condensed:
        variables.pop('vsx');variables.pop('vsy')
    aux={'damage':{'initial_condition':.35},'visc_xx_g':{'family':'MONOMIAL','order':'CONSTANT'},'visc_xx_w':{'family':'MONOMIAL','order':'CONSTANT'}}
    functions={'ux_initial':{'type':'ParsedFunction','expression':"'-.01*x'"},'uy_initial':{'type':'ParsedFunction','expression':"'-.02*y'"},
        'ux_load':{'type':'ParsedFunction','expression':"'(-.01-.01*t)*x'"},'vsx_load':{'type':'ParsedFunction','expression':"'-.01*x'"}}
    initials={'ux':{'type':'FunctionIC','variable':'ux','function':'ux_initial'},'uy':{'type':'FunctionIC','variable':'uy','function':'uy_initial'},
        'vsx':{'type':'FunctionIC','variable':'vsx','function':'vsx_load'}}
    if condensed:initials.pop('vsx')
    materials={'active':{'type':'ADReferenceDamageEnergy','displacements':"'ux uy'",'damage':'damage','pressure_w':'pw','pressure_enrichment':'pressure_cell','gas_saturation':'sg','saturation_enrichment':'saturation_cell',
        'G':"'3'",'K':"'8'",'K_s':str(8/.3),'reference_fraction':"'.8'",'reference_density':"'2 .8 1.2'",'fluid_bulk':"'4 8'",'toughness':"'.04'",'length':"'.6'",'degradation_shape':"'1.01'",'capillary_offset':.05,'capillary_curvature':.2}}
    kernels={};faces={};bcs={};post={};auxkernels={};constraints={};userobjects={}
    materials['eg_porosity']={'type':'ADParsedMaterial','property_name':'eg_porosity','material_property_names':"'fracture_gas_fraction fracture_water_fraction'",'expression':"'fracture_gas_fraction+fracture_water_fraction'"}
    materials['eg_constants']={'type':'ADGenericConstantMaterial','prop_names':"'kr log_sensitivity'",'prop_values':"'1 0'"}
    for i,(u,v) in enumerate((('ux','vsx'),('uy','vsy'))):
        if not condensed:kernels['kinematics_'+u]={'type':'ADFractureSolidKinematics','variable':u,'solid_velocity':v}
        kernels['momentum_'+v]={'type':'ADFractureMixtureMomentum','variable':u if condensed else v,'component':i,'include_inertia':'false','fluid_phases':"'g w'"}
    bcs['ux']={'type':'FunctionDirichletBC','variable':'ux','function':'ux_load','boundary':bounds}
    bcs['uy']={'type':'FunctionDirichletBC','variable':'uy','function':'uy_initial','boundary':bounds}
    bcs['vsx']={'type':'FunctionDirichletBC','variable':'vsx','function':'vsx_load','boundary':bounds}
    bcs['vsy']={'type':'DirichletBC','variable':'vsy','value':0,'boundary':bounds}
    for phase,kind in (('g','gas'),('w','water')):
        materials['flow_'+phase]={'type':'ADFractureFluidBalance','phase':phase,'velocity':f"'q{phase}x q{phase}y'",'solid_velocity':"'ux uy'" if condensed else "'vsx vsy'",'solid_velocity_from_displacement':str(condensed).lower(),'damage':'damage','mass_property':f'fracture_{kind}_reference_mass',
            'fraction_property':f'fracture_{kind}_fraction','fraction_gradient_property':f'fracture_{kind}_fraction_gradient','pressure_property':f'fracture_pressure_{phase}',
            'viscosity':.2 if phase=='g' else 1,'permeability':1,'relative_volume_flux_form':'true' if relative_flux else 'false','include_inertia':'false'}
        materials['eg_transport_'+phase]={'type':'ReferenceEGBrinkmanTransport','prefix':'eg_'+phase,
            'density':'fracture_intrinsic_density_'+phase,'porosity':'eg_porosity','phase_fraction':f'fracture_{kind}_fraction',
            'relative_permeability':'kr','log_mobility_sensitivity':'log_sensitivity','negative_volume_flux':'fracture_volume_gradient_'+phase,
            'viscosity':.2 if phase=='g' else 1,'permeability':1}
        materials['reference_heat_'+phase]={'type':'ADParsedMaterial','property_name':'reference_heat_'+phase,'material_property_names':f"'fracture_J fracture_viscous_dissipation_{phase}'",'expression':f"'fracture_J*fracture_viscous_dissipation_{phase}'"}
        for i,axis in enumerate(('x','y')):
            q='q'+phase+axis
            kernels[q]={'type':'ADFractureWeakBalance','variable':q,'local':f'fracture_momentum_local_{phase}_{i}','gradient':f'fracture_momentum_gradient_{phase}_{i}'}
            bcs[q]={'type':'DirichletBC','variable':q,'boundary':bounds,'value':0}
            if not relative_flux:
                if axis=='x':
                    bcs[q]={'type':'FunctionDirichletBC','variable':q,'boundary':bounds,'function':'vsx_load'}
                    if not condensed:initials[q]={'type':'FunctionIC','variable':q,'function':'vsx_load'}
                faces['pressure_'+q]={'type':'ADFracturePressureFractionFace','variable':q,'component':i,
                    'pressure':f'fracture_pressure_{phase}','fraction':f'fracture_{kind}_fraction'}
        for row in ('pw','sg') if phase=='g' else ('pw',):
            enrichment='pressure_cell' if row=='pw' else 'saturation_cell'
            for variable in (row,enrichment):
                kernels[f'{variable}_{phase}']={'type':'ADFractureWeakBalance','variable':variable,'local':f'fracture_{kind}_mass_rate'}
            kernels[f'flux_{row}_{phase}']={'type':'ADFractureWeakBalance','variable':row,'gradient':f'fracture_mass_gradient_{phase}'}
            faces[f'{row}_{phase}']={'type':'ADEGPhaseMassFlux','variable':enrichment,'negative_mass_flux':f'fracture_mass_gradient_{phase}','pressure':'fracture_pressure_'+phase,'mobility':'eg_'+phase+'_mobility'}
        auxkernels['visc_xx_'+phase]={'type':'ADMaterialRankTwoTensorAux','variable':'visc_xx_'+phase,'property':f'fracture_viscous_piola_{phase}','i':0,'j':0,'execute_on':"'INITIAL TIMESTEP_END'"}
        post['mass_'+phase]={'type':'ADElementIntegralMaterialProperty','mat_prop':f'fracture_{kind}_reference_mass'}
        post['heat_'+phase]={'type':'ADElementIntegralMaterialProperty','mat_prop':'reference_heat_'+phase}
        post['visc_xx_'+phase]={'type':'ElementAverageValue','variable':'visc_xx_'+phase}
    post['entropy_spread']={'type':'ReferenceEGEntropySpread','saturation':'sg','saturation_enrichment':'saturation_cell','execute_on':"'INITIAL TIMESTEP_END'",'force_preaux':'true'}
    userobjects['jumps']={'type':'ReferenceEGFluxJumpIndicator','saturation':'sg','saturation_enrichment':'saturation_cell','negative_mass_flux':'fracture_mass_gradient_g','density':'fracture_intrinsic_density_g','porosity':'eg_porosity','wave_speed':'eg_g_speed','execute_on':"'INITIAL TIMESTEP_END'",'force_preaux':'true'}
    aux['entropy_viscosity']={'family':'MONOMIAL','order':'CONSTANT'}
    auxkernels['entropy_viscosity']={'type':'ReferenceEGEntropyViscosityAux','variable':'entropy_viscosity','saturation':'sg','saturation_enrichment':'saturation_cell','negative_mass_flux':'fracture_mass_gradient_g','density':'fracture_intrinsic_density_g','porosity':'eg_porosity','reference_mass':'fracture_gas_reference_mass','wave_speed':'eg_g_speed','entropy_spread':'entropy_spread','flux_jump_indicator':'jumps','execute_on':"'INITIAL TIMESTEP_END'"}
    for row,cell in [('pw','pressure_cell'),('sg','saturation_cell')]:
        kernels[row+'_entropy']={'type':'ADEGEntropyDiffusion','variable':row,'saturation':'sg','viscosity':'entropy_viscosity','density':'fracture_intrinsic_density_g'}
        for variable in (row,cell):faces[variable+'_entropy']={'type':'ADEGEntropyDiffusionFace','variable':variable,'saturation':'sg','saturation_enrichment':'saturation_cell','viscosity':'entropy_viscosity','density':'fracture_intrinsic_density_g'}
    if condensed:
        bcs.pop('vsx');bcs.pop('vsy')
    for name in ('pressure','saturation'):
        cell=name+'_cell';gauge=name+'_gauge'
        kernels[gauge]={'type':'ScalarLagrangeMultiplier','variable':cell,'lambda':gauge}
        post['integral_'+cell]={'type':'ElementIntegralVariablePostprocessor','variable':cell,'execute_on':"'INITIAL LINEAR TIMESTEP_END'"}
        constraints[gauge]={'type':'AverageValueConstraint','variable':gauge,'pp_name':'integral_'+cell,'value':0}
    for name,prop in (('pressure','fracture_pressure_w'),('J','fracture_J'),('energy','fracture_reference_energy'),('solid_Pxx','fracture_P00'),('solid_mass','fracture_solid_reference_mass')):
        post[name]={'type':'ADElementAverageMaterialProperty','mat_prop':prop}
    post['saturation']={'type':'ElementAverageValue','variable':'sg'}
    for params in post.values():params.setdefault('execute_on',"'INITIAL TIMESTEP_END'")
    text='[Mesh]\n  type = GeneratedMesh\n  dim = 2\n  nx = 2\n  ny = 2\n  elem_type = QUAD9\n[]\n'
    for title,entries in (('Variables',variables),('AuxVariables',aux),('Functions',functions),('ICs',initials),('Materials',materials),('AuxKernels',auxkernels),('UserObjects',userobjects),('Kernels',kernels),('DGKernels',faces),('ScalarKernels',constraints),('BCs',bcs),('Postprocessors',post)):
        text+=section(title,[block(name,values) for name,values in entries.items()])
    text+='''[Executioner]
  type = Transient
  solve_type = NEWTON
  scheme = implicit-euler
  dt = .1
  end_time = .3
  nl_abs_tol = 1e-11
  nl_rel_tol = 1e-9
  nl_max_its = 12
  petsc_options_iname = '-ksp_type -pc_type -pc_factor_mat_solver_type'
  petsc_options_value = 'preonly lu mumps'
  [Quadrature]
    order = FIFTH
  []
[]
[Outputs]
  csv = true
  exodus = true
[]
'''
    if jacobian:text=text.replace('  nl_max_its = 12','  nl_max_its = 12\n  petsc_options = \'-snes_test_jacobian\'')
    path.write_text(text)


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--name',required=True);parser.add_argument('--fracture-problem',action='store_true');parser.add_argument('--jacobian',action='store_true');parser.add_argument('--relative-flux',action='store_true');parser.add_argument('--condense-solid-velocity',action='store_true');parser.add_argument('--app',default='moose_app/four_phase_fracture-opt');args=parser.parse_args()
    name=args.name
    path=Path('.agent-runtime/reference-model')/(name+'.i')
    out=Path('validation/evidence/reference-model')/(name+'.json')
    base=Path('build/reference-model')/name
    assert not path.exists() and not out.exists() and not base.with_suffix('.csv').exists()
    make(path,args.jacobian,args.relative_flux,args.condense_solid_velocity)
    if args.fracture_problem:
        path.write_text("[Problem]\n  type = FractureProblem\n[]\n"+path.read_text())
    log=path.with_suffix('.log')
    library=Path(args.app).resolve().parent/'lib/libfour_phase_fracture-opt.so.0'
    library_before=hashlib.sha256(library.read_bytes()).hexdigest()
    with log.open('w') as output:
        result=subprocess.run([args.app,'--n-threads=1','-i',str(path),'Outputs/file_base='+str(base)],env=dict(os.environ,LD_PRELOAD=str(library.resolve())),stdout=output,stderr=subprocess.STDOUT)
    if result.returncode:raise RuntimeError(str(log))
    rows=list(csv.DictReader(base.with_suffix('.csv').open()));data=reference_data();F0=np.diag([.99,.98,1.]);d=.35
    target=evaluate(F0,d,np.zeros(3),.3,.25,data)['masses'];previous=np.array([.3,.25]);records=[]
    def equilibrate(F,guess):
        solution=root(lambda state:evaluate(F,d,np.zeros(3),*state,data)['masses']-target,guess,tol=1e-11)
        assert solution.success or np.max(abs(solution.fun))<1e-11,solution
        return solution.x
    for row in rows:
        t=float(row['time']);F=F0.copy();F[0,0]-=.01*t
        state=equilibrate(F,previous);previous=state
        pressure_error=abs(float(row['pressure'])-state[0]);saturation_error=abs(float(row['saturation'])-state[1])
        assert pressure_error<1e-8 and saturation_error<1e-8,(t,pressure_error,saturation_error)
        assert abs(float(row['solid_mass'])-data.phi0[0]*data.rho0[0])<1e-14
        mass_defect=max(abs(float(row['mass_'+phase])-target[i]) for i,phase in enumerate(('g','w')))
        assert mass_defect<1e-10,mass_defect
        delta=np.zeros((3,3));delta[0,0]=1e-6
        plus=equilibrate(F+delta,state);minus=equilibrate(F-delta,state)
        slope=(evaluate(F+delta,d,np.zeros(3),*plus,data)['energy']-evaluate(F-delta,d,np.zeros(3),*minus,data)['energy'])/2e-6
        heat=float(row['heat_g'])+float(row['heat_w']);visc=float(row['visc_xx_g'])+float(row['visc_xx_w'])
        work=(-.01)*(float(row['solid_Pxx'])+visc)
        if args.condense_solid_velocity and t==0:
            work=0.;defect=abs(heat)
        else:defect=abs(work-(-.01*slope)-heat)
        assert defect<2e-9,(t,defect,heat,work,slope,row)
        records.append({'time':t,'pressure_error':pressure_error,'saturation_error':saturation_error,'phase_mass_defect':mass_defect,'reference_viscous_heating':heat,'mechanical_power':work,'energy_power_defect':defect})
    message=log.read_text();jac=[float(v) for v in re.findall(r'\|\|J - Jfd\|\|_F/\|\|J\|\|_F\s*=\s*([0-9.eE+-]+)',message)]
    if args.jacobian:assert jac and max(jac)<3e-6,jac
    receipt={'scope':'fully coupled one-solid capillary gas-water compression box with prescribed fixed damage and parent EG/entropy viscosity','skeleton_velocity':'eliminated' if args.condense_solid_velocity else 'independent','fluid_primary':'relative_volume_flux' if args.relative_flux else 'intrinsic_velocity','cases':records,'coupled_Jacobian_relative_defects':jac,
        'input_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'library_sha256':hashlib.sha256((Path(args.app).resolve().parent/'lib/libfour_phase_fracture-opt.so.0').read_bytes()).hexdigest()}
    assert library_before==hashlib.sha256(library.read_bytes()).hexdigest()
    paths=[Path(__file__),path,log,base.with_suffix('.csv'),base.with_suffix('.e'),library,Path(args.app).resolve(),Path(__file__).with_name('model.py'),Path(__file__).with_name('generate_one_solid_probe.py'),Path('moose_app/src/materials/ADReferenceDamageEnergy.C')]
    if args.fracture_problem:
        receipt['conforming_reference_faces'] = True
        paths += [Path('moose_app/src/problems/FractureProblem.C'),Path('moose_app/include/problems/FractureProblem.h')]
    receipt['bindings']={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
    receipt['solid_reference_mass_fixed']=True
    receipt['spatial_capillary_front_or_propagation_verified']=False
    out.write_text(json.dumps(receipt,indent=2)+'\n')
    print('Passed coupled mechanics, both fluid masses, intrinsic viscous aggregate work and independent 0D reference.')

if __name__=='__main__':main()
