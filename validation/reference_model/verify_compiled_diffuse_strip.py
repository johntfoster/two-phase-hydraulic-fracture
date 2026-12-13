"""Compiled active intrinsic-shear row against the independent diffuse-strip BVP.

Prescribed current fractions, damage weights, identity deformation and constant
pressure gradient isolate the flow closure. The weights are prescribed at
quadrature, so this does not test damage interpolation or solid equilibrium.
"""
from pathlib import Path
from dataclasses import asdict
import argparse,csv,hashlib,json
import numpy as np
from netCDF4 import Dataset,chartostring
from input_file import block,section
from diffuse_brinkman_strip import Strip,solve
import mpi_case_runner


def deck(path,case,cells,boundary_flux):
    H=case.half_width_over_length*case.length
    exponent=np.log((case.shape-1)/case.shape)
    drag=f'{case.shape:.17g}*(1-exp(({exponent:.17g})*(1-exp(-abs(x)/{case.length:.17g}))^2))'
    functions={'drag':dict(type='ParsedFunction',expression="'"+drag+"'"),
        'shear':dict(type='ParsedFunction',expression="'1-("+drag+")'"),
        'damage':dict(type='ParsedFunction',expression=f"'exp(-abs(x)/{case.length:.17g})'")}
    aux={'zero':dict(initial_condition=0),'damage':dict()}
    materials={
        'constants':dict(type='ADGenericConstantMaterial',prop_names="'fracture_J fraction mass pressure kr'",
            prop_values=f"'1 {case.fraction:.17g} {1000*case.fraction:.17g} 0 {case.relative_permeability:.17g}'"),
        'inverse':dict(type='ADGenericConstantRankTwoTensor',tensor_name='fracture_F_inverse',tensor_values="'1 0 0 0 1 0 0 0 1'"),
        'fraction_gradient':dict(type='ADGenericFunctionVectorMaterial',prop_names='fraction_gradient',prop_values="'0 0 0'"),
        'weights':dict(type='ADGenericFunctionMaterial',prop_names="'fracture_drag_weight fracture_shear_weight'",prop_values="'drag shear'"),
        'flow':dict(type='ADFractureFluidBalance',phase='w',velocity="'zero q'",solid_velocity="'zero zero'",damage='damage',
            mass_property='mass',fraction_property='fraction',fraction_gradient_property='fraction_gradient',pressure_property='pressure',
            viscosity=case.viscosity,permeability=case.permeability,relative_permeability='kr',relative_volume_flux_form='true',include_inertia='false',
            mean_pressure_gradient=f"'0 {-case.pressure_gradient_magnitude:.17g} 0'"),
        'drag_power':dict(type='ADParsedMaterial',property_name='drag_power',coupled_variables='q',
            material_property_names='fracture_flow_drag_coefficient_w',expression="'fracture_flow_drag_coefficient_w*q^2'"),
        'pressure_power':dict(type='ADParsedMaterial',property_name='pressure_power',coupled_variables='q',expression=f"'{case.pressure_gradient_magnitude:.17g}*q'")}
    post={'flux':dict(type='ElementIntegralVariablePostprocessor',variable='q')}
    for name,prop in [('shear','fracture_viscous_dissipation_w'),('drag','drag_power'),('pressure_power','pressure_power')]:
        post[name]=dict(type='ADElementIntegralMaterialProperty',mat_prop=prop)
    for end in ['left','right']:
        post['tau_'+end]=dict(type='ADSideAverageMaterialProperty',property='fracture_viscous_piola_w',component="'1 0'",boundary=end)
    text=f'[Mesh]\n  type = GeneratedMesh\n  dim = 1\n  nx = {cells}\n  xmin = {-H:.17g}\n  xmax = {H:.17g}\n  elem_type = EDGE3\n[]\n'
    entries=[('Variables',{'q':dict(order='SECOND')}),('AuxVariables',aux),('Functions',functions),
        ('ICs',{'damage':dict(type='FunctionIC',variable='damage',function='damage')}),('Materials',materials),
        ('Kernels',{'momentum':dict(type='ADFractureWeakBalance',variable='q',local='fracture_momentum_local_w_1',gradient='fracture_momentum_gradient_w_1')}),
        ('BCs',{end:dict(type='DirichletBC',variable='q',boundary=end,value=boundary_flux) for end in ['left','right']}),('Postprocessors',post)]
    for title,values in entries:text+=section(title,[block(name,value) for name,value in values.items()])
    text+='''[Executioner]
  type = Steady
  solve_type = NEWTON
  nl_abs_tol = 1e-10
  nl_rel_tol = 1e-12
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
    path.write_text(text)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--name',required=True);p.add_argument('--app',required=True)
    p.add_argument('--cells',nargs='+',type=int,default=[512,1024,2048]);a=p.parse_args()
    E=Path('validation/evidence/reference-model');out=E/(a.name+'.json');assert not out.exists()
    runtime=Path('.agent-runtime/reference-model')/a.name;runtime.mkdir(parents=True,exist_ok=False)
    case=Strip();solution,reference=solve(case);w=case.scale
    qscale=case.fraction*case.pressure_gradient_magnitude*w*w/case.viscosity
    boundary_flux=qscale*solution.y[0,-1]
    mpi_case_runner.RANKS=1;records=[];paths=[Path(__file__),Path(__file__).with_name('diffuse_brinkman_strip.py'),Path(mpi_case_runner.__file__)]
    for cells in a.cells:
        name=a.name+'-n'+str(cells);input_path=runtime/('n'+str(cells)+'.i');deck(input_path,case,cells,boundary_flux)
        base=Path('build/reference-model')/name
        run=mpi_case_runner.run(Path(a.app).resolve(),input_path,base,runtime,name,
            dict(stage='fixed_state_diffuse_strip',parameters_SI=asdict(case),cells=cells,mpi_entrypoint_source=str(Path(__file__).resolve()),
                pressure_and_saturation_balances_solved=False,weights_prescribed_at_quadrature=True))
        row={key:float(value) for key,value in list(csv.DictReader(base.with_suffix('.csv').open()))[-1].items()}
        with Dataset(base.with_suffix('.e')) as f:
            x=np.asarray(f['coordx'][:]);names=list(chartostring(f['name_nod_var'][:]))
            q=np.asarray(f[f'vals_nod_var{names.index("q")+1}'][-1])
        expected=qscale*solution.sol(abs(x)/w)[0]
        velocity_error=float(np.max(abs(q-expected))/np.max(abs(expected)))
        flux_error=abs(row['flux']-reference['volume_flux_per_thickness_m2_s'])/reference['volume_flux_per_thickness_m2_s']
        boundary=(row['tau_right']-row['tau_left'])*boundary_flux/case.fraction
        weak=row['shear']+row['drag']-row['pressure_power']-boundary
        weak_error=abs(weak)/max(abs(row['pressure_power']),row['shear']+row['drag'],abs(boundary),1e-30)
        records.append(dict(cells=cells,reference_normal_spacing_m=2*reference['half_width_m']/cells,
            relative_profile_error=velocity_error,relative_integrated_flux_error=flux_error,relative_weak_work_error=weak_error,
            compiled_volume_flux_per_thickness_m2_s=row['flux'],execution_receipt=name))
        paths += [E/(name+'.json'),input_path,base.with_suffix('.e'),base.with_suffix('.csv')]
        print(cells,velocity_error,flux_error,weak_error,flush=True)
    passed=bool(records[-1]['relative_profile_error']<2e-5 and records[-1]['relative_integrated_flux_error']<2e-6
        and max(r['relative_weak_work_error'] for r in records)<2e-8
        and all(right['relative_integrated_flux_error']<left['relative_integrated_flux_error'] for left,right in zip(records[:-1],records[1:])))
    out.write_text(json.dumps(dict(scope=__doc__,passed=passed,records=records,reference=reference,
        mechanical_aperture_or_propagation_verified=False,item9='outstanding',
        bindings={str(path):hashlib.sha256(path.read_bytes()).hexdigest() for path in paths}),indent=2)+'\n');print(out,passed)
    assert passed,'Retain failed diffuse-strip comparison; refine without relaxing its gates.'


if __name__=='__main__':main()
