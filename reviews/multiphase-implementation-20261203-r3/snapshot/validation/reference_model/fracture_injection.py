"""Fresh fully coupled sealed fracture with the sole constituent model and EG p/S."""
from pathlib import Path
import argparse,csv,hashlib,json,subprocess
from input_file import block,section


def generate(path,cells=8,gas=.1,matched=False,dt=.01,end=.06,rate=.01,freeze=False):
    mobile=gas>0;phases=('g','w') if mobile else ('w',);prefix='q' if matched else 'v'
    variables={name:{'order':'SECOND'} for name in ('ux','uy','vsx','vsy')}
    variables.update({prefix+f+a:{'order':'SECOND'} for f in phases for a in ('x','y')})
    variables.update({'pw':{},'pressure_cell':{'family':'MONOMIAL','order':'CONSTANT'},'pressure_gauge':{'family':'SCALAR','order':'FIRST'}})
    aux={'bounds_dummy':{}}
    if mobile:variables.update({'sg':{'initial_condition':gas},'saturation_cell':{'family':'MONOMIAL','order':'CONSTANT'},'saturation_gauge':{'family':'SCALAR','order':'FIRST'}})
    else:aux['sg']={}
    (aux if freeze else variables)['d']={}
    mesh={'domain':{'type':'GeneratedMeshGenerator','dim':2,'nx':cells,'ny':cells,'xmax':6,'ymax':6,'elem_type':'QUAD9'},
        'starter':{'type':'BoundingBoxNodeSetGenerator','input':'domain','new_boundary':'starter','bottom_left':"'2 2.99999999 0'",'top_right':"'4 3.00000001 0'"}}
    functions={'starter':{'type':'ParsedFunction','expression':"'exp(-sqrt(max(abs(x-3)-1,0)^2+(y-3)^2)/.5)'"},
        'source':{'type':'ParsedFunction','expression':f"'if(t>{dt+1e-10},{rate},0)'"}}
    materials={'active':{'type':'ADReferenceDamageEnergy','displacements':"'ux uy'",'damage':'d','pressure_w':'pw','pressure_enrichment':'pressure_cell','gas_saturation':'sg',
        'G':"'.3 .3'",'K':"'.6 .6'",'K_s':"'3 3'",'reference_fraction':"'.4 .4'",'reference_density':"'1 1 1 1'",'fluid_bulk':"'1 10'" if mobile else "'0 0'",'toughness':"'.0025 .0025'",'length':"'.5 .5'",'degradation_shape':"'1.01 1.01'"}}
    if mobile:materials['active']['saturation_enrichment']='saturation_cell'
    kernels={};faces={};bcs={};post={};scalar={};bounds={}
    for i,(u,v) in enumerate((('ux','vsx'),('uy','vsy'))):
        kernels['kinematics_'+u]={'type':'ADFractureSolidKinematics','variable':u,'solid_velocity':v}
        kernels['aggregate_'+v]={'type':'ADFractureMixtureMomentum','variable':v,'component':i,'include_inertia':'false','fluid_phases':"'"+' '.join(phases)+"'"}
    if not freeze:
        kernels['damage']={'type':'ADFractureWeakBalance','variable':'d','local':'fracture_damage_force','gradient':'fracture_microstress','rate_coefficient':.001,'rate_weight':'fracture_J'}
        bounds={'lower':{'type':'VariableOldValueBounds','variable':'bounds_dummy','bounded_variable':'d','bound_type':'lower'},'upper':{'type':'ConstantBounds','variable':'bounds_dummy','bounded_variable':'d','bound_type':'upper','bound_value':1}}
        bcs['starter']={'type':'DirichletBC','variable':'d','boundary':'starter','value':1}
    for name in ('ux','uy','vsx','vsy',*(prefix+f+a for f in phases for a in ('x','y'))):
        bcs[name]={'type':'DirichletBC','variable':name,'boundary':"'left right top bottom'",'value':0}
    for phase in phases:
        kind='gas' if phase=='g' else 'water'
        materials['flow_'+phase]={'type':'ADFractureFluidBalance','phase':phase,'velocity':f"'{prefix+phase}x {prefix+phase}y'",'solid_velocity':"'vsx vsy'",'damage':'d','mass_property':f'fracture_{kind}_reference_mass','fraction_property':f'fracture_{kind}_fraction','fraction_gradient_property':f'fracture_{kind}_fraction_gradient','pressure_property':f'fracture_pressure_{phase}',
            'viscosity':.05 if phase=='g' else .2,'permeability':1e-5,'relative_volume_flux_form':str(matched).lower(),'include_inertia':'false'}
        if matched:materials['flow_'+phase].update({'brinkman_shear':'wilson_landis_flux_gradient','minimum_open_stretch':1.02,'smooth_viscosity_scaling':'true','wilson_landis_drag_exponent':4})
        for i,axis in enumerate(('x','y')):
            var=prefix+phase+axis
            kernels[var]={'type':'ADFractureWeakBalance','variable':var,'local':f'fracture_momentum_local_{phase}_{i}','gradient':f'fracture_momentum_gradient_{phase}_{i}'}
            if not matched:faces['pressure_'+var]={'type':'ADFracturePressureFractionFace','variable':var,'component':i,'pressure':f'fracture_pressure_{phase}','fraction':f'fracture_{kind}_fraction'}
        for row in ('pw','sg') if phase=='g' else ('pw',):
            enrichment='pressure_cell' if row=='pw' else 'saturation_cell'
            for variable in (row,enrichment):kernels[variable+'_'+phase]={'type':'ADFractureWeakBalance','variable':variable,'local':f'fracture_{kind}_mass_rate'}
            kernels['flux_'+row+'_'+phase]={'type':'ADFractureWeakBalance','variable':row,'gradient':f'fracture_mass_gradient_{phase}'}
            faces['mass_'+row+'_'+phase]={'type':'ADFractureEnrichmentFlux','variable':enrichment,'negative_volume_flux':f'fracture_volume_gradient_{phase}','density':f'fracture_intrinsic_density_{phase}'}
        post['mass_'+phase]={'type':'ADElementIntegralMaterialProperty','mat_prop':f'fracture_{kind}_reference_mass'}
    for label in ('pressure','saturation') if mobile else ('pressure',):
        enrichment=label+'_cell';gauge=label+'_gauge'
        kernels[gauge]={'type':'ScalarLagrangeMultiplier','variable':enrichment,'lambda':gauge}
        post['integral_'+enrichment]={'type':'ElementIntegralVariablePostprocessor','variable':enrichment,'execute_on':"'INITIAL LINEAR TIMESTEP_END'"}
        scalar[gauge]={'type':'AverageValueConstraint','variable':gauge,'pp_name':'integral_'+enrichment,'value':0}
    for name,prop in (('pressure','fracture_pressure_w'),('gas_fraction','fracture_gas_fraction'),('energy','fracture_reference_energy')):
        post[name]={'type':'ADElementAverageMaterialProperty','mat_prop':prop}
    for name,var,point in (('opening_lip','uy',"'3 3.5 0'"),('tip_damage','d',"'4.5 3 0'")):
        post[name]={'type':'PointValue','variable':var,'point':point}
    for params in post.values():params.setdefault('execute_on',"'INITIAL TIMESTEP_END'")
    source={row:{'type':'FunctionDiracSource','variable':row,'point':"'3 3 0'",'function':'source'} for row in ('pw','pressure_cell')}
    text=''
    for title,entries in (('Mesh',mesh),('Variables',variables),('AuxVariables',aux),('Functions',functions),('ICs',{'damage':{'type':'FunctionIC','variable':'d','function':'starter'}}),('Materials',materials),('Kernels',kernels),('DGKernels',faces),('ScalarKernels',scalar),('DiracKernels',source),('BCs',bcs),('Bounds',bounds),('Postprocessors',post)):
        if entries:text+=section(title,[block(k,v) for k,v in entries.items()])
    if mobile:text+=section('Dampers',[block('saturation',{'type':'FracturePositivityDamper','positive_variables':"''",'saturation':'sg','saturation_enrichment':'saturation_cell'})])
    text+=f'''[Executioner]
  type = Transient
  scheme = implicit-euler
  solve_type = NEWTON
  dt = {dt}
  dtmin = {dt/128}
  end_time = {end}
  nl_abs_tol = 1e-10
  nl_rel_tol = 1e-8
  nl_max_its = 30
  petsc_options_iname = '-snes_type -ksp_type -pc_type -pc_factor_mat_solver_type'
  petsc_options_value = '{"newtonls" if freeze else "vinewtonrsls"} preonly lu mumps'
[]
[Outputs]
  csv = true
  exodus = true
[]
'''
    path.write_text(text)


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--cells',type=int,default=8);parser.add_argument('--gas',type=float,default=.1);parser.add_argument('--matched',action='store_true');parser.add_argument('--freeze',action='store_true');parser.add_argument('--end',type=float,default=.06);parser.add_argument('--name',default='fracture-injection-smoke');args=parser.parse_args()
    runtime=Path('.agent-runtime/reference-model');output=Path('build/reference-model');path=runtime/(args.name+'.i');base=output/args.name
    generate(path,cells=args.cells,gas=args.gas,matched=args.matched,end=args.end,freeze=args.freeze)
    with (runtime/(args.name+'.log')).open('w') as log:result=subprocess.run(['moose_app/four_phase_fracture-opt','--n-threads=1','-i',str(path),'Outputs/file_base='+str(base)],stdout=log,stderr=subprocess.STDOUT)
    rows=list(csv.DictReader(Path(str(base)+'.csv').open())) if Path(str(base)+'.csv').exists() else []
    receipt={'scope':'preliminary sealed clamped fracture with source injection; not a matched Wilson–Landis infinite-domain benchmark','parameters':vars(args),'exit_code':result.returncode,'history':rows,'input_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'library_sha256':hashlib.sha256(Path('moose_app/lib/libfour_phase_fracture-opt.so.0').read_bytes()).hexdigest()}
    Path('validation/evidence/reference-model/'+args.name+'.json').write_text(json.dumps(receipt,indent=2)+'\n')
    if result.returncode:raise RuntimeError(str(runtime/(args.name+'.log')))
    print('Completed fresh coupled fracture injection:',args.name)

if __name__=='__main__':main()
