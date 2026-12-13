"""Single-fluid KGD quarter-domain inputs with the sole finite solid and parent EG mass flux."""
from pathlib import Path
import argparse,csv,hashlib,json,os,re,subprocess,sys,time
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from input_file import block,section
from integration_rule import rule
from pressurized_crack import exterior_widths


def parameters(regime='viscosity',spacing=.5,radius=100.,exponent=8,porosity=.001,biot=.01):
    E=.9375;nu=.25;Ep=E/(1-nu*nu);ell0=1.;Gc=E*ell0*.001**2
    sigma=np.sqrt(Ep*Gc/ell0);product=8e-9 if regime=='viscosity' else 8e-16
    Q=1.;viscosity=product*sigma*ell0**3/Q;KIc=np.sqrt(Ep*Gc)
    if not 0 < porosity < biot < 1:raise ValueError('Require 0 < porosity < intact Biot coefficient < 1')
    phi0=1-porosity;Ks=.625/(1-biot);storage=(biot-porosity)/Ks
    Ku=.625+biot**2/storage;nuu=(3*Ku-2*.375)/(2*(3*Ku+.375));Eu=9*Ku*.375/(3*Ku+.375)
    return dict(regime=regime,E=E,nu=nu,Eprime=Ep,G=.375,K=.625,Gc=Gc,ell0=ell0,ell_s=2.,
        printed_sqrt_toughness_ratio=.001,sigma0=sigma,KIc=KIc,initial_half_length=5.,reference_solid_fraction=phi0,
        K_s=Ks,intact_B=biot,calibration_margin=biot-porosity,reference_storage=storage,undrained_bulk=Ku,undrained_nu=nuu,undrained_Eprime=Eu/(1-nuu**2),water_bulk=0.,Q_full_per_unit_height=Q,viscosity=viscosity,permeability=1e-12,
        viscosity_rate_group=product,dimensionless_toughness=4*KIc/(3*np.pi**2*Ep**3*Q*viscosity)**.25,
        printed_dimensionless_toughness=.9714 if regime=='viscosity' else 54.63,
        cutoff_stretch=1+2*np.sqrt(Gc/(E*ell0)),darcy_exponent=exponent,spacing=spacing,radius=radius,
        boundary='finite quarter square, clamped outer displacement and zero normal flux; no circular infinite-domain DtN',
        material_interface='one_solid_s_g_w',fluid='incompressible water with gas fixed absent; one solid, positive mineral storage and recorded undrained moduli')


def generate(path,regime='viscosity',spacing=.5,radius=100.,exponent=8,dt=.002,end=.01,line_search='bt',porosity=.001,biot=.01,aperture_estimator='normal',refined_length=None,printed_trace=False,mumps_workspace_percent=None,quadrature_order=None,quadrature_type='GAUSS',recover_function_domain_errors=False,components=None):
    if aperture_estimator not in ('normal', 'corner'):raise ValueError(aperture_estimator)
    p=parameters(regime,spacing,radius,exponent,porosity,biot);a=p['initial_half_length'];band=spacing/2;ell=p['ell_s']
    if quadrature_order is not None or quadrature_type != 'GAUSS':
        count=len(rule(quadrature_order or 'FIFTH',quadrature_type)[0])
        p.update(quadrature_order=quadrature_order or 'FIFTH',quadrature_type=quadrature_type,quadrature_points_per_axis=count)
        if quadrature_type=='GAUSS':p['gauss_points_per_axis']=count
    extent=a+10 if refined_length is None else refined_length
    if not a < extent < radius:raise ValueError('Require initial crack length < refined extent < outer radius')
    if refined_length is not None:p['refined_crack_axis_extent']=extent
    dx=[a,extent-a,*exterior_widths(radius-extent,spacing)];dy=[band,4.,*exterior_widths(radius-band-4,spacing)]
    countsx=[round(a/spacing),round((extent-a)/spacing),*([1]*(len(dx)-2))];countsy=[1,round(4/spacing),*([1]*(len(dy)-2))]
    mesh={'domain':{'type':'CartesianMeshGenerator','dim':2,**{k:"'"+' '.join(map(str,v))+"'" for k,v in [('dx',dx),('dy',dy),('ix',countsx),('iy',countsy)]}},
        'quadratic':{'type':'ElementOrderConversionGenerator','input':'domain','conversion_type':'SECOND_ORDER'},
        'starter':{'type':'BoundingBoxNodeSetGenerator','input':'quadratic','new_boundary':'starter','bottom_left':"'-1e-8 -1e-8 0'",'top_right':f"'{a+1e-8} {band+1e-8} 0'"}}
    variables={u:{'order':'SECOND'} for u in ('ux','uy','qx','qy')};variables.update({'d':{},'pw':{},'pressure_cell':{'family':'MONOMIAL','order':'CONSTANT'},'pressure_gauge':{'family':'SCALAR','order':'FIRST'}})
    aux={'bounds_dummy':{},'water_mass_cell':{'family':'MONOMIAL','order':'CONSTANT'}}
    functions={'starter':{'type':'ParsedFunction','expression':f"'exp(-sqrt(max(x-{a},0)^2+max(y-{band},0)^2)/{ell})'"},'source':{'type':'ConstantFunction','value':p['Q_full_per_unit_height']/4}}
    materials={'active':{'type':'ADReferenceDamageEnergy','displacements':"'ux uy'",'damage':'d','pressure_w':'pw','pressure_enrichment':'pressure_cell',
        'G':'.375','K':'.625','K_s':str(p['K_s']),'reference_fraction':str(p['reference_solid_fraction']),'reference_density':"'1 1 1'",'fluid_bulk':"'0 0'",'toughness':str(p['Gc']/p['reference_solid_fraction']),'length':'2','degradation_shape':'1.01'},
        'stretch':{'type':'ADFractureNormalStretch','reference_normal':"'0 1 0'"},
        'flow':{'type':'ADFractureFluidBalance','phase':'w','velocity':"'qx qy'",'solid_velocity':"'ux uy'",'solid_velocity_from_displacement':'true','damage':'d',
            'mass_property':'fracture_water_reference_mass','fraction_property':'fracture_water_fraction','fraction_gradient_property':'fracture_water_fraction_gradient','pressure_property':'fracture_pressure_w',
            'viscosity':p['viscosity'],'permeability':p['permeability'],'relative_volume_flux_form':'true','include_inertia':'false','brinkman_shear':'wilson_landis_flux_gradient',
            'wilson_landis_drag_exponent':exponent,'minimum_open_stretch':p['cutoff_stretch'],'smooth_viscosity_scaling':'true','apparent_viscosity_stretch':'fracture_apparent_viscosity_stretch'},
        'sensitivity':{'type':'ADGenericConstantMaterial','prop_names':'log_sensitivity','prop_values':0},
        'transport':{'type':'ReferenceEGLegacyFluxTransport','prefix':'eg_w','density':'fracture_intrinsic_density_w','porosity':'fracture_water_fraction','negative_volume_flux':'fracture_volume_gradient_w',
            'drag_coefficient':'fracture_flow_drag_coefficient_w','shear_coefficient':'fracture_flow_shear_coefficient_w','log_mobility_sensitivity':'log_sensitivity'}}
    if printed_trace:
        materials['flow']['wilson_landis_trace_form']='printed_one_third'
        materials['transport']['bulk_coefficient']='fracture_flow_bulk_coefficient_w'
        p['printed_trace']=True
    if aperture_estimator == 'corner':
        materials['stretch']={'type':'ADQ1ApparentViscosityStretch','displacement_x':'ux','displacement_y':'uy','use_vertex_reconstruction':'true'}
        p['apparent_viscosity_geometry']='source_Q1_vertex_reconstruction'
    kernels={u:{'type':'ADFractureMixtureMomentum','variable':u,'component':i,'fluid_phases':'w','include_inertia':'false'} for i,u in enumerate(('ux','uy'))}
    for i,q in enumerate(('qx','qy')):kernels[q]={'type':'ADFractureWeakBalance','variable':q,'local':f'fracture_momentum_local_w_{i}','gradient':f'fracture_momentum_gradient_w_{i}'}
    kernels['damage']={'type':'ADFractureWeakBalance','variable':'d','local':'fracture_damage_force','gradient':'fracture_microstress'}
    for row in ('pw','pressure_cell'):kernels[row]={'type':'ADFractureWeakBalance','variable':row,'local':'fracture_water_mass_rate'}
    kernels['pw']['gradient']='fracture_mass_gradient_w';kernels['pressure_gauge']={'type':'ScalarLagrangeMultiplier','variable':'pressure_cell','lambda':'pressure_gauge'}
    faces={'mass':{'type':'ADEGPhaseMassFlux','variable':'pressure_cell','negative_mass_flux':'fracture_mass_gradient_w','pressure':'fracture_pressure_w','mobility':'eg_w_mobility'}}
    bcs={'symmetry_x':{'type':'DirichletBC','variable':'ux','boundary':3,'value':0},'symmetry_y':{'type':'DirichletBC','variable':'uy','boundary':0,'value':0},
        'outer_x':{'type':'DirichletBC','variable':'ux','boundary':"'1 2'",'value':0},'outer_y':{'type':'DirichletBC','variable':'uy','boundary':"'1 2'",'value':0},
        'qx':{'type':'DirichletBC','variable':'qx','boundary':"'1 3'",'value':0},'qy':{'type':'DirichletBC','variable':'qy','boundary':"'0 2'",'value':0},'starter':{'type':'DirichletBC','variable':'d','boundary':'starter','value':1}}
    bounds={'lower':{'type':'VariableOldValueBounds','variable':'bounds_dummy','bounded_variable':'d','bound_type':'lower'},'upper':{'type':'ConstantBounds','variable':'bounds_dummy','bounded_variable':'d','bound_type':'upper','bound_value':1}}
    post={'water_mass':{'type':'ADElementIntegralMaterialProperty','mat_prop':'fracture_water_reference_mass'},
        'pressure_continuous':{'type':'PointValue','variable':'pw','point':"'0 0 0'"},'pressure_enrichment':{'type':'PointValue','variable':'pressure_cell','point':"'0 0 0'"},
        'half_opening':{'type':'PointValue','variable':'uy','point':f"'0 {band} 0'"},'tip_damage':{'type':'PointValue','variable':'d','point':f"'{a+spacing} 0 0'"},
        'integral_pressure_cell':{'type':'ElementIntegralVariablePostprocessor','variable':'pressure_cell','execute_on':"'INITIAL LINEAR TIMESTEP_END'"}}
    for v in post.values():v.setdefault('execute_on',"'INITIAL TIMESTEP_END'")
    source={row:{'type':'ReferenceEGPointMassInjection','variable':row,'source':'injection'} for row in ('pw','pressure_cell')}
    text='[Problem]\n  type = FractureProblem\n[]\n'
    for title,objects in [('Mesh',mesh),('Variables',variables),('AuxVariables',aux),('Functions',functions),('ICs',{'damage':{'type':'FunctionIC','variable':'d','function':'starter'}}),('Materials',materials),('Kernels',kernels),('DGKernels',faces),('UserObjects',{'injection':{'type':'ReferenceEGPointMassSource','point':"'0 0 0'",'function':'source'}}),('DiracKernels',source),('ScalarKernels',{'gauge':{'type':'AverageValueConstraint','variable':'pressure_gauge','pp_name':'integral_pressure_cell','value':0}}),('BCs',bcs),('Bounds',bounds),('AuxKernels',{'mass':{'type':'ADMaterialRealAux','variable':'water_mass_cell','property':'fracture_water_reference_mass','execute_on':"'INITIAL TIMESTEP_END'"}}),('Postprocessors',post),('Dampers',{u:{'type':'MaxIncrement','variable':u,'max_increment':.002 if u!='d' else .1} for u in ('ux','uy','d')})]:
        if components is not None:
            components[title]=objects
        text+=section(title,[block(n,v) for n,v in objects.items()])
    text+=f'''[Executioner]
  type = Transient
  scheme = implicit-euler
  solve_type = NEWTON
  dt = {dt}
  dtmin = {dt/128}
  end_time = {end}
  nl_abs_tol = 1e-10
  nl_rel_tol = 1e-8
  nl_max_its = 40
  petsc_options_iname = '-snes_type -ksp_type -pc_type -pc_factor_mat_solver_type -mat_mumps_icntl_24 -mat_mumps_icntl_25 -mat_mumps_cntl_3 -snes_linesearch_type'
  petsc_options_value = 'vinewtonrsls preonly lu mumps 1 0 1e-14 {line_search}'
  [Quadrature]
    order = {quadrature_order or 'FIFTH'}
  []
[]
[Outputs]
  csv = true
  exodus = true
  checkpoint = true
[]
'''
    if quadrature_type != 'GAUSS':
        text=text.replace('  [Quadrature]\n',f'  [Quadrature]\n    type = {quadrature_type}\n')
    if mumps_workspace_percent is not None:
        if mumps_workspace_percent <= 0:raise ValueError('Positive MUMPS workspace allowance required')
        text=text.replace("-snes_linesearch_type'","-mat_mumps_icntl_14 -snes_linesearch_type'")
        text=text.replace(f"1e-14 {line_search}'",f"1e-14 {mumps_workspace_percent} {line_search}'")
        p['mumps_workspace_percent']=mumps_workspace_percent
    if recover_function_domain_errors:
        assert 'type = FractureProblem' in text
        text=text.replace('[Problem]\n','[Problem]\n  recover_function_domain_errors = true\n',1)
        p['recover_function_domain_errors']=True
    path.write_text(text);return dict(p,dt=dt,end=end,starter_band_half_width=band,source_quarter_rate=p['Q_full_per_unit_height']/4,line_search=line_search)


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--refined-length',type=float);parser.add_argument('--ranks',type=int,choices=[1,2,4,8],default=1);parser.add_argument('--aperture-estimator',choices=['normal','corner'],default='normal');parser.add_argument('--regime',choices=['toughness','viscosity'],default='viscosity');parser.add_argument('--spacing',type=float,default=.5);parser.add_argument('--radius',type=float,default=100);parser.add_argument('--exponent',type=int,default=8);parser.add_argument('--dt',type=float,default=.002);parser.add_argument('--end',type=float,default=.01);parser.add_argument('--restart-from');parser.add_argument('--porosity',type=float,default=.001);parser.add_argument('--biot',type=float,default=.01);parser.add_argument('--line-search',choices=['basic','bt'],default='bt');parser.add_argument('--name',required=True);parser.add_argument('--app',default='moose_app/four_phase_fracture-opt');parser.add_argument('--printed-trace',action='store_true');parser.add_argument('--mumps-workspace-percent',type=int)
    parser.add_argument('--quadrature-order',choices=['FIFTH','NINTH','ELEVENTH','FIFTEENTH'])
    parser.add_argument('--quadrature-type',choices=['GAUSS','GAUSS_LOBATTO'],default='GAUSS')
    parser.add_argument('--recover-function-domain-errors',action='store_true');args=parser.parse_args()
    runtime=Path('.agent-runtime/reference-model/wilson-landis');out=Path('build/reference-model/wilson-landis');path=runtime/(args.name+'.i');base=out/args.name
    evidence=Path('validation/evidence/reference-model')/(args.name+'.json')
    assert not path.exists() and not evidence.exists() and not base.with_suffix('.csv').exists(), 'Use a fresh case name'
    runtime.mkdir(parents=True,exist_ok=True);out.mkdir(parents=True,exist_ok=True)
    p=generate(path,args.regime,args.spacing,args.radius,args.exponent,args.dt,args.end,args.line_search,args.porosity,args.biot,args.aperture_estimator,args.refined_length,args.printed_trace,args.mumps_workspace_percent,args.quadrature_order,args.quadrature_type,args.recover_function_domain_errors)
    if args.ranks > 1:p['mpi_ranks']=args.ranks
    if args.restart_from:
        oldpath=Path('validation/evidence/reference-model')/(args.restart_from+'.json')
        old=json.loads(oldpath.read_text());assert old['exit_code']==0
        assert old['parameters'].get('material_interface')=='one_solid_s_g_w', 'Do not mix material-state layouts during native restart'
        for key in ('regime','spacing','radius','darcy_exponent','reference_solid_fraction','K_s','viscosity','permeability','Gc','Q_full_per_unit_height'):
            assert p[key]==old['parameters'][key],key
        assert p.get('apparent_viscosity_geometry','pointwise_normal')==old['parameters'].get('apparent_viscosity_geometry','pointwise_normal'),'Aperture estimator cannot change during restart'
        assert p.get('printed_trace',False)==old['parameters'].get('printed_trace',False),'Viscous trace convention cannot change during restart'
        assert p.get('quadrature_order','FIFTH')==old['parameters'].get('quadrature_order','FIFTH'),'Quadrature cannot change during native restart'
        assert p.get('quadrature_type','GAUSS')==old['parameters'].get('quadrature_type','GAUSS'),'Quadrature type cannot change during native restart'
        assert p.get('refined_crack_axis_extent',15.)==old['parameters'].get('refined_crack_axis_extent',15.),'Refined mesh extent cannot change during restart'
        assert args.ranks==old['parameters'].get('mpi_ranks',1),'Native restart must retain the process count'
        start=float(old['history'][-1]['time']);assert args.end>start
        directory=Path('build/reference-model/wilson-landis')/(args.restart_from+'_cp')
        step=max(int(f.name.split('-mesh')[0]) for f in directory.glob('*-mesh.cpa.gz'))
        checkpoint=(directory/f'{step:04d}').resolve()
        pieces=[Path(str(checkpoint)+'-mesh.cpa.gz'),*sorted(directory.glob(f'{step:04d}-restart-*.rd'))]
        assert len(pieces)==args.ranks+1
        files=sorted(f for part in pieces for f in ([part] if part.is_file() else part.rglob('*')) if f.is_file())
        assert files
        hashes={str(f):hashlib.sha256(f.read_bytes()).hexdigest() for f in files}
        text=path.read_text()
        text,count=re.subn(r'^\[Mesh\]\n.*?^\[\]\n',lambda match:section('Mesh',[f'  file = {checkpoint}-mesh.cpa.gz']),text,flags=re.M|re.S);assert count==1
        text,count=re.subn(r'^\[ICs\]\n.*?^\[\]\n','',text,flags=re.M|re.S);assert count==1
        text=text.replace('[Problem]\n',f'[Problem]\n  restart_file_base = {checkpoint}\n')
        text=text.replace('[Executioner]\n',f'[Executioner]\n  start_time = {start:.17g}\n')
        path.write_text(text)
        p.update(restart_from=args.restart_from,restart_time=start,restart_receipt_sha256=hashlib.sha256(oldpath.read_bytes()).hexdigest(),restart_checkpoint_sha256=hashes)
    app=Path(args.app).resolve();library=app.parent/'lib/libfour_phase_fracture-opt.so.0';before=hashlib.sha256(library.read_bytes()).hexdigest();driver_before=hashlib.sha256(Path(__file__).read_bytes()).hexdigest();env=os.environ.copy();env['LD_PRELOAD']=str(library)
    command=[str(app),'--n-threads=1','-i',str(path),'Outputs/file_base='+str(base)]
    if args.ranks>1:
        command=['.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh','run','--','mpiexec','--bind-to','none','-n',str(args.ranks),'env','LD_PRELOAD='+str(library)]+command
        env.pop('LD_PRELOAD',None)
    bindings={}
    with (runtime/(args.name+'.log')).open('w') as log:
        child=subprocess.Popen(command,env=env,stdout=log,stderr=subprocess.STDOUT)
        (runtime/(args.name+'-handle.json')).write_text(json.dumps(dict(wrapper_pid=os.getpid(),launcher_pid=child.pid,ranks=args.ranks,command=command),indent=2)+'\n')
        deadline=time.monotonic()+45
        while child.poll() is None and len(bindings)<args.ranks and time.monotonic()<deadline:
            for line in subprocess.check_output(['ps','-eo','pid,args'],text=True).splitlines():
                fields=line.strip().split(None,1)
                if len(fields)!=2 or not fields[1].startswith(str(app)) or 'Outputs/file_base='+str(base) not in fields[1]:continue
                maps=Path('/proc',fields[0],'maps')
                try:loaded=[s.split()[-1] for s in maps.read_text().splitlines() if 'libfour_phase_fracture-opt' in s]
                except FileNotFoundError:continue
                if loaded:
                    assert all(Path(s).resolve()==library.resolve() for s in loaded),loaded
                    bindings[fields[0]]=sorted(set(loaded))
            time.sleep(.1)
        code=child.wait()
    rows=list(csv.DictReader(base.with_suffix('.csv').open())) if base.with_suffix('.csv').exists() else []
    receipt={'scope':'finite-solid/single-incompressible-water parent-EG KGD preflight; finite square exterior differs from published circular DtN; not figure reproduction','parameters':p,'exit_code':code,'history':rows,'input_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'library_sha256':before,'library_unchanged_during_run':before==hashlib.sha256(library.read_bytes()).hexdigest(),'app_sha256':hashlib.sha256(app.read_bytes()).hexdigest(),'driver_sha256':driver_before,'driver_unchanged_during_run':driver_before==hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'rank_library_bindings':bindings,'all_rank_library_bindings_validated':len(bindings)==args.ranks}
    if args.restart_from:
        receipt['source_checkpoint_unchanged']=all(hashlib.sha256(Path(f).read_bytes()).hexdigest()==h for f,h in hashes.items())
    if rows:
        times=np.array([float(r['time']) for r in rows]);mass=np.array([float(r['water_mass']) for r in rows]);receipt['maximum_global_water_mass_defect']=float(np.max(abs(mass-mass[0]-p['source_quarter_rate']*(times-times[0]))))
    (Path('validation/evidence/reference-model')/(args.name+'.json')).write_text(json.dumps(receipt,indent=2)+'\n')
    print('KGD preflight',code,rows[-1]['time'] if rows else None,flush=True)
    if code:raise RuntimeError(str(runtime/(args.name+'.log')))

if __name__=='__main__':main()
