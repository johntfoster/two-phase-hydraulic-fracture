"""Fresh Wilson–Landis Figs. 2/3 fixed-strip flow with the sole active material."""
from pathlib import Path
import argparse,csv,hashlib,json,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from input_file import block,section


def generate(path,h,opening,scaled,permeability=1e-14,critical_stretch=1.0001):
    width=200.;center=100.;left=center-h/2;right=center+h/2;kappa=permeability
    # Fine grid covers the diffuse zone; coarsening occurs only in the far matrix.
    fine=8.;outside=(width-h)/2-fine
    dx=[outside,fine,h,fine,outside];ix=[20,round(fine/h),1,round(fine/h),20]
    mesh={'domain':{'type':'CartesianMeshGenerator','dim':1,'dx':"'"+' '.join(map(str,dx))+"'",'ix':"'"+' '.join(map(str,ix))+"'"},
        'quadratic':{'type':'ElementOrderConversionGenerator','input':'domain','conversion_type':'SECOND_ORDER'}}
    aux={'disp':{'order':'SECOND'},'damage':{},'pw':{},'zero':{},'volume_flux':{'family':'MONOMIAL','order':'CONSTANT'}}
    functions={'opening':{'type':'ParsedFunction','expression':f"'{opening}*min(1,max(0,(x-{left})/{h}))'"},
        'damage':{'type':'ParsedFunction','expression':f"'exp(-max(0,abs(x-{center})-{h/2})/2)'"}}
    energy={'type':'ADReferenceDamageEnergy','displacements':'disp','damage':'damage','pressure_w':'pw',
        'G':"'.375 0'",'K':"'.625 0'",'K_s':"'10 1'",'reference_fraction':"'.8 0'",'reference_density':"'1 1 1 1'",'fluid_bulk':"'0 0'",'toughness':"'0 0'",'length':"'2 2'",'degradation_shape':"'1.01 1.01'"}
    flow={'type':'ADFractureFluidBalance','phase':'w','velocity':"'zero q'",'solid_velocity':"'zero zero'",'damage':'damage','mass_property':'fracture_water_reference_mass',
        'fraction_property':'fracture_water_fraction','fraction_gradient_property':'fracture_water_fraction_gradient','pressure_property':'fracture_pressure_w','viscosity':1,'permeability':kappa,
        'include_inertia':'false','relative_volume_flux_form':'true','brinkman_shear':'wilson_landis_flux_gradient','wilson_landis_drag_exponent':4,'mean_pressure_gradient':"'0 -1 0'",
        'minimum_open_stretch':critical_stretch if scaled else 0,'smooth_viscosity_scaling':str(scaled).lower()}
    sections=(('Mesh',mesh),('Variables',{'q':{'order':'SECOND','initial_condition':kappa}}),('AuxVariables',aux),('Functions',functions),
        ('ICs',{'opening':{'type':'FunctionIC','variable':'disp','function':'opening'},'damage':{'type':'FunctionIC','variable':'damage','function':'damage'}}),
        ('Materials',{'active':energy,'flow':flow}),('Kernels',{'momentum':{'type':'ADFractureWeakBalance','variable':'q','local':'fracture_momentum_local_w_1','gradient':'fracture_momentum_gradient_w_1'}}),
        ('BCs',{'farfield':{'type':'DirichletBC','variable':'q','boundary':"'0 1'",'value':kappa}}),
        ('AuxKernels',{'volume_flux':{'type':'ADMaterialRealVectorValueAux','variable':'volume_flux','property':'fracture_volume_gradient_w','factor':-1,'component':1,'execute_on':"'INITIAL TIMESTEP_END'"}}),
        ('Postprocessors',{'flow':{'type':'ElementIntegralVariablePostprocessor','variable':'volume_flux'}}),
        ('VectorPostprocessors',{'profile':{'type':'LineValueSampler','variable':"'q damage disp'",'start_point':"'96 0 0'",'end_point':"'104 0 0'",'sort_by':'x','num_points':801,'execute_on':'TIMESTEP_END'}}))
    text=''.join(section(title,[block(k,v) for k,v in entries.items()]) for title,entries in sections)
    text+='''[Executioner]
  type = Steady
  solve_type = NEWTON
  nl_abs_tol = 1e-10
  nl_rel_tol = 1e-10
  petsc_options_iname = '-ksp_type -pc_type -pc_factor_mat_solver_type'
  petsc_options_value = 'preonly lu mumps'
  [Quadrature]
    order = FIFTH
  []
[]
[Outputs]
  csv = true
[]
'''
    if kappa>=1e-6:text=text.replace('nl_abs_tol = 1e-10','nl_abs_tol = 1e-8')
    path.write_text(text)


def run(case):
    h,opening,scaled=case[:3];kappa,critical=case[3:] if len(case)>3 else (1e-14,1.0001)
    name=f'h{h:g}-a{opening:g}-'+('scaled' if scaled else 'unscaled')
    if len(case)>3:name+=f'-k{kappa:g}-c{critical:g}'
    runtime=Path('.agent-runtime/reference-model/wilson-landis/strip');runtime.mkdir(parents=True,exist_ok=True)
    output=Path('build/reference-model/wilson-landis/strip');output.mkdir(parents=True,exist_ok=True)
    path=runtime/(name+'.i');generate(path,h,opening,scaled,kappa,critical)
    with (runtime/(name+'.log')).open('w') as log:
        result=subprocess.run(['moose_app/four_phase_fracture-opt','--n-threads=1','-i',str(path),'Outputs/file_base='+str(output/name)],stdout=log,stderr=subprocess.STDOUT)
    if result.returncode:raise RuntimeError(str(runtime/(name+'.log')))
    row=list(csv.DictReader((output/(name+'.csv')).open()))[-1];flow=float(row['flow']);slit=opening**3/12
    return {'h':h,'opening':opening,'scaled':scaled,'permeability':kappa,'critical_stretch':critical,'volume_flow':flow,'discrete_slit_reference':slit,'darcy_matrix_reference':200e-14,
        'relative_difference_from_slit':abs(flow-slit)/slit if slit else None,'input_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'output_base':str(output/name)}


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--smoke',action='store_true');parser.add_argument('--profiles',action='store_true');args=parser.parse_args()
    cases=[(.5,a,s) for a in (.001,.1,1.) for s in (False,True)] if args.smoke else [(h,a,s) for h in (.5,.25,.125) for a in (0.,2.5e-5,1e-4,.0003,.001,.01,.1,.5,1.,2.,10.,50.,250.) for s in (False,True)]
    if args.profiles:cases=[(.25,a,True,.001,1.002) for a in (.01,2.)]
    with ThreadPoolExecutor(max_workers=2) as pool:records=list(pool.map(run,cases))
    receipt={'scope':'fixed-strip counterparts to Wilson–Landis Figures 2 and 3, prescribed localized quadratic displacement, shared damage fixed; matched flux-gradient flow, not active intrinsic shear; sole finite material retained','material':'ADReferenceDamageEnergy','reference_width':200,'ell0':1,'critical_stretch':1.002 if args.profiles else 1.0001,'matrix_permeability':.001 if args.profiles else 1e-14,'parameter_scope':'Profile permeability, aperture and cutoff reconstruct the plotted profiles; the fixed-strip caption does not specify all cutoff data. These are explicit comparison assumptions.','darcy_exponent':4,'records':records,'library_sha256':hashlib.sha256(Path('moose_app/lib/libfour_phase_fracture-opt.so.0').read_bytes()).hexdigest()}
    name='fixed-strip-profiles' if args.profiles else 'fixed-strip-smoke' if args.smoke else 'fixed-strip'
    Path('validation/evidence/reference-model/'+name+'.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print('Completed fresh fixed-strip cases:',len(records))

if __name__=='__main__':main()
