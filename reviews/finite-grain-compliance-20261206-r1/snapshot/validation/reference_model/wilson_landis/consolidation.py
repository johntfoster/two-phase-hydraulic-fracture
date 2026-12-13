"""Single-water finite-material consolidation against an independent Biot series.

Figure 4's listed Poisson ratios require compressible water under the stated
Biot calibration; the incompressible-fluid caption cannot be matched with
positive porosity. This fixture matches its effective storage, explicitly.
"""
from pathlib import Path
import argparse,csv,hashlib,json,subprocess,sys
import numpy as np
from scipy.optimize import root
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from input_file import block,section
from model import Data,evaluate,properties


def parameters():
    G=1.;nu=.22;nuu=.26;B=.45;phi=.1
    K=2*G*(1+nu)/(3*(1-2*nu));Ku=2*G*(1+nuu)/(3*(1-2*nuu));Ks=K/(1-B)
    storage=B**2/(Ku-K);solid_storage=(B-phi)/Ks;Kfluid=phi/(storage-solid_storage)
    Cd=K+4*G/3;c=1/(storage+B*B/Cd)
    return dict(G=G,K=K,Ku=Ku,Ks=Ks,storage=storage,Kfluid=Kfluid,B=B,porosity=phi,Cd=Cd,diffusivity=c)


def reference(tau,params):
    n=np.arange(1500);odd=2*n+1
    factors=np.exp(-odd**2*np.pi**2*tau)
    pinit=params['B']/(params['storage']*params['Ku']+4*params['storage']/3)
    right=1-(1-pinit)*np.sum(4*(-1.)**n/(np.pi*odd)*factors)
    avg=1-(1-pinit)*np.sum(8/(np.pi**2*odd**2)*factors)
    settlement=(params['Ku']+4/3)/params['Cd']*(1-params['B']*avg)
    return settlement,right


def generate(path,cells=100,steps=60,p0=1e-4):
    par=parameters();L=200.;dtau=np.geomspace(1e-5,1.,steps)
    times=4*L*L/par['diffusivity']*dtau
    data=Data(G=np.array([1.,0.]),K=np.array([par['K'],0.]),Ks=np.array([par['Ks'],1.]),phi0=np.array([.9,0.]),rho0=np.ones(4),fluid_bulk=np.array([0.,par['Kfluid']]),Gc=np.zeros(2),capillary_offset=0,capillary_curvature=0)
    def residual(state):
        F=np.diag([state[0],1.,1.]);vals=properties(F,0.,np.zeros(3),state[1],0.,data)
        return [vals['fracture_P00']+p0,(vals['fracture_water_reference_mass']-.1)]
    solution=root(residual,[1-p0/(par['Ku']+4/3),p0*.2145],tol=1e-9)
    assert np.max(abs(solution.fun))<1e-10,solution
    stretch,pinitial=solution.x;uinitial=(stretch-1)*(0-L)
    variables={'u':{'order':'SECOND'},'vs':{'order':'SECOND'},'q':{'order':'SECOND'},'pw':{'initial_condition':pinitial},'pressure_cell':{'family':'MONOMIAL','order':'CONSTANT'},'pressure_gauge':{'family':'SCALAR','order':'FIRST'}}
    aux={'damage':{}}
    functions={'initial_u':{'type':'ParsedFunction','expression':f"'{stretch-1:.17g}*(x-{L})'"},'load':{'type':'ConstantFunction','value':p0}}
    materials={'active':{'type':'ADReferenceDamageEnergy','displacements':'u','damage':'damage','pressure_w':'pw','pressure_enrichment':'pressure_cell',
        'G':"'1 0'",'K':f"'{par['K']} 0'",'K_s':f"'{par['Ks']} 1'",'reference_fraction':"'.9 0'",'reference_density':"'1 1 1 1'",'fluid_bulk':f"'0 {par['Kfluid']}'",'toughness':"'0 0'",'length':"'2 2'",'degradation_shape':"'1.01 1.01'"},
        'flow':{'type':'ADFractureFluidBalance','phase':'w','velocity':'q','solid_velocity':'vs','damage':'damage','mass_property':'fracture_water_reference_mass','fraction_property':'fracture_water_fraction','fraction_gradient_property':'fracture_water_fraction_gradient','pressure_property':'fracture_pressure_w','viscosity':1,'permeability':1,'relative_volume_flux_form':'true','include_inertia':'false'}}
    kernels={'kinematics':{'type':'ADFractureSolidKinematics','variable':'u','solid_velocity':'vs'},'aggregate':{'type':'ADFractureMixtureMomentum','variable':'vs','component':0,'fluid_phases':'w','include_inertia':'false'},
        'flow':{'type':'ADFractureWeakBalance','variable':'q','local':'fracture_momentum_local_w_0','gradient':'fracture_momentum_gradient_w_0'},
        'pressure_mass':{'type':'ADFractureWeakBalance','variable':'pw','local':'fracture_water_mass_rate','gradient':'fracture_mass_gradient_w'},
        'pressure_cell_mass':{'type':'ADFractureWeakBalance','variable':'pressure_cell','local':'fracture_water_mass_rate'},
        'pressure_gauge':{'type':'ScalarLagrangeMultiplier','variable':'pressure_cell','lambda':'pressure_gauge'}}
    materials['transport_constants']={'type':'ADGenericConstantMaterial','prop_names':"'kr log_sensitivity'",'prop_values':"'1 0'"}
    materials['transport']={'type':'ReferenceEGBrinkmanTransport','prefix':'eg_w','density':'fracture_intrinsic_density_w',
        'porosity':'fracture_water_fraction','phase_fraction':'fracture_water_fraction','relative_permeability':'kr',
        'log_mobility_sensitivity':'log_sensitivity','negative_volume_flux':'fracture_volume_gradient_w','viscosity':1,'permeability':1}
    faces={'mass':{'type':'ADEGPhaseMassFlux','variable':'pressure_cell','negative_mass_flux':'fracture_mass_gradient_w','pressure':'fracture_pressure_w','mobility':'eg_w_mobility'}}
    bcs={v:{'type':'DirichletBC','variable':v,'boundary':'right','value':0} for v in ('u','vs','q')}
    for v in ('vs','q'):bcs['traction_'+v]={'type':'ADFractureReservoirTraction','variable':v,'component':0,'boundary':'left','pressure':'load'}
    for v in ('pw','pressure_cell'):bcs['open_'+v]={'type':'ADEGPhaseReservoirMassFlux','variable':v,'negative_mass_flux':'fracture_mass_gradient_w','pressure':'fracture_pressure_w','mobility':'eg_w_mobility','reservoir_pressure':'load','boundary':'left'}
    post={'pressure_right':{'type':'ADSideAverageMaterialProperty','property':'fracture_pressure_w','boundary':'right'},'surface_displacement':{'type':'PointValue','variable':'u','point':"'0 0 0'"},'water_mass':{'type':'ADElementIntegralMaterialProperty','mat_prop':'fracture_water_reference_mass'},
        'integral_pressure_cell':{'type':'ElementIntegralVariablePostprocessor','variable':'pressure_cell','execute_on':"'INITIAL LINEAR TIMESTEP_END'"}}
    post['water_outflow']={'type':'ReferenceEGReservoirOutflow','boundary':'left','negative_mass_flux':'fracture_mass_gradient_w','pressure':'fracture_pressure_w','mobility':'eg_w_mobility','reservoir_pressure':'load'}
    for p in post.values():p.setdefault('execute_on',"'INITIAL TIMESTEP_END'")
    text=f'[Mesh]\n  type = GeneratedMesh\n  dim = 1\n  nx = {cells}\n  xmax = {L}\n  elem_type = EDGE3\n[]\n'
    for title,entries in (('Variables',variables),('AuxVariables',aux),('Functions',functions),('ICs',{'initial':{'type':'FunctionIC','variable':'u','function':'initial_u'}}),('Materials',materials),('Kernels',kernels),('DGKernels',faces),('ScalarKernels',{'gauge':{'type':'AverageValueConstraint','variable':'pressure_gauge','pp_name':'integral_pressure_cell','value':0}}),('BCs',bcs),('Postprocessors',post)):
        text+=section(title,[block(k,v) for k,v in entries.items()])
    text+=f'''[Executioner]
  type = Transient
  scheme = implicit-euler
  solve_type = NEWTON
  dt = {times[0]}
  end_time = {times[-1]}
  nl_abs_tol = 1e-12
  nl_rel_tol = 1e-9
  nl_max_its = 15
  [Quadrature]
    order = FIFTH
  []
  petsc_options_iname = '-ksp_type -pc_type -pc_factor_mat_solver_type'
  petsc_options_value = 'preonly lu mumps'
  [TimeStepper]
    type = FractureTimeSequenceStepper
    time_sequence = '0 {' '.join(map(str,times))}'
  []
[]
[Outputs]
  csv = true
  exodus = true
[]
'''
    path.write_text(text)
    return dict(par,L=L,pressure_load=p0,initial_stretch=stretch,initial_pressure=pinitial,initial_displacement=uinitial,cells=cells,steps=steps)


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--cells',type=int,default=100);parser.add_argument('--steps',type=int,default=60);parser.add_argument('--analyze-only',action='store_true');args=parser.parse_args()
    name=f'consolidation-eg-explicit-n{args.cells}-t{args.steps}';runtime=Path('.agent-runtime/reference-model/wilson-landis');runtime.mkdir(parents=True,exist_ok=True);output=Path('build/reference-model/wilson-landis');output.mkdir(parents=True,exist_ok=True);path=runtime/(name+'.i');base=output/name
    par=generate(path,args.cells,args.steps)
    execution_path=base.with_suffix('.execution.json');library=Path('moose_app/lib/libfour_phase_fracture-opt.so.0')
    if not args.analyze_only:
      execution={'input_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'library_sha256':hashlib.sha256(library.read_bytes()).hexdigest(),
          'app_sha256':hashlib.sha256(Path('moose_app/four_phase_fracture-opt').read_bytes()).hexdigest()}
      with (runtime/(name+'.log')).open('w') as log:result=subprocess.run(['moose_app/four_phase_fracture-opt','--n-threads=1','-i',str(path),'Outputs/file_base='+str(base)],stdout=log,stderr=subprocess.STDOUT)
      execution['exit_code']=result.returncode;execution['library_unchanged_during_run']=execution['library_sha256']==hashlib.sha256(library.read_bytes()).hexdigest()
      execution_path.write_text(json.dumps(execution,indent=2)+'\n')
      if result.returncode:raise RuntimeError(str(runtime/(name+'.log')))
    execution=json.loads(execution_path.read_text())
    assert execution['exit_code']==0 and execution['library_unchanged_during_run']
    assert execution['input_sha256']==hashlib.sha256(path.read_bytes()).hexdigest(),'Existing output does not belong to the generated input'
    records=[]
    history=list(csv.DictReader(base.with_suffix('.csv').open()))
    times=np.array([float(r['time']) for r in history]);mass=np.array([float(r['water_mass']) for r in history]);outflow=np.array([float(r['water_outflow']) for r in history])
    mass_defect=float(np.max(abs(mass[1:]-mass[0]+np.cumsum(np.diff(times)*outflow[1:]))));assert mass_defect<1e-7,mass_defect
    for row in history:
        t=float(row['time']);tau=par['diffusivity']*t/(4*par['L']**2)
        if not t:continue
        uref,pref=reference(tau,par);unorm=float(row['surface_displacement'])/(par['pressure_load']*par['L']/(par['Ku']+4/3));pnorm=float(row['pressure_right'])/par['pressure_load']
        records.append({'tau':tau,'settlement':unorm,'reference_settlement':uref,'pressure':pnorm,'reference_pressure':pref,'settlement_error':abs(unorm-uref),'pressure_error':abs(pnorm-pref)})
    receipt={'scope':'explicit reservoir surface; single-solid/single-water finite model, parent centered EG with pressure penalty and Q2 displacement; matches listed Biot storage via compressible water, not the inconsistent incompressible caption','parameters':par,'records':records,'input_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'library_sha256':execution['library_sha256'],'app_sha256':execution['app_sha256'],'maximum_global_water_mass_defect':mass_defect,'driver_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    Path('validation/evidence/reference-model/'+name+'.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print('Completed explicit consolidation; max u/p errors:',max(r['settlement_error'] for r in records),max(r['pressure_error'] for r in records))

if __name__=='__main__':main()
