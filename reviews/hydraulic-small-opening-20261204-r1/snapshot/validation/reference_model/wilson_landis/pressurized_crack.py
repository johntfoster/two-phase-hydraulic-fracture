"""Fresh finite-material center-crack benchmark; prescribed pressure, no flow solve.

A quarter domain uses the analytic stationary-crack displacement at its outer
boundary. This is not the published circular infinite-domain DtN boundary.
"""
from pathlib import Path
import argparse,csv,hashlib,json,os,re,subprocess,sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from input_file import block,section


def exterior_widths(width,spacing):
    values=[];size=spacing
    while width>2*size:values.append(size);width-=size;size*=1.25
    return values+[width]


def generate(path,a=5.,spacing=.5,radius=30.,pressure=.0006,steps=8,scale=1.,freeze=False,target_opening=None,starter_band=False,seed_damage=.999,null_pivots=False,analytic_initial_guess=False,max_iterations=80,stop_tip_damage=.999,stop_probe="tip_damage",newton_predictor=False,max_displacement_increment=None,line_search='bt',quadrature_order=None,quadrature_type='GAUSS',end_time=1.):
    if line_search not in ('basic','bt'):raise ValueError(line_search)
    if stop_probe not in ('tip_damage','propagation_damage'):raise ValueError(stop_probe)
    if max_displacement_increment is not None and max_displacement_increment<=0:raise ValueError('Newton increment limit must be positive')
    if not 0 < end_time <= 1:raise ValueError('Loading end time must lie in (0,1]')
    G=.375;K=.625;phi=.999;B=.01;Ks=K/(1-B);Gc=.9375*(.001*scale)**2;ell=2.
    pressure*=scale
    dx=[a,4.,*exterior_widths(radius-a-4,spacing)]
    band=spacing/2 if starter_band else 0.
    control_y=ell+band
    dy=[4.,*exterior_widths(radius-4,spacing)]
    countsx=[round(a/spacing),round(4/spacing),*([1]*(len(dx)-2))]
    countsy=[round(4/spacing),*([1]*(len(dy)-1))]
    if starter_band:
        dy=[band,4.,*exterior_widths(radius-4-band,spacing)]
        countsy=[1,round(4/spacing),*([1]*(len(dy)-2))]
    mesh={'domain':{'type':'CartesianMeshGenerator','dim':2,**{k:"'"+' '.join(map(str,v))+"'" for k,v in (('dx',dx),('dy',dy),('ix',countsx),('iy',countsy))}},
        'quadratic':{'type':'ElementOrderConversionGenerator','input':'domain','conversion_type':'SECOND_ORDER'},
        'starter':{'type':'BoundingBoxNodeSetGenerator','input':'quadratic','new_boundary':'starter','bottom_left':"'-1e-8 -1e-8 0'",'top_right':f"'{a+1e-8} {band+1e-8} 0'"}}
    variables={'ux':{'order':'SECOND'},'uy':{'order':'SECOND'}}
    aux={'p':{},'bounds_dummy':{}}
    (aux if freeze else variables)['d']={}
    definitions=f'q:=x*x-y*y-{a*a}; w:=2*x*y; rr:=sqrt(q*q+w*w); sr:=sqrt(max(0,(rr+q)/2)); si:=sqrt(max(0,(rr-q)/2)); zr:=(x*sr+y*si)/rr-1; zi:=(y*sr-x*si)/rr;'
    functions={'pressure':{'type':'ParsedFunction','expression':f"'{pressure}*t'"},
        'starter':{'type':'ParsedFunction','expression':f"'{seed_damage if starter_band else 1}*exp(-sqrt(max(x-{a},0)^2+max(y-{band},0)^2)/{ell})'"}}
    for v,term in (('ux','.5*(sr-x)-y*zi'),('uy','1.5*(si-y)-y*zr')):
        functions['exterior_'+v]={'type':'ParsedFunction','expression':f"'{definitions} {pressure*(1-B)/(2*G)}*t*({term})'"}
    materials={'active':{'type':'ADReferenceDamageEnergy','displacements':"'ux uy'",'damage':'d','pressure_w':'p',
        'G':f"'{G} 0'",'K':f"'{K} 0'",'K_s':f"'{Ks} 1'",'reference_fraction':f"'{phi} 0'",'reference_density':"'1 1 1 1'",'fluid_bulk':"'0 0'",'toughness':f"'{Gc/phi} 0'",'length':f"'{ell} {ell}'",'degradation_shape':"'1.01 1.01'"}}
    kernels={v:{'type':'ADFractureMixtureMomentum','variable':v,'component':i,'include_inertia':'false','fluid_phases':"''"} for i,v in enumerate(('ux','uy'))}
    if not freeze:kernels['damage']={'type':'ADFractureWeakBalance','variable':'d','local':'fracture_damage_force','gradient':'fracture_microstress'}
    bcs={'symmetry_x':{'type':'DirichletBC','variable':'ux','boundary':3,'value':0},'symmetry_y':{'type':'DirichletBC','variable':'uy','boundary':0,'value':0}}
    for v in ('ux','uy'):bcs['outer_'+v]={'type':'FunctionDirichletBC','variable':v,'boundary':"'1 2'",'function':'exterior_'+v}
    if not freeze:bcs['starter']={'type':'DirichletBC','variable':'d','boundary':'starter','value':seed_damage if starter_band else 1}
    bounds={} if freeze else {'lower':{'type':'VariableOldValueBounds','variable':'bounds_dummy','bounded_variable':'d','bound_type':'lower'},'upper':{'type':'ConstantBounds','variable':'bounds_dummy','bounded_variable':'d','bound_type':'upper','bound_value':1}}
    scalar={}
    if target_opening is not None:
        aux.pop('p');variables['p']={};variables['pressure_load']={'family':'SCALAR','order':'FIRST'}
        mesh['control']={'type':'BoundingBoxNodeSetGenerator','input':'starter','new_boundary':'control',
            'bottom_left':f"'-1e-8 {control_y-1e-8} 0'",'top_right':f"'1e-8 {control_y+1e-8} 0'"}
        functions['target']={'type':'ParsedFunction','expression':f"'{target_opening*scale}*t'"}
        kernels['uniform_pressure']={'type':'ADUniformScalarField','variable':'p','uniform_value':'pressure_load'}
        scalar['opening_control']={'type':'PrescribedNodalValue','variable':'pressure_load','field':'uy','boundary':'control','target':'target'}
        for v in ('ux','uy'):bcs['outer_'+v]={'type':'DirichletBC','variable':v,'boundary':"'1 2'",'value':0}
    post={}
    for name,var,x,y in (('pressure','p',0,0),('tip_damage','d',a+spacing,0),('propagation_damage','d',a+1,0),('opening_at_length','uy',0,control_y),('opening_at_half_crack','uy',0,band+a/2)):
        post[name]={'type':'PointValue','variable':var,'point':f"'{x} {y} 0'",'execute_on':"'INITIAL TIMESTEP_END'"}
    initials={'damage':{'type':'FunctionIC','variable':'d','function':'starter'}}
    if analytic_initial_guess:
        if not starter_band:raise ValueError('Analytic initial mapping requires a prescribed starter band')
        initial_definitions=f'Y:=max(y,{band}); q:=x*x-Y*Y-{a*a}; w:=2*x*Y; rr:=sqrt(q*q+w*w); sr:=sqrt(max(0,(rr+q)/2)); si:=sqrt(max(0,(rr-q)/2)); zr:=(x*sr+Y*si)/rr-1; zi:=(Y*sr-x*si)/rr;'
        for v,term in [('ux','.5*(sr-x)-Y*zi'),('uy',f'min(y/{band},1)*(1.5*(si-Y)-Y*zr)')]:
            functions['guess_'+v]={'type':'ParsedFunction','expression':f"'{initial_definitions} {pressure*(1-B)/(2*G*steps)}*({term})'"}
            initials['guess_'+v]={'type':'FunctionIC','variable':v,'function':'guess_'+v}
    text=''
    for title,entries in (('Mesh',mesh),('Variables',variables),('AuxVariables',aux),('Functions',functions),('ICs',initials),('AuxKernels',{} if target_opening is not None else {'pressure':{'type':'FunctionAux','variable':'p','function':'pressure','execute_on':"'INITIAL TIMESTEP_BEGIN'"}}),('Materials',materials),('Kernels',kernels),('ScalarKernels',scalar),('BCs',bcs),('Bounds',bounds),('Postprocessors',post),('UserObjects',{} if target_opening is None else {'stop_after_growth':{'type':'Terminator','expression':f"'{stop_probe} >= {stop_tip_damage}'",'execute_on':'TIMESTEP_END','error_level':'INFO','fail_mode':'HARD','message':"'Tip damage threshold reached; inspect the pressure trajectory before identifying a peak.'"}})):
        if entries:text+=section(title,[block(k,v) for k,v in entries.items()])
    text+=section('Executioner',[f'  type = Transient\n  scheme = implicit-euler\n  solve_type = NEWTON\n  dt = {1/steps}\n  dtmin = {1/(steps*128)}\n  end_time = 1\n  nl_abs_tol = {1e-10*scale}\n  nl_rel_tol = 1e-8\n  nl_max_its = {max_iterations}\n  petsc_options_iname = \'-snes_type -ksp_type -pc_type -pc_factor_mat_solver_type\'\n  petsc_options_value = \'{"newtonls" if freeze else "vinewtonrsls"} preonly lu mumps\''])
    text+='[Outputs]\n  csv = true\n  exodus = true\n[]\n'
    if null_pivots:
        text=text.replace('-pc_factor_mat_solver_type\'', '-pc_factor_mat_solver_type -mat_mumps_icntl_24 -mat_mumps_icntl_25 -mat_mumps_cntl_3\'').replace(' preonly lu mumps\'', ' preonly lu mumps 1 0 1e-12\'')
    if newton_predictor:
        text=text.replace('[Executioner]\n','[Executioner]\n  [Predictor]\n    type = SimplePredictor\n    scale = 1\n  []\n')
    if max_displacement_increment is not None:
        text='[Problem]\n  type = FractureProblem\n[]\n'+text
        text+=section('Dampers',[block(v,{'type':'MaxIncrement','variable':v,'max_increment':max_displacement_increment if v!='d' else .05}) for v in ('ux','uy','d')])
    if line_search!='bt':
        text=text.replace('-snes_type -ksp_type','-snes_linesearch_type -snes_type -ksp_type')
        text=text.replace("petsc_options_value = '","petsc_options_value = 'basic ")
    if quadrature_order is not None or quadrature_type != 'GAUSS':
        from integration_rule import rule
        quadrature_order = quadrature_order or 'FIFTH'
        rule(quadrature_order, quadrature_type)
        text=text.replace('[Executioner]\n', '[Executioner]\n  [Quadrature]\n'+
            f'    type = {quadrature_type}\n    order = {quadrature_order}\n  []\n')
    if end_time != 1:
        text=text.replace('  end_time = 1\n',f'  end_time = {end_time}\n')
    path.write_text(text)
    result = {'half_length':a,'spacing':spacing,'radius':radius,'pressure_max':pressure,'small_opening_scale':scale,'G':G,'K':K,'K_s':Ks,'calibration_solid_fraction':phi,'intact_B':B,'Gc_reference':Gc,'sqrt_toughness_ratio':.001*scale,'caption_sqrt_toughness_ratio':.001,'ell0':1.,'ell_s':ell,'damage_frozen':freeze,'null_pivot_solver':null_pivots,'maximum_nonlinear_iterations':max_iterations,'stop_tip_damage':stop_tip_damage,'analytic_initial_guess':analytic_initial_guess,'null_pivot_tolerance':1e-12 if null_pivots else None,'starter_band_half_width':band,'seed_damage':seed_damage if starter_band else 1,'target_half_opening':None if target_opening is None else target_opening*scale,'outer_boundary':'clamped finite square quarter domain' if target_opening is not None else 'analytic stationary-crack Dirichlet, finite square quarter domain','flow':'prescribed uniform pressure; single water, gas and solid B absent','published_boundary_difference':'published circular infinite-domain DtN not implemented in this fixture'}
    if stop_probe!='tip_damage':result['stop_probe']=stop_probe
    if newton_predictor:result['solver_prediction']='MOOSE SimplePredictor scale1; initial guess only'
    if max_displacement_increment is not None:result['newton_displacement_increment']=max_displacement_increment
    if line_search!='bt':result['solver_line_search']=line_search
    if quadrature_order is not None:
        result.update(quadrature_order=quadrature_order,quadrature_type=quadrature_type,
                      quadrature_points_per_axis=len(rule(quadrature_order,quadrature_type)[0]))
    if end_time != 1:result['end_time']=end_time
    return result


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--stop-probe',choices=['tip_damage','propagation_damage'],default='tip_damage');parser.add_argument('--newton-predictor',action='store_true');parser.add_argument('--displacement-increment',type=float);parser.add_argument('--half-length',type=float,default=5);parser.add_argument('--spacing',type=float,default=.5);parser.add_argument('--radius',type=float,default=30);parser.add_argument('--pressure',type=float,default=.0006);parser.add_argument('--steps',type=int,default=8);parser.add_argument('--scale',type=float,default=1);parser.add_argument('--freeze',action='store_true');parser.add_argument('--target-opening',type=float);parser.add_argument('--starter-band',action='store_true');parser.add_argument('--seed-damage',type=float,default=.999);parser.add_argument('--app',default='moose_app/four_phase_fracture-opt');parser.add_argument('--restart-from');parser.add_argument('--stop-tip-damage',type=float,default=.999);parser.add_argument('--max-iterations',type=int,default=80);parser.add_argument('--null-pivots',action='store_true');parser.add_argument('--analytic-initial-guess',action='store_true');parser.add_argument('--name',default='center-crack-smoke');parser.add_argument('--line-search',choices=['basic','bt'],default='bt')
    parser.add_argument('--quadrature-order',choices=['FIFTH','NINTH','ELEVENTH','FIFTEENTH'])
    parser.add_argument('--quadrature-type',choices=['GAUSS','GAUSS_LOBATTO'],default='GAUSS')
    parser.add_argument('--end-time',type=float,default=1.)
    args=parser.parse_args()
    runtime=Path('.agent-runtime/reference-model/wilson-landis');runtime.mkdir(parents=True,exist_ok=True);output=Path('build/reference-model/wilson-landis');output.mkdir(parents=True,exist_ok=True)
    path=runtime/(args.name+'.i');base=output/args.name
    params=generate(path,args.half_length,args.spacing,args.radius,args.pressure,args.steps,args.scale,args.freeze,args.target_opening,args.starter_band,args.seed_damage,args.null_pivots,args.analytic_initial_guess,args.max_iterations,args.stop_tip_damage,args.stop_probe,args.newton_predictor,args.displacement_increment,args.line_search,args.quadrature_order,args.quadrature_type,args.end_time)
    if args.restart_from:
        if args.freeze or args.target_opening is None:raise ValueError('Restart requires an evolving, opening-controlled prescribed-pressure case')
        previous_path=Path('validation/evidence/reference-model')/(args.restart_from+'.json')
        previous=json.loads(previous_path.read_text())
        assert previous['exit_code']==0
        assert params.get('quadrature_order','FIFTH')==previous['parameters'].get('quadrature_order','FIFTH'), 'Quadrature cannot change during restart'
        assert params.get('quadrature_type','GAUSS')==previous['parameters'].get('quadrature_type','GAUSS'), 'Quadrature type cannot change during restart'
        for key in ('half_length','spacing','radius','Gc_reference','ell_s','calibration_solid_fraction','K_s','starter_band_half_width','seed_damage','target_half_opening'):
            assert params[key]==previous['parameters'][key],key
        final=previous['history'][-1];time=float(final['time']);oldpressure=float(final['pressure'])
        exodus=Path('build/reference-model/wilson-landis')/(args.restart_from+'.e')
        userobject=block('restart_source',{'type':'SolutionUserObject','mesh':str(exodus.resolve()),'system_variables':"'ux uy d p'",'timestep':'LATEST','nodal_variable_order':'SECOND'})
        initials=section('ICs',[block('restart_'+v,{'type':'SolutionIC','variable':v,'solution_uo':'restart_source','from_variable':v}) for v in ('ux','uy','d','p')])
        text=path.read_text()
        text,count=re.subn(r'^\[ICs\]\n.*?^\[\]\n',lambda match:initials,text,flags=re.M|re.S)
        assert count==1
        text=text.replace('[UserObjects]\n','[UserObjects]\n'+userobject+'\n')
        text=text.replace('  [pressure_load]\n',f'  [pressure_load]\n    initial_condition = {oldpressure:.17g}\n')
        text=text.replace('[Executioner]\n',f'[Executioner]\n  start_time = {time:.17g}\n')
        path.write_text(text)
        params.update(restart_from=args.restart_from,restart_time=time,restart_receipt_sha256=hashlib.sha256(previous_path.read_bytes()).hexdigest(),restart_exodus_sha256=hashlib.sha256(exodus.read_bytes()).hexdigest())
    app=Path(args.app).resolve();library=app.parent/'lib/libfour_phase_fracture-opt.so.0';before=hashlib.sha256(library.read_bytes()).hexdigest();driver_before=hashlib.sha256(Path(__file__).read_bytes()).hexdigest();env=os.environ.copy();env['LD_PRELOAD']=str(library)
    with (runtime/(args.name+'.log')).open('w') as log:
        result=subprocess.run([str(app),'--n-threads=1','-i',str(path),'Outputs/file_base='+str(base)],env=env,stdout=log,stderr=subprocess.STDOUT)
    rows=list(csv.DictReader(Path(str(base)+'.csv').open())) if Path(str(base)+'.csv').exists() else []
    receipt={'scope':'new finite-material prescribed-pressure center crack; preliminary benchmark, not a claim of figure reproduction','parameters':params,'exit_code':result.returncode,'history':rows,'input_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'library_sha256':before,'library_unchanged_during_run':before==hashlib.sha256(library.read_bytes()).hexdigest(),'app_sha256':hashlib.sha256(app.read_bytes()).hexdigest(),'driver_sha256':driver_before,'driver_unchanged_during_run':driver_before==hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    Path('validation/evidence/reference-model/'+args.name+'.json').write_text(json.dumps(receipt,indent=2)+'\n')
    if result.returncode:raise RuntimeError(str(runtime/(args.name+'.log')))
    print('Completed new finite-material center-crack run:',args.name)

if __name__=='__main__':main()
