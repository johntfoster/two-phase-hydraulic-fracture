"""Finite-channel counterpart to the Wilson–Landis orientation sweep.

Pressure reservoirs replace a periodic cell. Channel-length and width studies
are required before interpreting differences as mesh-orientation errors.
"""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import os
import subprocess
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from input_file import block, section
from orientation_mesh import periodic_quad_mesh


def generate(path, p=1, q=0, opening=.01, spacing=.25, half_width=8., repeat=24, pressure_penalty=4., printed_trace=False, relaxed_case=None, node_centered=False, pressure_gradient=1., minimum_iterations=0):
    if pressure_penalty<=0:raise ValueError('Positive pressure penalty required')
    if not np.isfinite(pressure_gradient) or pressure_gradient <= 0:
        raise ValueError('Finite positive pressure-gradient magnitude required')
    if minimum_iterations < 0: raise ValueError('Minimum iteration count must be nonnegative')
    mesh_path = path.with_suffix('.msh')
    period, edges = periodic_quad_mesh(mesh_path, p, q, half_width, spacing,
        0. if node_centered else .5, repeat, node_centered=node_centered)
    lower, upper = edges
    mesh = {'lattice': {'type': 'FileMeshGenerator', 'file': str(mesh_path.resolve())},
            'quadratic': {'type': 'ElementOrderConversionGenerator', 'input': 'lattice',
                          'conversion_type': 'SECOND_ORDER'}}
    variables = {v: {'order': 'SECOND'} for v in ('qx', 'qy')}
    variables.update(pw={}, pressure_cell={'family': 'MONOMIAL', 'order': 'CONSTANT'},
                     pressure_gauge={'family': 'SCALAR', 'order': 'FIRST'})
    aux = {'zero': {'order': 'SECOND'}, 'uy_linear': {}, 'uy': {'order': 'SECOND'},
           'd': {}, 'flux': {'family': 'MONOMIAL', 'order': 'CONSTANT'}}
    functions = {'opening': {'type': 'ParsedFunction',
                              'expression': f"'if(y>0,{opening/2},{-opening/2})'"},
                 'damage': {'type': 'ParsedFunction',
                            'expression': f"'exp(-max(0,max({lower:.17g}-y,y-({upper:.17g})))/2)'"},
                 'reservoir': {'type': 'ParsedFunction', 'expression': "'-x'"}}
    if pressure_gradient != 1.:
        functions['reservoir']['expression'] = f"'-{pressure_gradient:.17g}*x'"
    if node_centered:
        if relaxed_case:raise ValueError('Node-centered relaxation requires its own verified source geometry')
        functions['opening']['expression'] = f"'if(y>0,{opening/2},if(y<0,{-opening/2},0))'"
    active = {'type': 'ADReferenceDamageEnergy', 'displacements': "'zero uy'", 'damage': 'd',
              'pressure_w': 'pw', 'pressure_enrichment': 'pressure_cell',
              'G': "'.375 0'", 'K': "'.625 0'", 'K_s': "'1e14 1'",
              'reference_fraction': "'.8 0'", 'reference_density': "'1 1 1 1'",
              'fluid_bulk': "'0 0'", 'toughness': "'0 0'", 'length': "'2 2'",
              'degradation_shape': "'1.01 1.01'"}
    flow = {'type': 'ADFractureFluidBalance', 'phase': 'w', 'velocity': "'qx qy'",
            'solid_velocity': "'zero zero'", 'damage': 'd',
            'mass_property': 'fracture_water_reference_mass',
            'fraction_property': 'fracture_water_fraction',
            'fraction_gradient_property': 'fracture_water_fraction_gradient',
            'pressure_property': 'fracture_pressure_w', 'viscosity': 1., 'permeability': 1e-14,
            'relative_volume_flux_form': 'true', 'include_inertia': 'false',
            'brinkman_shear': 'wilson_landis_flux_gradient', 'wilson_landis_drag_exponent': 4,
            'minimum_open_stretch': 1.0001, 'smooth_viscosity_scaling': 'true',
            'apparent_viscosity_stretch': 'fracture_apparent_viscosity_stretch'}
    materials = {'active': active, 'flow': flow,
                 'aperture': {'type': 'ADQ1ApparentViscosityStretch', 'displacement_x': 'zero',
                              'displacement_y': 'uy', 'use_vertex_reconstruction': 'true'},
                 'sensitivity': {'type': 'ADGenericConstantMaterial', 'prop_names': 'log_sensitivity', 'prop_values': 0},
                 'transport': {'type': 'ReferenceEGLegacyFluxTransport', 'prefix': 'eg_w',
                               'density': 'fracture_intrinsic_density_w', 'porosity': 'fracture_water_fraction',
                               'negative_volume_flux': 'fracture_volume_gradient_w',
                               'drag_coefficient': 'fracture_flow_drag_coefficient_w',
                               'shear_coefficient': 'fracture_flow_shear_coefficient_w',
                               'log_mobility_sensitivity': 'log_sensitivity'}}
    if printed_trace:
        flow['wilson_landis_trace_form'] = 'printed_one_third'
        materials['transport']['bulk_coefficient'] = 'fracture_flow_bulk_coefficient_w'
    kernels = {v: {'type': 'ADFractureWeakBalance', 'variable': v,
                   'local': f'fracture_momentum_local_w_{i}',
                   'gradient': f'fracture_momentum_gradient_w_{i}'} for i, v in enumerate(('qx', 'qy'))}
    kernels['pw'] = {'type': 'ADFractureWeakBalance', 'variable': 'pw', 'gradient': 'fracture_mass_gradient_w'}
    kernels['gauge'] = {'type': 'ScalarLagrangeMultiplier', 'variable': 'pressure_cell', 'lambda': 'pressure_gauge'}
    # The P0 mass test has zero volume gradient; its face flux supplies its row.
    faces = {'mass': {'type': 'ADEGPhaseMassFlux', 'variable': 'pressure_cell',
                      'negative_mass_flux': 'fracture_mass_gradient_w',
                      'pressure': 'fracture_pressure_w', 'mobility': 'eg_w_mobility'}}
    bcs = {v: {'type': 'DirichletBC', 'variable': v, 'boundary': 'far', 'value': 0} for v in ('qx', 'qy')}
    for row in ('pw', 'pressure_cell'):
        bcs[row+'_reservoir'] = {'type': 'ADEGPhaseReservoirMassFlux', 'variable': row,
                                 'boundary': "'primary secondary'", 'negative_mass_flux': 'fracture_mass_gradient_w',
                                 'pressure': 'fracture_pressure_w', 'mobility': 'eg_w_mobility',
                                 'reservoir_pressure': 'reservoir'}
    for i, v in enumerate(('qx', 'qy')):
        bcs[v+'_traction'] = {'type': 'ADFractureReservoirTraction', 'variable': v,
                              'boundary': "'primary secondary'", 'component': i, 'pressure': 'reservoir'}
    post = {'flow': {'type': 'ElementIntegralVariablePostprocessor', 'variable': 'flux'},
            'enrichment_mean': {'type': 'ElementIntegralVariablePostprocessor', 'variable': 'pressure_cell',
                                'execute_on': "'INITIAL LINEAR TIMESTEP_END'"},
            'dissipation': {'type': 'ADElementIntegralMaterialProperty', 'mat_prop': 'fracture_viscous_dissipation_w'}}
    auxkernels = {'opening': {'type': 'ProjectionAux', 'variable': 'uy', 'v': 'uy_linear', 'execute_on': 'INITIAL'},
                  'flux': {'type': 'ADMaterialRealVectorValueAux', 'variable': 'flux', 'component': 0,
                           'factor': -1, 'property': 'fracture_volume_gradient_w', 'execute_on': "'INITIAL TIMESTEP_END'"}}
    initials = {'opening': {'type': 'FunctionIC', 'variable': 'uy_linear', 'function': 'opening'},
                'damage': {'type': 'FunctionIC', 'variable': 'd', 'function': 'damage'}}
    geometry_metadata = {}
    if relaxed_case:
        from measure_orientation_opening import measure
        evidence = Path('validation/evidence/reference-model')
        relaxed_path = evidence/(relaxed_case+'.json')
        relaxed = json.loads(relaxed_path.read_text())
        verification_path = evidence/(relaxed_case+'-verification.json')
        verification = json.loads(verification_path.read_text())
        assert relaxed['exit_code'] == 0
        for file, value in verification['bindings'].items():
            assert hashlib.sha256(Path(file).read_bytes()).hexdigest() == value
        for key, value in [('lattice_p',p),('lattice_q',q),('opening',opening),('spacing',spacing),('half_width',half_width),('repeat',repeat)]:
            assert relaxed['parameters'][key] == value, key
        initial = Path('build/reference-model/wilson-landis/orientation')/(relaxed_case+'.e')
        aux.pop('uy_linear');aux['ux'] = {'order':'SECOND'}
        initials.pop('opening');auxkernels.pop('opening')
        for variable in ('ux','uy'):
            initials['relaxed_'+variable] = {'type':'SolutionIC','variable':variable,'solution_uo':'relaxed_geometry','from_variable':variable}
        active['displacements'] = "'ux uy'"
        materials['aperture']['displacement_x'] = 'ux'
        geometry_metadata = dict(relaxed_geometry_case=relaxed_case,displacement_x_variable='ux',
            geometry_exodus_sha256=hashlib.sha256(initial.read_bytes()).hexdigest(),
            relaxation_verification_sha256=hashlib.sha256(verification_path.read_bytes()).hexdigest(),
            geometry_measure=measure(relaxed_case))
    objects = [('Mesh', mesh), ('Variables', variables), ('AuxVariables', aux), ('Functions', functions),
               ('ICs', initials),
               ('Materials', materials), ('Kernels', kernels), ('DGKernels', faces), ('BCs', bcs),
               ('ScalarKernels', {'gauge': {'type': 'AverageValueConstraint', 'variable': 'pressure_gauge',
                                           'pp_name': 'enrichment_mean', 'value': 0}}),
               ('AuxKernels', auxkernels), ('Postprocessors', post)]
    if relaxed_case:
        objects.append(('UserObjects',{'relaxed_geometry':{'type':'SolutionUserObject','mesh':str(initial.resolve()),
            'system_variables':"'ux uy'",'timestep':'LATEST','nodal_variable_order':'SECOND'}}))
    text = ''.join(section(title, [block(k, v) for k, v in entries.items()]) for title, entries in objects)
    text += '''[Executioner]
  type = Steady
  solve_type = NEWTON
  nl_abs_tol = 1e-11
  nl_rel_tol = 1e-10
  petsc_options_iname = '-ksp_type -pc_type -pc_factor_mat_solver_type -mat_mumps_icntl_14'
  petsc_options_value = 'preonly lu mumps 400'
  [Quadrature]
    order = FIFTH
  []
[]
[Outputs]
  csv = true
  exodus = true
[]
'''
    if pressure_penalty!=4.:
        text=text.replace('    type = ADEGPhaseMassFlux\n',f'    type = ADEGPhaseMassFlux\n    penalty = {pressure_penalty}\n')
        text=text.replace('    type = ADEGPhaseReservoirMassFlux\n',f'    type = ADEGPhaseReservoirMassFlux\n    penalty = {pressure_penalty}\n')
    if minimum_iterations:
        text=text.replace('[Executioner]\n',f'[Executioner]\n  nl_forced_its = {minimum_iterations}\n')
    if pressure_gradient != 1.:
        text=text.replace('  nl_abs_tol = 1e-11',f'  nl_abs_tol = {pressure_gradient*1e-11:.17g}')
    path.write_text(text)
    result = dict(lattice_p=p, lattice_q=q, angle_degrees=float(np.degrees(np.arctan2(q, p))),
                opening=opening, spacing=spacing, half_width=half_width, repeat=repeat,
                length=period, fully_damaged_band=[lower, upper], critical_stretch=1.0001,
                damage_decay_length=2., nominal_pressure_gradient=-pressure_gradient, mineral_bulk=1e14,
                displacement='Q1 step interpolated exactly into continuous Q2; full Q2 physical deformation',
                boundary='Finite reservoirs p=-x, pressure-only fluid traction; closed far walls; no periodic identification',
                closure='Named legacy comparison with corner aperture; sole active finite solid material',
                linear_solver='MUMPS with ICNTL14=400 workspace allowance', pressure_penalty=pressure_penalty)
    result.update(geometry_metadata)
    if minimum_iterations: result['minimum_nonlinear_iterations']=minimum_iterations
    if pressure_gradient != 1.:
        result.update(boundary='Finite reservoirs p=nominal_pressure_gradient*x, pressure-only fluid traction; closed far walls; no periodic identification',
                      conductance_normalization='mean_reference_flow / abs(nominal_pressure_gradient)',
                      scaled_nonlinear_absolute_tolerance=pressure_gradient*1e-11)
    if node_centered:
        result.update(node_centered=True, lattice_offset=0.,
            displacement='Symmetric Q1 nodal opening, zero on the crack line, embedded exactly in continuous Q2; full Q2 physical deformation')
    if relaxed_case:result['displacement']='Verified static zero-pressure Q2 relaxation loaded as prescribed geometry; damage fixed. Separate steady flow solve.'
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--pressure-penalty',type=float,default=4.)
    parser.add_argument('--pressure-gradient',type=float,default=1.)
    parser.add_argument('--minimum-iterations',type=int,default=0)
    parser.add_argument('--printed-trace',action='store_true')
    parser.add_argument('--relaxed-case')
    parser.add_argument('--node-centered',action='store_true')
    parser.add_argument('--name', required=True)
    parser.add_argument('--p', type=int, default=1)
    parser.add_argument('--q', type=int, default=0)
    parser.add_argument('--opening', type=float, default=.01)
    parser.add_argument('--spacing', type=float, default=.25)
    parser.add_argument('--half-width', type=float, default=8.)
    parser.add_argument('--repeat', type=int, default=24)
    parser.add_argument('--app', default='moose_app/four_phase_fracture-opt')
    args = parser.parse_args()
    assert args.p > 0 and 0 <= args.q <= args.p and args.repeat > 0
    assert args.opening > 0 and args.half_width > args.spacing > 0
    runtime = Path('.agent-runtime/reference-model/wilson-landis/orientation');runtime.mkdir(parents=True, exist_ok=True)
    output = Path('build/reference-model/wilson-landis/orientation');output.mkdir(parents=True, exist_ok=True)
    path = runtime/(args.name+'.i');base = output/args.name
    evidence = Path('validation/evidence/reference-model')/(args.name+'.json')
    assert not evidence.exists()
    parameters = generate(path, args.p, args.q, args.opening, args.spacing, args.half_width, args.repeat, args.pressure_penalty, args.printed_trace, args.relaxed_case, args.node_centered, args.pressure_gradient, args.minimum_iterations)
    parameters['printed_trace'] = args.printed_trace
    app = Path(args.app).resolve();library = app.parent/'lib/libfour_phase_fracture-opt.so.0'
    digest = hashlib.sha256(library.read_bytes()).hexdigest()
    env = os.environ.copy();env['LD_PRELOAD'] = str(library)
    with (runtime/(args.name+'.log')).open('w') as log:
        result = subprocess.run([str(app), '--n-threads=1', '-i', str(path), 'Outputs/file_base='+str(base)],
                                stdout=log, stderr=subprocess.STDOUT, env=env)
    rows = list(csv.DictReader(base.with_suffix('.csv').open())) if base.with_suffix('.csv').exists() else []
    receipt = dict(scope='Finite-reservoir orientation fixture; source comparison requires channel-length, width and mesh sensitivity',
                   parameters=parameters, exit_code=result.returncode, history=rows,
                   input_sha256=hashlib.sha256(path.read_bytes()).hexdigest(), mesh_sha256=hashlib.sha256(path.with_suffix('.msh').read_bytes()).hexdigest(),
                   library_sha256=digest, library_unchanged_during_run=digest==hashlib.sha256(library.read_bytes()).hexdigest(),
                   driver_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    if rows:receipt['mean_reference_flow'] = float(rows[-1]['flow'])/parameters['length']
    evidence.write_text(json.dumps(receipt, indent=2)+'\n')
    print('orientation', args.name, result.returncode, receipt.get('mean_reference_flow'), flush=True)
    if result.returncode:raise RuntimeError(str(runtime/(args.name+'.log')))
