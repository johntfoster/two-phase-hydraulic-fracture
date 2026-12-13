"""Fresh one-solid sealed fracture with intrinsic flow and centered conservative EG p/S."""
from pathlib import Path
import argparse,csv,hashlib,json,subprocess
from input_file import block,section


def generate(path,cells=8,gas=.1,matched=False,dt=.01,end=.06,rate=.01,freeze=False,water_bulk=10.,gas_source_fraction=0.,capillary_curvature=0.,condensed=False,limited_newton=False,well_half_width=0.,point_trace='arithmetic',source_start_time=None,gas_viscosity=.05,water_viscosity=.2,components=None):
    if dt<=0:raise ValueError('Positive time step required')
    if gas_viscosity<=0 or water_viscosity<=0:raise ValueError('Positive fixed phase viscosities required')
    source_start=dt if source_start_time is None else source_start_time
    if source_start<0 or abs(source_start/dt-round(source_start/dt))>1e-10:
        raise ValueError('Align the physical source switch time with the initial time grid')
    if point_trace not in ('arithmetic','legacy_single_owner'):raise ValueError(point_trace)
    if well_half_width:
        if not 0<well_half_width<3:
            raise ValueError('Finite well half-width must lie inside the reference domain')
        if abs(well_half_width/(6/cells)-round(well_half_width/(6/cells)))>1e-10:
            raise ValueError('Align the compact source support with cell faces for exact quadrature normalization')
    if matched and gas>0:
        raise ValueError('The named legacy coupled benchmark currently uses one active fluid; gas fracture runs use intrinsic Newtonian shear.')
    mobile=gas>0;phases=('g','w') if mobile else ('w',);prefix='q' if matched else 'v'
    variables={name:{'order':'SECOND'} for name in ('ux','uy','vsx','vsy')}
    variables.update({prefix+f+a:{'order':'SECOND'} for f in phases for a in ('x','y')})
    variables.update({'pw':{},'pressure_cell':{'family':'MONOMIAL','order':'CONSTANT'},'pressure_gauge':{'family':'SCALAR','order':'FIRST'}})
    if condensed:
        variables.pop('vsx');variables.pop('vsy')
    aux={'bounds_dummy':{}}
    if mobile:variables.update({'sg':{'initial_condition':gas},'saturation_cell':{'family':'MONOMIAL','order':'CONSTANT'},'saturation_gauge':{'family':'SCALAR','order':'FIRST'}})
    else:aux['sg']={}
    (aux if freeze else variables)['d']={}
    mesh={'domain':{'type':'GeneratedMeshGenerator','dim':2,'nx':cells,'ny':cells,'xmax':6,'ymax':6,'elem_type':'QUAD9'},
        'starter':{'type':'BoundingBoxNodeSetGenerator','input':'domain','new_boundary':'starter','bottom_left':"'2 2.99999999 0'",'top_right':"'4 3.00000001 0'"}}
    functions={'starter':{'type':'ParsedFunction','expression':"'exp(-sqrt(max(abs(x-3)-1,0)^2+(y-3)^2)/.5)'"},
        'water_source':{'type':'ParsedFunction','expression':f"'if(t>{source_start+1e-10},{rate*(1-gas_source_fraction)},0)'"},'gas_source':{'type':'ParsedFunction','expression':f"'if(t>{source_start+1e-10},{rate*gas_source_fraction},0)'"}}
    materials={'active':{'type':'ADReferenceDamageEnergy','displacements':"'ux uy'",'damage':'d','pressure_w':'pw','pressure_enrichment':'pressure_cell','gas_saturation':'sg',
        'G':'.3','K':'.6','K_s':'3','reference_fraction':'.8','reference_density':"'1 1 1'",'fluid_bulk':f"'1 {water_bulk}'",'toughness':'.0025','length':'.5','degradation_shape':'1.01','capillary_curvature':capillary_curvature}}
    if mobile:materials['active']['saturation_enrichment']='saturation_cell'
    kernels={};faces={};bcs={};post={};scalar={};bounds={};auxkernels={};userobjects={}
    for i,(u,v) in enumerate((('ux','vsx'),('uy','vsy'))):
        if not condensed:kernels['kinematics_'+u]={'type':'ADFractureSolidKinematics','variable':u,'solid_velocity':v}
        kernels['aggregate_'+v]={'type':'ADFractureMixtureMomentum','variable':u if condensed else v,'component':i,'include_inertia':'false','fluid_phases':"'"+' '.join(phases)+"'"}
    if not freeze:
        kernels['damage']={'type':'ADFractureWeakBalance','variable':'d','local':'fracture_damage_force','gradient':'fracture_microstress','rate_coefficient':.001,'rate_weight':'fracture_J'}
        bounds={'lower':{'type':'VariableOldValueBounds','variable':'bounds_dummy','bounded_variable':'d','bound_type':'lower'},'upper':{'type':'ConstantBounds','variable':'bounds_dummy','bounded_variable':'d','bound_type':'upper','bound_value':1}}
        bcs['starter']={'type':'DirichletBC','variable':'d','boundary':'starter','value':1}
    for name in ('ux','uy','vsx','vsy',*(prefix+f+a for f in phases for a in ('x','y'))):
        if name not in variables:continue
        bcs[name]={'type':'DirichletBC','variable':name,'boundary':"'left right top bottom'",'value':0}
    for phase in phases:
        kind='gas' if phase=='g' else 'water'
        materials['flow_'+phase]={'type':'ADFractureFluidBalance','phase':phase,'velocity':f"'{prefix+phase}x {prefix+phase}y'",'solid_velocity':"'ux uy'" if condensed else "'vsx vsy'",'damage':'d','mass_property':f'fracture_{kind}_reference_mass','fraction_property':f'fracture_{kind}_fraction','fraction_gradient_property':f'fracture_{kind}_fraction_gradient','pressure_property':f'fracture_pressure_{phase}',
            'viscosity':gas_viscosity if phase=='g' else water_viscosity,'permeability':1e-5,'relative_volume_flux_form':str(matched).lower(),'include_inertia':'false'}
        if condensed:materials['flow_'+phase]['solid_velocity_from_displacement']='true'
        materials['relative_k_'+phase]={'type':'ADParsedMaterial','property_name':'relative_k_'+phase,
            'material_property_names':"'fracture_gas_fraction fracture_water_fraction'",
            'expression':f"'(fracture_{kind}_fraction/(fracture_gas_fraction+fracture_water_fraction))^2+1e-4'"}
        materials['flow_'+phase]['relative_permeability']='relative_k_'+phase
        if matched:materials['flow_'+phase].update({'brinkman_shear':'wilson_landis_flux_gradient','minimum_open_stretch':1.02,'smooth_viscosity_scaling':'true','wilson_landis_drag_exponent':4})
        for i,axis in enumerate(('x','y')):
            var=prefix+phase+axis
            kernels[var]={'type':'ADFractureWeakBalance','variable':var,'local':f'fracture_momentum_local_{phase}_{i}','gradient':f'fracture_momentum_gradient_{phase}_{i}'}
            if not matched:faces['pressure_'+var]={'type':'ADFracturePressureFractionFace','variable':var,'component':i,'pressure':f'fracture_pressure_{phase}','fraction':f'fracture_{kind}_fraction'}
        for row in ('pw','sg') if phase=='g' else ('pw',):
            enrichment='pressure_cell' if row=='pw' else 'saturation_cell'
            for variable in (row,enrichment):kernels[variable+'_'+phase]={'type':'ADFractureWeakBalance','variable':variable,'local':f'fracture_{kind}_mass_rate'}
            kernels['flux_'+row+'_'+phase]={'type':'ADFractureWeakBalance','variable':row,'gradient':f'fracture_mass_gradient_{phase}'}
            faces['mass_'+row+'_'+phase]={'type':'ADEGPhaseMassFlux','variable':enrichment,'negative_mass_flux':f'fracture_mass_gradient_{phase}','pressure':'fracture_pressure_'+phase,'mobility':'eg_'+phase+'_mobility'}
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
    source={}
    if not 0<=gas_source_fraction<=1:raise ValueError('Gas source fraction must be between zero and one')
    if gas_source_fraction and not mobile:raise ValueError('Gas injection requires a fixed active gas phase')
    materials['eg_porosity']={'type':'ADParsedMaterial','property_name':'eg_porosity',
        'material_property_names':"'fracture_gas_fraction fracture_water_fraction'",'expression':"'fracture_gas_fraction+fracture_water_fraction'"}
    for phase in phases:
        kind='gas' if phase=='g' else 'water'
        materials['eg_sensitivity_'+phase]={'type':'ADParsedMaterial','property_name':'eg_sensitivity_'+phase,
            'material_property_names':f"'fracture_{kind}_fraction eg_porosity relative_k_{phase}'",
            'expression':f"'2*fracture_{kind}_fraction/(eg_porosity*relative_k_{phase})'"}
        materials['eg_transport_'+phase]={'type':'ReferenceEGBrinkmanTransport','prefix':'eg_'+phase,
            'density':'fracture_intrinsic_density_'+phase,'porosity':'eg_porosity','phase_fraction':f'fracture_{kind}_fraction',
            'relative_permeability':'relative_k_'+phase,'log_mobility_sensitivity':'eg_sensitivity_'+phase,
            'negative_volume_flux':'fracture_volume_gradient_'+phase,'viscosity':gas_viscosity if phase=='g' else water_viscosity,'permeability':1e-5}
        if matched:
            materials['eg_transport_'+phase]={'type':'ReferenceEGLegacyFluxTransport','prefix':'eg_'+phase,
                'density':'fracture_intrinsic_density_'+phase,'porosity':'eg_porosity','negative_volume_flux':'fracture_volume_gradient_'+phase,
                'drag_coefficient':'fracture_flow_drag_coefficient_'+phase,'shear_coefficient':'fracture_flow_shear_coefficient_'+phase,
                'log_mobility_sensitivity':'eg_sensitivity_'+phase}
        rows=('pw','pressure_cell','sg','saturation_cell') if phase=='g' else ('pw','pressure_cell')
        if well_half_width:
            r=well_half_width
            density=f'if(abs(x-3)<{r} & abs(y-3)<{r},{225/(256*r*r):.17g}*(1-((x-3)/{r})^2)^2*(1-((y-3)/{r})^2)^2,0)'
            share=gas_source_fraction if phase=='g' else 1-gas_source_fraction
            functions[kind+'_source']['expression']=f"'if(t>{source_start+1e-10},{rate*share}*({density}),0)'"
            materials['source_'+phase]={'type':'ADGenericFunctionMaterial','prop_names':'reference_mass_source_'+phase,'prop_values':kind+'_source'}
            for row in rows:
                kernels['source_'+row+'_'+phase]={'type':'ADBodyForce','variable':row,'function':kind+'_source'}
        else:
            userobjects['source_'+phase]={'type':'ReferenceEGPointMassSource','point':"'3 3 0'",'function':kind+'_source'}
            if point_trace!='arithmetic':userobjects['source_'+phase]['point_trace']=point_trace
            for row in rows:
                source[row+'_'+phase]={'type':'ReferenceEGPointMassInjection','variable':row,'source':'source_'+phase}
        for name,prop in ((kind+'_mass_cell',f'fracture_{kind}_reference_mass'),(kind+'_fraction_cell',f'fracture_{kind}_fraction')):
            aux[name]={'family':'MONOMIAL','order':'CONSTANT'}
            auxkernels[name]={'type':'ADMaterialRealAux','variable':name,'property':prop,'execute_on':"'INITIAL TIMESTEP_END'"}
    if mobile:
        post['entropy_spread']={'type':'ReferenceEGEntropySpread','saturation':'sg','saturation_enrichment':'saturation_cell',
            'execute_on':"'INITIAL TIMESTEP_END'",'force_preaux':'true'}
        userobjects['entropy_jumps']={'type':'ReferenceEGFluxJumpIndicator','saturation':'sg','saturation_enrichment':'saturation_cell',
            'negative_mass_flux':'fracture_mass_gradient_g','density':'fracture_intrinsic_density_g','porosity':'eg_porosity',
            'wave_speed':'eg_g_speed','execute_on':"'INITIAL TIMESTEP_END'",'force_preaux':'true'}
        sensor={'type':'ReferenceEGEntropyViscosityAux','saturation':'sg','saturation_enrichment':'saturation_cell',
            'negative_mass_flux':'fracture_mass_gradient_g','density':'fracture_intrinsic_density_g','porosity':'eg_porosity',
            'reference_mass':'fracture_gas_reference_mass','wave_speed':'eg_g_speed','entropy_spread':'entropy_spread',
            'flux_jump_indicator':'entropy_jumps','point_mass_sources':'source_g','execute_on':"'INITIAL TIMESTEP_END'"}
        if well_half_width:
            sensor.pop('point_mass_sources')
            sensor['reference_mass_source']='reference_mass_source_g'
        for name,quantity in (('entropy_viscosity','viscosity'),('entropy_residual','residual'),('linear_viscosity','linear_viscosity'),('transport_speed','wave_speed')):
            aux[name]={'family':'MONOMIAL','order':'CONSTANT'}
            auxkernels[name]=dict(sensor,variable=name,quantity=quantity)
        for row,enrichment in (('pw','pressure_cell'),('sg','saturation_cell')):
            kernels[row+'_entropy']={'type':'ADEGEntropyDiffusion','variable':row,'saturation':'sg','viscosity':'entropy_viscosity','density':'fracture_intrinsic_density_g'}
            for variable in (row,enrichment):
                faces[variable+'_entropy']={'type':'ADEGEntropyDiffusionFace','variable':variable,'saturation':'sg','saturation_enrichment':'saturation_cell',
                    'viscosity':'entropy_viscosity','density':'fracture_intrinsic_density_g'}

    if components is not None:
        components.update(dict(Mesh=mesh,Variables=variables,AuxVariables=aux,Functions=functions,
            ICs={'damage':{'type':'FunctionIC','variable':'d','function':'starter'}},Materials=materials,
            AuxKernels=auxkernels,UserObjects=userobjects,Kernels=kernels,DGKernels=faces,
            ScalarKernels=scalar,DiracKernels=source,BCs=bcs,Bounds=bounds,Postprocessors=post))
    text='[Problem]\n  type = FractureProblem\n[]\n' if mobile or limited_newton else ''
    for title,entries in (('Mesh',mesh),('Variables',variables),('AuxVariables',aux),('Functions',functions),('ICs',{'damage':{'type':'FunctionIC','variable':'d','function':'starter'}}),('Materials',materials),('AuxKernels',auxkernels),('UserObjects',userobjects),('Kernels',kernels),('DGKernels',faces),('ScalarKernels',scalar),('DiracKernels',source),('BCs',bcs),('Bounds',bounds),('Postprocessors',post)):
        if entries:text+=section(title,[block(k,v) for k,v in entries.items()])
    dampers={}
    if mobile:dampers['saturation']={'type':'FracturePositivityDamper','positive_variables':"''",'saturation':'sg','saturation_enrichment':'saturation_cell'}
    if limited_newton:
        for name,increment in [('ux',.002),('uy',.002),('pw',.002)]+([] if freeze else [('d',.05)]):
            dampers['increment_'+name]={'type':'MaxIncrement','variable':name,'max_increment':increment}
    if dampers:text+=section('Dampers',[block(k,v) for k,v in dampers.items()])
    text+=f'''[Executioner]
  type = Transient
  scheme = implicit-euler
  solve_type = NEWTON
  dt = {dt}
  dtmin = {dt/128}
  end_time = {end}
  nl_abs_tol = 1e-10
  nl_rel_tol = 1e-8
  nl_max_its = {60 if limited_newton else 30}
  [Quadrature]
    order = FIFTH
  []
  petsc_options_iname = '-snes_type -ksp_type -pc_type -pc_factor_mat_solver_type'
  petsc_options_value = '{"newtonls" if freeze else "vinewtonrsls"} preonly lu mumps'
[]
[Outputs]
  csv = true
  exodus = true
[]
'''
    path.write_text(text)
    return dict(G=.3,K=.6,K_s=3.,reference_solid_fraction=.8,reference_density=[1.,1.,1.],toughness=.0025,length=.5,degradation_shape=1.01,gas_viscosity=gas_viscosity,water_viscosity=water_viscosity,permeability=1e-5)


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--cells',type=int,default=8);parser.add_argument('--gas',type=float,default=.1);parser.add_argument('--matched',action='store_true');parser.add_argument('--freeze',action='store_true');parser.add_argument('--end',type=float,default=.06);parser.add_argument('--dt',type=float,default=.01);parser.add_argument('--rate',type=float,default=.01);parser.add_argument('--water-bulk',type=float,default=10.);parser.add_argument('--name',default='fracture-injection-smoke');parser.add_argument('--app',default='moose_app/four_phase_fracture-opt');parser.add_argument('--gas-source-fraction',type=float,default=0);parser.add_argument('--capillary-curvature',type=float,default=0);parser.add_argument('--condense-solid-velocity',action='store_true');parser.add_argument('--limited-newton',action='store_true');parser.add_argument('--well-half-width',type=float,default=0.);parser.add_argument('--point-trace',choices=['arithmetic','legacy_single_owner'],default='arithmetic');parser.add_argument('--source-start-time',type=float);parser.add_argument('--gas-viscosity',type=float,default=.05);parser.add_argument('--water-viscosity',type=float,default=.2);args=parser.parse_args()
    runtime=Path('.agent-runtime/reference-model');output=Path('build/reference-model');path=runtime/(args.name+'.i');base=output/args.name
    receipt_path=Path('validation/evidence/reference-model')/(args.name+'.json')
    assert not path.exists() and not receipt_path.exists() and not Path(str(base)+'.e').exists(), 'Use a fresh case name.'
    material=generate(path,cells=args.cells,gas=args.gas,matched=args.matched,end=args.end,freeze=args.freeze,dt=args.dt,rate=args.rate,water_bulk=args.water_bulk,gas_source_fraction=args.gas_source_fraction,capillary_curvature=args.capillary_curvature,condensed=args.condense_solid_velocity,limited_newton=args.limited_newton,well_half_width=args.well_half_width,point_trace=args.point_trace,source_start_time=args.source_start_time,gas_viscosity=args.gas_viscosity,water_viscosity=args.water_viscosity)
    with (runtime/(args.name+'.log')).open('w') as log:
        command=[args.app,'--n-threads=1','-i',str(path),'Outputs/file_base='+str(base)]
        worker=subprocess.Popen(command,stdout=log,stderr=subprocess.STDOUT)
        (runtime/(args.name+'-handle.json')).write_text(json.dumps(dict(pid=worker.pid,command=command),indent=2)+'\n')
        exit_code=worker.wait()
    rows=list(csv.DictReader(Path(str(base)+'.csv').open())) if Path(str(base)+'.csv').exists() else []
    parameters=dict(vars(args),material_interface='one_solid_s_g_w',material=material,viscosity_units='fixed_verification_units_not_a_validated_physical_opening_range');parameters['source_start_time']=args.dt if args.source_start_time is None else args.source_start_time
    receipt={'scope':'preliminary sealed clamped fracture with parent centered EG/entropy viscosity and explicitly selected intrinsic or named legacy flow pressure scale; not a matched Wilson–Landis infinite-domain benchmark','parameters':parameters,'exit_code':exit_code,'history':rows,'input_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'library_sha256':hashlib.sha256((Path(args.app).resolve().parent/'lib/libfour_phase_fracture-opt.so.0').read_bytes()).hexdigest()}
    receipt['bindings']={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in [Path(__file__),path,runtime/(args.name+'.log'),Path(str(base)+'.e')] if p.exists()}
    receipt_path.write_text(json.dumps(receipt,indent=2)+'\n')
    if exit_code:raise RuntimeError(str(runtime/(args.name+'.log')))
    print('Completed fresh coupled fracture injection:',args.name)

if __name__=='__main__':main()
