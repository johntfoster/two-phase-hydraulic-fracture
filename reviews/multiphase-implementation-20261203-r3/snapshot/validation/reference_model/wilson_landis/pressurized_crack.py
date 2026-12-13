"""Fresh finite-material center-crack benchmark; prescribed pressure, no flow solve.

A quarter domain uses the analytic stationary-crack displacement at its outer
boundary. This is not the published circular infinite-domain DtN boundary.
"""
from pathlib import Path
import argparse,csv,hashlib,json,subprocess,sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from input_file import block,section


def exterior_widths(width,spacing):
    values=[];size=spacing
    while width>2*size:values.append(size);width-=size;size*=1.25
    return values+[width]


def generate(path,a=5.,spacing=.5,radius=30.,pressure=.006,steps=8,scale=1.,freeze=False,target_opening=None):
    G=.375;K=.625;phi=.999;B=.01;Ks=K/(1-B);Gc=.0009375*scale**2;ell=2.
    pressure*=scale
    dx=[a,4.,*exterior_widths(radius-a-4,spacing)]
    dy=[4.,*exterior_widths(radius-4,spacing)]
    countsx=[round(a/spacing),round(4/spacing),*([1]*(len(dx)-2))]
    countsy=[round(4/spacing),*([1]*(len(dy)-1))]
    mesh={'domain':{'type':'CartesianMeshGenerator','dim':2,**{k:"'"+' '.join(map(str,v))+"'" for k,v in (('dx',dx),('dy',dy),('ix',countsx),('iy',countsy))}},
        'quadratic':{'type':'ElementOrderConversionGenerator','input':'domain','conversion_type':'SECOND_ORDER'},
        'starter':{'type':'BoundingBoxNodeSetGenerator','input':'quadratic','new_boundary':'starter','bottom_left':"'-1e-8 -1e-8 0'",'top_right':f"'{a+1e-8} 1e-8 0'"}}
    variables={'ux':{'order':'SECOND'},'uy':{'order':'SECOND'}}
    aux={'p':{},'bounds_dummy':{}}
    (aux if freeze else variables)['d']={}
    definitions=f'q:=x*x-y*y-{a*a}; w:=2*x*y; rr:=sqrt(q*q+w*w); sr:=sqrt(max(0,(rr+q)/2)); si:=sqrt(max(0,(rr-q)/2)); zr:=(x*sr+y*si)/rr-1; zi:=(y*sr-x*si)/rr;'
    functions={'pressure':{'type':'ParsedFunction','expression':f"'{pressure}*t'"},
        'starter':{'type':'ParsedFunction','expression':f"'exp(-sqrt(max(x-{a},0)^2+y*y)/{ell})'"}}
    for v,term in (('ux','.5*(sr-x)-y*zi'),('uy','1.5*(si-y)-y*zr')):
        functions['exterior_'+v]={'type':'ParsedFunction','expression':f"'{definitions} {pressure*(1-B)/(2*G)}*t*({term})'"}
    materials={'active':{'type':'ADReferenceDamageEnergy','displacements':"'ux uy'",'damage':'d','pressure_w':'p',
        'G':f"'{G} 0'",'K':f"'{K} 0'",'K_s':f"'{Ks} 1'",'reference_fraction':f"'{phi} 0'",'reference_density':"'1 1 1 1'",'fluid_bulk':"'0 0'",'toughness':f"'{Gc/phi} 0'",'length':f"'{ell} {ell}'",'degradation_shape':"'1.01 1.01'"}}
    kernels={v:{'type':'ADFractureMixtureMomentum','variable':v,'component':i,'include_inertia':'false','fluid_phases':"''"} for i,v in enumerate(('ux','uy'))}
    if not freeze:kernels['damage']={'type':'ADFractureWeakBalance','variable':'d','local':'fracture_damage_force','gradient':'fracture_microstress'}
    bcs={'symmetry_x':{'type':'DirichletBC','variable':'ux','boundary':3,'value':0},'symmetry_y':{'type':'DirichletBC','variable':'uy','boundary':0,'value':0}}
    for v in ('ux','uy'):bcs['outer_'+v]={'type':'FunctionDirichletBC','variable':v,'boundary':"'1 2'",'function':'exterior_'+v}
    if not freeze:bcs['starter']={'type':'DirichletBC','variable':'d','boundary':'starter','value':1}
    bounds={} if freeze else {'lower':{'type':'VariableOldValueBounds','variable':'bounds_dummy','bounded_variable':'d','bound_type':'lower'},'upper':{'type':'ConstantBounds','variable':'bounds_dummy','bounded_variable':'d','bound_type':'upper','bound_value':1}}
    scalar={}
    if target_opening is not None:
        aux.pop('p');variables['p']={};variables['pressure_load']={'family':'SCALAR','order':'FIRST'}
        mesh['control']={'type':'BoundingBoxNodeSetGenerator','input':'starter','new_boundary':'control',
            'bottom_left':f"'-1e-8 {ell-1e-8} 0'",'top_right':f"'1e-8 {ell+1e-8} 0'"}
        functions['target']={'type':'ParsedFunction','expression':f"'{target_opening*scale}*t'"}
        kernels['uniform_pressure']={'type':'ADUniformScalarField','variable':'p','uniform_value':'pressure_load'}
        scalar['opening_control']={'type':'PrescribedNodalValue','variable':'pressure_load','field':'uy','boundary':'control','target':'target'}
        for v in ('ux','uy'):bcs['outer_'+v]={'type':'DirichletBC','variable':v,'boundary':"'1 2'",'value':0}
    post={}
    for name,var,x,y in (('pressure','p',0,0),('tip_damage','d',a+spacing,0),('propagation_damage','d',a+1,0),('opening_at_length','uy',0,ell),('opening_at_half_crack','uy',0,a/2)):
        post[name]={'type':'PointValue','variable':var,'point':f"'{x} {y} 0'",'execute_on':"'INITIAL TIMESTEP_END'"}
    text=''
    for title,entries in (('Mesh',mesh),('Variables',variables),('AuxVariables',aux),('Functions',functions),('ICs',{'damage':{'type':'FunctionIC','variable':'d','function':'starter'}}),('AuxKernels',{} if target_opening is not None else {'pressure':{'type':'FunctionAux','variable':'p','function':'pressure','execute_on':"'INITIAL TIMESTEP_BEGIN'"}}),('Materials',materials),('Kernels',kernels),('ScalarKernels',scalar),('BCs',bcs),('Bounds',bounds),('Postprocessors',post),('UserObjects',{} if target_opening is None else {'stop_after_growth':{'type':'Terminator','expression':"'tip_damage >= .95'",'execute_on':'TIMESTEP_END','error_level':'INFO','fail_mode':'HARD','message':"'First tip damage probe reached .95; opening-controlled onset bracket complete.'"}})):
        if entries:text+=section(title,[block(k,v) for k,v in entries.items()])
    text+=section('Executioner',[f'  type = Transient\n  scheme = implicit-euler\n  solve_type = NEWTON\n  dt = {1/steps}\n  dtmin = {1/(steps*128)}\n  end_time = 1\n  nl_abs_tol = {1e-10*scale}\n  nl_rel_tol = 1e-8\n  nl_max_its = 30\n  petsc_options_iname = \'-snes_type -ksp_type -pc_type -pc_factor_mat_solver_type\'\n  petsc_options_value = \'{"newtonls" if freeze else "vinewtonrsls"} preonly lu mumps\''])
    text+='[Outputs]\n  csv = true\n  exodus = true\n[]\n'
    path.write_text(text)
    return {'half_length':a,'spacing':spacing,'radius':radius,'pressure_max':pressure,'small_opening_scale':scale,'G':G,'K':K,'K_s':Ks,'calibration_solid_fraction':phi,'intact_B':B,'Gc_reference':Gc,'ell0':1.,'ell_s':ell,'damage_frozen':freeze,'target_half_opening':None if target_opening is None else target_opening*scale,'outer_boundary':'clamped finite square quarter domain' if target_opening is not None else 'analytic stationary-crack Dirichlet, finite square quarter domain','flow':'prescribed uniform pressure; single water, gas and solid B absent','published_boundary_difference':'published circular infinite-domain DtN not implemented in this fixture'}


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--half-length',type=float,default=5);parser.add_argument('--spacing',type=float,default=.5);parser.add_argument('--radius',type=float,default=30);parser.add_argument('--pressure',type=float,default=.006);parser.add_argument('--steps',type=int,default=8);parser.add_argument('--scale',type=float,default=1);parser.add_argument('--freeze',action='store_true');parser.add_argument('--target-opening',type=float);parser.add_argument('--name',default='center-crack-smoke');args=parser.parse_args()
    runtime=Path('.agent-runtime/reference-model/wilson-landis');runtime.mkdir(parents=True,exist_ok=True);output=Path('build/reference-model/wilson-landis');output.mkdir(parents=True,exist_ok=True)
    path=runtime/(args.name+'.i');base=output/args.name
    params=generate(path,args.half_length,args.spacing,args.radius,args.pressure,args.steps,args.scale,args.freeze,args.target_opening)
    with (runtime/(args.name+'.log')).open('w') as log:
        result=subprocess.run(['moose_app/four_phase_fracture-opt','--n-threads=1','-i',str(path),'Outputs/file_base='+str(base)],stdout=log,stderr=subprocess.STDOUT)
    rows=list(csv.DictReader(Path(str(base)+'.csv').open())) if Path(str(base)+'.csv').exists() else []
    receipt={'scope':'new finite-material prescribed-pressure center crack; preliminary benchmark, not a claim of figure reproduction','parameters':params,'exit_code':result.returncode,'history':rows,'input_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'library_sha256':hashlib.sha256(Path('moose_app/lib/libfour_phase_fracture-opt.so.0').read_bytes()).hexdigest()}
    Path('validation/evidence/reference-model/'+args.name+'.json').write_text(json.dumps(receipt,indent=2)+'\n')
    if result.returncode:raise RuntimeError(str(runtime/(args.name+'.log')))
    print('Completed new finite-material center-crack run:',args.name)

if __name__=='__main__':main()
