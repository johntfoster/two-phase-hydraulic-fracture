"""Closed curved-boundary gas/water transport with parent centered EG/EV.

Both phases are fixed present. Solids are fixed absent and deformation is
prescribed as identity. Finite fluid bulk moduli are the default; a separate
incompressible uniform-saturation limit permits a pure-water comparison.
"""
from pathlib import Path
import argparse
import hashlib
import json
import os
import subprocess
import sys
import time
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from input_file import block, section
from circular_mesh import quarter_disk


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def generate(path, mesh, dt=.01, end=.03, amplitude=.02, incompressible=False, jacobian=False):
    boundary = "'outer symmetry_x symmetry_y'"
    variables = {f'v{f}{a}': dict(order='SECOND', block='domain') for f in ['g', 'w'] for a in ['x', 'y']}
    variables.update(pw=dict(block='domain'), sg=dict(block='domain'))
    for v in ['pressure_cell', 'saturation_cell']:
        variables[v] = dict(family='MONOMIAL', order='CONSTANT', block='domain')
    for f in ['g', 'w']:
        variables['reaction_'+f] = dict(family='MONOMIAL', order='CONSTANT', block=10)
    gauges = [('pressure_cell', 'pressure_gauge'), ('saturation_cell', 'saturation_gauge')]
    if incompressible:
        gauges.append(('pw', 'pressure_mean_gauge'))
    for _, g in gauges:
        variables[g] = dict(family='SCALAR', order='FIRST')
    aux = dict(zero=dict(order='SECOND', block='domain'), d=dict(initial_condition=1, block='domain'),
               cell_h=dict(family='MONOMIAL', order='CONSTANT', block='domain'))
    functions = dict(fx=dict(type='ParsedFunction', expression="'-.01*y/16'"),
                     fy=dict(type='ParsedFunction', expression="'.01*x/16'"),
                     saturation=dict(type='ParsedFunction', expression=f"'.25+{amplitude}*(1-(x*x+y*y)/256)^2'"))
    materials = dict(active=dict(type='ADReferenceDamageEnergy', block='domain', displacements="'zero zero'", damage='d',
        pressure_w='pw', pressure_enrichment='pressure_cell', gas_saturation='sg', saturation_enrichment='saturation_cell',
        G="'0 0'", K="'0 0'", K_s="'1 1'", reference_fraction="'0 0'", reference_density="'1 1 1 1'",
        fluid_bulk="'0 0'" if incompressible else "'1 10'", toughness="'0 0'", length="'1 1'",
        degradation_shape="'1.01 1.01'", capillary_offset=0, capillary_curvature=.1),
        constants=dict(type='ADGenericConstantMaterial', block='domain', prop_names="'one zero_property'", prop_values="'1 0'"),
        boundary_marker=dict(type='GenericConstantMaterial', block=10, prop_names='unused_boundary_marker', prop_values=0))
    kernels = {}; faces = {}; bcs = {}; post = {}; auxkernels = {}
    for f, kind, mu in [('g', 'gas', .2), ('w', 'water', 1.)]:
        fraction = f'fracture_{kind}_fraction'
        materials['flow_'+f] = dict(type='ADFractureFluidBalance', block='domain', phase=f, velocity=f"'v{f}x v{f}y'",
            solid_velocity="'zero zero'", damage='d', mass_property=f'fracture_{kind}_reference_mass', fraction_property=fraction,
            fraction_gradient_property=f'fracture_{kind}_fraction_gradient', pressure_property='fracture_pressure_'+f,
            viscosity=mu, permeability=1, include_inertia='false')
        materials['transport_'+f] = dict(type='ReferenceEGBrinkmanTransport', block='domain', prefix='eg_'+f,
            density='fracture_intrinsic_density_'+f, porosity='one', phase_fraction=fraction, relative_permeability='one',
            log_mobility_sensitivity='zero_property', negative_volume_flux='fracture_volume_gradient_'+f, viscosity=mu, permeability=1)
        for i, a in enumerate(['x', 'y']):
            v = f'v{f}{a}'
            kernels[v] = dict(type='ADFractureWeakBalance', block='domain', variable=v,
                local=f'fracture_momentum_local_{f}_{i}', gradient=f'fracture_momentum_gradient_{f}_{i}')
            kernels[v+'_body'] = dict(type='ADMatBodyForce', block='domain', variable=v, function='f'+a, material_property=fraction)
            faces['pressure_'+v] = dict(type='ADFracturePressureFractionFace', block='domain', variable=v, component=i,
                pressure='fracture_pressure_'+f, fraction=fraction)
            bcs[v] = dict(type='ADPhaseNoNormalFlow', variable=v, component=i, boundary=boundary, multiplier='reaction_'+f,
                pressure='fracture_pressure_'+f, fraction=fraction, negative_volume_flux='fracture_volume_gradient_'+f)
        for row, cell in ([('pw', 'pressure_cell'), ('sg', 'saturation_cell')] if f == 'g' else [('pw', 'pressure_cell')]):
            for v in [row, cell]:
                kernels[v+'_storage_'+f] = dict(type='ADFractureWeakBalance', block='domain', variable=v,
                    local=f'fracture_{kind}_mass_rate')
            kernels[row+'_flux_'+f] = dict(type='ADFractureWeakBalance', block='domain', variable=row, gradient='fracture_mass_gradient_'+f)
            faces[cell+'_mass_'+f] = dict(type='ADEGPhaseMassFlux', block='domain', variable=cell,
                negative_mass_flux='fracture_mass_gradient_'+f, pressure='fracture_pressure_'+f, mobility='eg_'+f+'_mobility')
        post['mass_'+f] = dict(type='ADElementIntegralMaterialProperty', block='domain', mat_prop=f'fracture_{kind}_reference_mass')
        post['heating_'+f] = dict(type='ADElementIntegralMaterialProperty', block='domain', mat_prop='fracture_viscous_dissipation_'+f)
        v = kind+'_mass_cell'
        aux[v] = dict(family='MONOMIAL', order='CONSTANT', block='domain')
        auxkernels[v] = dict(type='ADMaterialRealAux', variable=v, block='domain',
                            property=f'fracture_{kind}_reference_mass', execute_on="'INITIAL TIMESTEP_END'")
    for v, g in gauges:
        kernels[g] = dict(type='ScalarLagrangeMultiplier', variable=v, block='domain', **{'lambda': g})
        post[g+'_integral'] = dict(type='ElementIntegralVariablePostprocessor', block='domain', variable=v,
                                 execute_on="'INITIAL LINEAR TIMESTEP_END'")
        post[g+'_value'] = dict(type='ScalarVariable', variable=g)
    post['energy'] = dict(type='ADElementIntegralMaterialProperty', block='domain', mat_prop='fracture_reference_energy')
    post['entropy_spread'] = dict(type='ReferenceEGEntropySpread', block='domain', saturation='sg',
        saturation_enrichment='saturation_cell', execute_on="'INITIAL TIMESTEP_END'", force_preaux='true')
    sensor = dict(type='ReferenceEGEntropyViscosityAux', block='domain', saturation='sg', saturation_enrichment='saturation_cell',
        negative_mass_flux='fracture_mass_gradient_g', density='fracture_intrinsic_density_g', porosity='one',
        reference_mass='fracture_gas_reference_mass', wave_speed='eg_g_speed', entropy_spread='entropy_spread',
        flux_jump_indicator='entropy_jumps', execute_on="'INITIAL TIMESTEP_END'")
    for v, quantity in [('entropy_viscosity', 'viscosity'), ('entropy_residual', 'residual'),
                        ('linear_viscosity', 'linear_viscosity'), ('transport_speed', 'wave_speed')]:
        aux[v] = dict(family='MONOMIAL', order='CONSTANT', block='domain')
        auxkernels[v] = dict(sensor, variable=v, quantity=quantity)
    for row, cell in [('pw', 'pressure_cell'), ('sg', 'saturation_cell')]:
        kernels[row+'_entropy'] = dict(type='ADEGEntropyDiffusion', block='domain', variable=row, saturation='sg',
                                      viscosity='entropy_viscosity', density='fracture_intrinsic_density_g')
        for v in [row, cell]:
            faces[v+'_entropy'] = dict(type='ADEGEntropyDiffusionFace', block='domain', variable=v, saturation='sg',
                saturation_enrichment='saturation_cell', viscosity='entropy_viscosity', density='fracture_intrinsic_density_g')
    userobjects = dict(entropy_jumps=dict(type='ReferenceEGFluxJumpIndicator', block='domain', saturation='sg',
        saturation_enrichment='saturation_cell', negative_mass_flux='fracture_mass_gradient_g', density='fracture_intrinsic_density_g',
        porosity='one', wave_speed='eg_g_speed', execute_on="'INITIAL TIMESTEP_END'", force_preaux='true'))
    auxkernels['h'] = dict(type='ElementLengthAux', variable='cell_h', block='domain', method='min', execute_on='INITIAL')
    for params in post.values():
        params.setdefault('execute_on', "'INITIAL TIMESTEP_END'")
    entries = [('Mesh', dict(disk=dict(type='FileMeshGenerator', file=str(mesh.resolve())),
        faces=dict(type='LowerDBlockFromSidesetGenerator', input='disk', sidesets=boundary, new_block_id=10,
                   new_block_name='BOUNDARY_SIDE_LOWERD_SUBDOMAIN_NORMAL_FLOW'))),
        ('Variables', variables), ('AuxVariables', aux), ('Functions', functions),
        ('ICs', dict(saturation=dict(type='FunctionIC', variable='sg', function='saturation'))),
        ('Materials', materials), ('Kernels', kernels), ('DGKernels', faces), ('BCs', bcs),
        ('UserObjects', userobjects), ('AuxKernels', auxkernels), ('Postprocessors', post),
        ('ScalarKernels', {g: dict(type='AverageValueConstraint', variable=g, pp_name=g+'_integral', value=0) for _, g in gauges}),
        ('Dampers', dict(saturation=dict(type='FracturePositivityDamper', positive_variables="''", saturation='sg', saturation_enrichment='saturation_cell')))]
    text = '[Problem]\n  type = FractureProblem\n[]\n'
    text += ''.join(section(title, [block(n, p) for n, p in values.items()]) for title, values in entries)
    text += f'''[Executioner]
  type = Transient
  scheme = implicit-euler
  solve_type = NEWTON
  dt = {dt}
  dtmin = {dt/128}
  end_time = {end}
  nl_abs_tol = 1e-11
  nl_rel_tol = 1e-11
  nl_max_its = 20
  petsc_options_iname = '-snes_type -ksp_type -pc_type -pc_factor_mat_solver_type'
  petsc_options_value = 'newtonls preonly lu mumps'
  [Quadrature]
    order = NINTH
  []
[]
[Outputs]
  exodus = true
  csv = true
[]
'''
    if jacobian:
        text = text.replace('  nl_max_its = 20', "  nl_max_its = 20\n  petsc_options = '-snes_test_jacobian'")
    path.write_text(text)


def main():
    parser = argparse.ArgumentParser(); parser.add_argument('--name', required=True)
    parser.add_argument('--cells', type=int, default=2); parser.add_argument('--dt', type=float, default=.01)
    parser.add_argument('--end', type=float, default=.03); parser.add_argument('--amplitude', type=float, default=.02)
    parser.add_argument('--incompressible', action='store_true'); parser.add_argument('--jacobian', action='store_true')
    parser.add_argument('--ranks', type=int, choices=[1, 2], default=1)
    parser.add_argument('--app', default='.agent-runtime/normal-flow-boundary-cohort-r3/moose_app/four_phase_fracture-opt')
    args = parser.parse_args()
    runtime = Path('.agent-runtime/reference-model/wilson-landis')/args.name
    output = Path('build/reference-model/wilson-landis')/args.name
    receipt = Path('validation/evidence/reference-model')/(args.name+'.json')
    assert not runtime.exists() and not output.with_suffix('.e').exists() and not receipt.exists()
    runtime.mkdir(parents=True); mesh, deck = runtime/'disk.msh', runtime/'flow.i'
    quarter_disk(mesh, cells=args.cells, radial_cells=2*args.cells)
    generate(deck, mesh, args.dt, args.end, args.amplitude, args.incompressible, args.jacobian)
    app = Path(args.app).resolve(); library = (app.parent/'lib/libfour_phase_fracture-opt.so.0').resolve()
    library_hash = sha(library); observed = {}; log_path = runtime/'flow.log'
    command = [str(app), '--n-threads=1', '-i', str(deck), 'Outputs/file_base='+str(output)]
    env = dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1')
    if args.ranks == 1: env['LD_PRELOAD'] = str(library)
    else:
        env.pop('LD_PRELOAD', None)
        command = ['mpiexec', '-n', str(args.ranks), 'env', 'LD_PRELOAD='+str(library), *command]
    with log_path.open('w') as log:
        child = subprocess.Popen(command, env=env, stdout=log, stderr=subprocess.STDOUT)
        while child.poll() is None:
            for proc in Path('/proc').glob('[0-9]*'):
                try:
                    argv = proc.joinpath('cmdline').read_bytes().decode().split('\0')
                    if argv[0] != str(app) or str(deck) not in argv: continue
                    s = proc.joinpath('stat').read_text().split(') ', 1)[1].split()
                    paths = {str(Path(l.split()[-1]).resolve()) for l in proc.joinpath('maps').read_text().splitlines() if 'libfour_phase_fracture-opt.so' in l}
                    if paths: observed[proc.name] = dict(birth=s[19], libraries={p: sha(p) for p in paths})
                except (FileNotFoundError, PermissionError, ProcessLookupError): pass
            time.sleep(.05)
    assert sha(library) == library_hash
    paths = [Path(__file__), Path(__file__).with_name('circular_mesh.py'), Path(__file__).parents[1]/'input_file.py', mesh, deck, log_path]
    for suffix in ['.e', '.csv']:
        if output.with_suffix(suffix).exists(): paths.append(output.with_suffix(suffix))
    record = dict(scope=__doc__, parameters=vars(args), exit_code=child.returncode, command=command,
        library_sha256=library_hash, observed_processes=observed, bindings={str(p): sha(p) for p in paths})
    receipt.write_text(json.dumps(record, indent=2)+'\n')
    assert child.returncode == 0 and len(observed) == args.ranks, (child.returncode, log_path, observed)
    print(receipt, flush=True)


if __name__ == '__main__':
    main()
