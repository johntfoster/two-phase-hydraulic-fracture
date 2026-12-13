"""Mixed Q2-velocity/EG-pressure Brinkman manufactured solution through zero drag."""
from pathlib import Path
import argparse,csv,hashlib,json,subprocess
import numpy as np
from netCDF4 import Dataset,chartostring
from input_file import block,section


MU=.3

def generate(path,cells,drag,shear):
    functions={'vx':{'type':'ParsedFunction','expression':"'pi*sin(pi*x)^2*sin(2*pi*y)'"},
        'vy':{'type':'ParsedFunction','expression':"'-pi*sin(2*pi*x)*sin(pi*y)^2'"},
        'pressure':{'type':'ParsedFunction','expression':"'cos(2*pi*x)*cos(2*pi*y)'"}}
    # div(v)=0, hence div(2 dev sym grad(v)) = Laplacian(v).
    vx='pi*sin(pi*x)^2*sin(2*pi*y)';vy='-pi*sin(2*pi*x)*sin(pi*y)^2'
    lapx='2*pi^3*(2*cos(2*pi*x)-1)*sin(2*pi*y)'
    lapy='-2*pi^3*sin(2*pi*x)*(2*cos(2*pi*y)-1)'
    for axis,v,lap,grad in [('x',vx,lapx,'-2*pi*sin(2*pi*x)*cos(2*pi*y)'),('y',vy,lapy,'-2*pi*cos(2*pi*x)*sin(2*pi*y)')]:
        functions['body_'+axis]={'type':'ParsedFunction','expression':f"'-({MU*shear})*({lap})+({MU*drag})*({v})+({grad})'"}
    variables={'vx':{'order':'SECOND'},'vy':{'order':'SECOND'},'pressure':{},'pressure_cell':{'family':'MONOMIAL','order':'CONSTANT'},
               'pressure_mean':{'family':'SCALAR','order':'FIRST'},'enrichment_mean':{'family':'SCALAR','order':'FIRST'}}
    aux={'zero':{},'disp':{'order':'SECOND'},'d':{'initial_condition':1}}
    mats={'energy':{'type':'ADReferenceDamageEnergy','displacements':"'disp disp'",'damage':'d','pressure_w':'pressure','pressure_enrichment':'pressure_cell','gas_saturation':'zero',
        'G':"'0 0'",'K':"'0 0'",'K_s':"'1 1'",'reference_fraction':"'0 0'",'reference_density':"'1 1 1 1'",'fluid_bulk':"'0 0'",'toughness':"'.04 .06'",'length':"'.6 .8'",'degradation_shape':"'1.01 1.01'"},
        'scales':{'type':'ADGenericConstantMaterial','prop_names':"'mms_drag mms_shear kr sensitivity porosity'",'prop_values':f"'{drag} {shear} 1 0 1'"},
        'flow':{'type':'ADFractureFluidBalance','phase':'w','velocity':"'vx vy'",'solid_velocity':"'zero zero'",'damage':'d',
            'mass_property':'fracture_water_reference_mass','fraction_property':'fracture_water_fraction','fraction_gradient_property':'fracture_water_fraction_gradient','pressure_property':'fracture_pressure_w',
            'viscosity':MU,'permeability':1,'include_inertia':'false','drag_weight':'mms_drag','shear_weight':'mms_shear'},
        'scale':{'type':'ReferenceEGBrinkmanTransport','prefix':'eg','density':'fracture_intrinsic_density_w','porosity':'porosity','phase_fraction':'fracture_water_fraction',
            'relative_permeability':'kr','log_mobility_sensitivity':'sensitivity','negative_volume_flux':'fracture_volume_gradient_w',
            'viscosity':MU,'permeability':1,'drag_weight':'mms_drag','shear_weight':'mms_shear'},
        'pressure_error':{'type':'ADParsedMaterial','property_name':'pressure_error','coupled_variables':"'pressure pressure_cell'",'functor_names':'exactp','functor_symbols':'exactp','expression':"'(pressure+pressure_cell-exactp)^2'"}}
    mats.pop('pressure_error')
    mats['exactp']={'type':'ADGenericFunctionMaterial','prop_names':'exactp','prop_values':'pressure'}
    mats['pressure_error']={'type':'ADParsedMaterial','property_name':'pressure_error','coupled_variables':"'pressure pressure_cell'",'material_property_names':'exactp','expression':"'(pressure+pressure_cell-exactp)^2'"}
    mats['exact_body']={'type':'ADGenericFunctionMaterial','prop_names':"'bodyx bodyy'",'prop_values':"'body_x body_y'"}
    mats['body_power']={'type':'ADParsedMaterial','property_name':'body_power','coupled_variables':"'vx vy'",'material_property_names':"'bodyx bodyy'",'expression':"'vx*bodyx+vy*bodyy'"}
    mats['drag_power']={'type':'ADParsedMaterial','property_name':'drag_power','coupled_variables':"'vx vy'",'expression':f"'{MU*drag}*(vx^2+vy^2)'"}
    kernels={};faces={};bcs={};posts={};scalars={}
    for name,prop in [('body_power','body_power'),('drag_power','drag_power'),('heating','fracture_viscous_dissipation_w')]:
        posts[name]={'type':'ADElementIntegralMaterialProperty','mat_prop':prop}
    for i,axis in enumerate(('x','y')):
        var='v'+axis
        kernels[var]={'type':'ADFractureWeakBalance','variable':var,'local':f'fracture_momentum_local_w_{i}','gradient':f'fracture_momentum_gradient_w_{i}'}
        kernels['body_'+axis]={'type':'ADBodyForce','variable':var,'function':'body_'+axis}
        faces[var]={'type':'ADFracturePressureFractionFace','variable':var,'component':i,'pressure':'fracture_pressure_w','fraction':'fracture_water_fraction'}
        bcs[var]={'type':'FunctionDirichletBC','variable':var,'boundary':"'left right top bottom'",'function':var}
        posts['error_'+var]={'type':'ElementL2Error','variable':var,'function':var}
    kernels['mass']={'type':'ADFractureWeakBalance','variable':'pressure','gradient':'fracture_mass_gradient_w'}
    faces['mass']={'type':'ADEGPhaseMassFlux','variable':'pressure_cell','negative_mass_flux':'fracture_mass_gradient_w','pressure':'fracture_pressure_w','mobility':'eg_mobility'}
    for var in ('pressure','pressure_cell'):kernels['mean_'+var]={'type':'ScalarLagrangeMultiplier','variable':var,'lambda':'pressure_mean'}
    kernels['enrichment_mean']={'type':'ScalarLagrangeMultiplier','variable':'pressure_cell','lambda':'enrichment_mean'}
    posts['total_pressure']={'type':'ADElementIntegralMaterialProperty','mat_prop':'fracture_pressure_w'}
    posts['enrichment']={'type':'ElementIntegralVariablePostprocessor','variable':'pressure_cell'}
    for name,post in [('pressure_mean','total_pressure'),('enrichment_mean','enrichment')]:
        scalars[name]={'type':'AverageValueConstraint','variable':name,'pp_name':post,'value':0}
        posts[post]['execute_on']="'INITIAL LINEAR TIMESTEP_END'"
    posts['pressure_error']={'type':'ADElementIntegralMaterialProperty','mat_prop':'pressure_error'}
    for v in posts.values():v.setdefault('execute_on',"'INITIAL TIMESTEP_END'")
    text=f'[Mesh]\n  type = GeneratedMesh\n  dim = 2\n  nx = {cells}\n  ny = {cells}\n  elem_type = QUAD9\n[]\n'
    for title,objects in (('Variables',variables),('AuxVariables',aux),('Functions',functions),('Materials',mats),('Kernels',kernels),('DGKernels',faces),('ScalarKernels',scalars),('BCs',bcs),('Postprocessors',posts)):
        text+=section(title,[block(n,p) for n,p in objects.items()])
    text+='[Executioner]\n  type = Steady\n  solve_type = NEWTON\n  nl_abs_tol = 1e-11\n  petsc_options_iname = \'-ksp_type -pc_type -pc_factor_mat_solver_type\'\n  petsc_options_value = \'preonly lu mumps\'\n  [Quadrature]\n    order = SEVENTH\n  []\n[]\n[Outputs]\n  csv = true\n  exodus = true\n[]\n';path.write_text(text)


def audit_faces(base,n,drag,shear,row):
    with Dataset(base.with_suffix('.e')) as mesh:
        names=list(chartostring(mesh['name_nod_var'][:]));en=list(chartostring(mesh['name_elem_var'][:]))
        conn=np.asarray(mesh['connect1'][:])-1
        x=np.asarray(mesh['coordx'][:])[conn];y=np.asarray(mesh['coordy'][:])[conn]
        vx=np.asarray(mesh[f'vals_nod_var{names.index("vx")+1}'][-1])[conn]
        vy=np.asarray(mesh[f'vals_nod_var{names.index("vy")+1}'][-1])[conn]
        p=np.asarray(mesh[f'vals_elem_var{en.index("pressure_cell")+1}eb1'][-1])
        scalars=list(chartostring(mesh['name_glo_var'][:]))
        values=np.asarray(mesh['vals_glo_var'][-1])
        mean=values[scalars.index('pressure_mean')];split=values[scalars.index('enrichment_mean')]
    h=1/n;mobility=1/(MU*drag+MU*shear*7/(3*h*h))
    grid={};residual=[]
    for e in range(len(conn)):
        i=int(round(x[e].min()/h));j=int(round(y[e].min()/h));grid[i,j]=e
    work=0
    for (i,j),e in grid.items():
        balance=(mean+split)*h*h
        for axis,sign,neighbor in [('x',-1,(i-1,j)),('x',1,(i+1,j)),('y',-1,(i,j-1)),('y',1,(i,j+1))]:
            coord=x[e] if axis=='x' else y[e];other=y[e] if axis=='x' else x[e]
            trace=np.flatnonzero(np.isclose(coord,coord.min() if sign<0 else coord.max(),rtol=0,atol=1e-10))
            trace=trace[np.argsort(other[trace])];v=vx[e,trace] if axis=='x' else vy[e,trace]
            balance+=sign*h*np.dot([1,4,1],v)/6
            if neighbor in grid:
                jump=p[e]-p[grid[neighbor]];balance+=4*mobility*jump
                if sign>0:work+=4*mobility*jump**2
        residual.append(balance)
    defect=abs(row['body_power']-row['drag_power']-row['heating']-work)
    assert max(abs(np.array(residual)))<1e-9,residual
    assert defect<2e-9,(defect,row,work)
    return {'maximum_element_mass_residual':float(max(abs(np.array(residual)))),
            'numerical_pressure_work':float(work),'aggregate_power_defect':float(defect)}


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--cells',nargs='+',type=int,default=[4,8,16]);args=parser.parse_args()
    runtime=Path('.agent-runtime/reference-model/brinkman-eg-mms');runtime.mkdir(parents=True,exist_ok=True)
    out=Path('build/reference-model/brinkman-eg-mms');out.mkdir(parents=True,exist_ok=True);records=[]
    library=Path('moose_app/lib/libfour_phase_fracture-opt.so.0');before=hashlib.sha256(library.read_bytes()).hexdigest()
    for case,drag,shear in [('open',0,1),('blend',5,.4),('darcy',1,0)]:
        sequence=[]
        for n in args.cells:
            path=runtime/f'{case}-{n}.i';base=out/f'{case}-{n}';generate(path,n,drag,shear)
            with (runtime/f'{case}-{n}.log').open('w') as log:subprocess.run(['moose_app/four_phase_fracture-opt','--n-threads=1','-i',str(path),'Outputs/file_base='+str(base)],stdout=log,stderr=subprocess.STDOUT,check=True)
            row={k:float(v) for k,v in list(csv.DictReader(base.with_suffix('.csv').open()))[-1].items()}
            error=np.hypot(row['error_vx'],row['error_vy']);perror=np.sqrt(row['pressure_error'])
            ledger=audit_faces(base,n,drag,shear,row)
            record={'case':case,'cells_per_side':n,'velocity_L2_error':float(error),'pressure_L2_error':float(perror),'mean_pressure':row['total_pressure'],'mean_enrichment':row['enrichment'],'input_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),**ledger}
            assert abs(row['total_pressure'])<1e-9 and abs(row['enrichment'])<1e-9
            sequence.append(record);records.append(record);print(record,flush=True)
        if len(sequence)>1:
            assert sequence[-1]['velocity_L2_error']<sequence[0]['velocity_L2_error']/2,sequence
            assert sequence[-1]['pressure_L2_error']<sequence[0]['pressure_L2_error']/2,sequence
    assert before==hashlib.sha256(library.read_bytes()).hexdigest()
    Path('validation/evidence/reference-model/brinkman-eg-mms.json').write_text(json.dumps({'scope':'single incompressible fluid mixed Q2 velocity/EG pressure with prescribed constant physical flow weights; zero-drag Stokes, mixed Brinkman and zero-shear Darcy limits','cases':records,'library_sha256':before,'driver_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()},indent=2)+'\n')
    print('Passed mixed EG Brinkman manufactured convergence through both limits.')

if __name__=='__main__':main()
