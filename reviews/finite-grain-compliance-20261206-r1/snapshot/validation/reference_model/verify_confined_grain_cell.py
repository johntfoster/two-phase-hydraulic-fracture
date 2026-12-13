"""Solved EG/Q2 confined-water storage and boundary-work check (GOAL item10).

The identity-map positive-face traction is a fixture specialization. Neither
interior pressure nor velocity is prescribed. This is not crack propagation or
the physical-viscosity opening-resolution test in item9.
"""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import os
import re
import subprocess
import time

import numpy as np
from netCDF4 import Dataset, chartostring
from damaged_grain_reference import evaluate
from generate_one_solid_probe import reference_data
from input_file import block, section


def make(path, cells, beta):
    variables = {n: dict(order='SECOND') for n in ['vx', 'vy', 'vz']}
    variables.update(pw={}, pressure_cell=dict(family='MONOMIAL', order='CONSTANT'),
                     pressure_gauge=dict(family='SCALAR', order='FIRST'))
    aux = {n: dict(order='SECOND') for n in ['ux', 'uy', 'uz']}
    aux.update(damage=dict(family='MONOMIAL', order='CONSTANT', initial_condition=1),
               load=dict(family='MONOMIAL', order='CONSTANT'))
    material = dict(type='ADReferenceDamageEnergy', displacements="'ux uy uz'",
                    damage='damage', pressure_w='pw', pressure_enrichment='pressure_cell',
                    G="'3'", K="'8'", K_s=f"'{8/.3:.17g}'", reference_fraction="'.8'",
                    reference_density="'2 .8 1'", fluid_bulk="'0 0'", toughness="'0'",
                    length="'.6'", degradation_shape="'1.01'", capillary_offset=0,
                    capillary_curvature=0, beta_s=f'{beta:.17g}')
    materials = dict(active=material,
        porosity=dict(type='ADParsedMaterial', property_name='eg_porosity',
                      material_property_names='fracture_water_fraction', expression='fracture_water_fraction'),
        constants=dict(type='ADGenericConstantMaterial', prop_names="'kr log_sensitivity'", prop_values="'1 0'"),
        traction=dict(type='ADParsedMaterial', property_name='reservoir_partial_pressure',
                      coupled_variables='load', material_property_names='fracture_water_fraction',
                      expression="'fracture_water_fraction*load'"),
        flow=dict(type='ADFractureFluidBalance', phase='w', velocity="'vx vy vz'",
                  solid_velocity="'ux uy uz'", damage='damage', mass_property='fracture_water_reference_mass',
                  fraction_property='fracture_water_fraction', fraction_gradient_property='fracture_water_fraction_gradient',
                  pressure_property='fracture_pressure_w', viscosity=1, permeability=1,
                  include_inertia='false', relative_volume_flux_form='false', brinkman_shear='intrinsic_newtonian'),
        transport=dict(type='ReferenceEGBrinkmanTransport', prefix='eg_w', density='fracture_intrinsic_density_w',
                       porosity='eg_porosity', phase_fraction='fracture_water_fraction', relative_permeability='kr',
                       log_mobility_sensitivity='log_sensitivity', negative_volume_flux='fracture_volume_gradient_w',
                       viscosity=1, permeability=1))
    kernels = {n: dict(type='ADFractureWeakBalance', variable=n, local='fracture_water_mass_rate')
               for n in ['pw', 'pressure_cell']}
    kernels['flux'] = dict(type='ADFractureWeakBalance', variable='pw', gradient='fracture_mass_gradient_w')
    kernels['gauge'] = dict(type='ScalarLagrangeMultiplier', variable='pressure_cell', **{'lambda': 'pressure_gauge'})
    faces = dict(mass=dict(type='ADEGPhaseMassFlux', variable='pressure_cell', negative_mass_flux='fracture_mass_gradient_w',
                          pressure='fracture_pressure_w', mobility='eg_w_mobility'))
    bcs = {}
    post = {}
    for i, (velocity, low, high) in enumerate(zip(['vx', 'vy', 'vz'], ['left', 'bottom', 'back'], ['right', 'top', 'front'])):
        kernels[velocity] = dict(type='ADFractureWeakBalance', variable=velocity,
                                local=f'fracture_momentum_local_w_{i}', gradient=f'fracture_momentum_gradient_w_{i}')
        faces[velocity] = dict(type='ADFracturePressureFractionFace', variable=velocity, component=i,
                              pressure='fracture_pressure_w', fraction='fracture_water_fraction')
        bcs[velocity+'_symmetry'] = dict(type='DirichletBC', variable=velocity, boundary=low, value=0)
        bcs[velocity+'_traction'] = dict(type='ADMatNeumannBC', variable=velocity, boundary=high,
                                        boundary_material='reservoir_partial_pressure', value=-1)
        post['incoming_'+str(i)] = dict(type='ADSideIntegralMaterialProperty', property='fracture_volume_gradient_w',
                                        component=f"'{i}'", boundary=high)
    for n in ['pw', 'pressure_cell']:
        bcs[n+'_reservoir'] = dict(type='ADEGPhaseReservoirMassFlux', variable=n, boundary="'right top front'",
                                  negative_mass_flux='fracture_mass_gradient_w', pressure='fracture_pressure_w',
                                  mobility='eg_w_mobility', reservoir_pressure='reservoir', penalty=4)
    post['numerical_outflow'] = dict(type='ReferenceEGReservoirOutflow', boundary="'right top front'",
                                    negative_mass_flux='fracture_mass_gradient_w', pressure='fracture_pressure_w',
                                    mobility='eg_w_mobility', reservoir_pressure='reservoir', penalty=4)
    post['integral_pressure_cell'] = dict(type='ElementIntegralVariablePostprocessor', variable='pressure_cell',
                                         execute_on="'INITIAL LINEAR TIMESTEP_END'")
    post['gauge'] = dict(type='ScalarVariable', variable='pressure_gauge')
    for name, prop in [('pressure', 'fracture_pressure_w'), ('phi', 'fracture_water_fraction'),
                       ('mass', 'fracture_water_reference_mass'), ('energy', 'fracture_reference_energy'),
                       ('heat', 'fracture_viscous_dissipation_w')]:
        post[name] = dict(type='ADElementIntegralMaterialProperty', mat_prop=prop)
    post['nl_its'] = dict(type='NumNonlinearIterations')
    post['linear_its'] = dict(type='NumLinearIterations')
    for params in post.values():
        params.setdefault('execute_on', "'INITIAL TIMESTEP_END'")
    # Serendipity Q2 retains the exact affine solution while its internal-face
    # derivative union fits the pinned framework's 128-entry AD container.
    simple = dict(Mesh=dict(type='GeneratedMesh', dim=3, nx=cells, ny=cells, nz=cells, elem_type='HEX20'),
                  Executioner=dict(type='Transient', solve_type='NEWTON', scheme='implicit-euler', dt=.1, end_time=.2,
                                   nl_abs_tol='1e-13', nl_rel_tol='1e-12', nl_max_its=20,
                                   petsc_options_iname="'-ksp_type -pc_type -pc_factor_mat_solver_type'",
                                   petsc_options_value="'preonly lu mumps'"))
    entries = [('Mesh', simple['Mesh']), ('Variables', variables), ('AuxVariables', aux),
               ('Functions', dict(reservoir=dict(type='ParsedFunction', expression="'.01*t'"))),
               ('AuxKernels', dict(load=dict(type='FunctionAux', variable='load', function='reservoir', execute_on="'INITIAL TIMESTEP_BEGIN'"))),
               ('Materials', materials), ('Kernels', kernels), ('DGKernels', faces),
               ('ScalarKernels', dict(gauge=dict(type='AverageValueConstraint', variable='pressure_gauge', pp_name='integral_pressure_cell', value=0))),
               ('BCs', bcs), ('Postprocessors', post), ('Executioner', simple['Executioner']),
               ('Outputs', dict(csv=dict(type='CSV', precision=17), exodus=dict(type='Exodus')))]
    text = ''.join(section(title, [f'  {k} = {v}' for k, v in values.items()]) if title in simple
                   else section(title, [block(k, v) for k, v in values.items()]) for title, values in entries)
    path.write_text(text)


def fields(path):
    with Dataset(path) as f:
        decode = lambda a: [str(v).strip('\x00 ') for v in chartostring(np.ma.filled(a, b'\x00'))]
        names = decode(f['name_nod_var'][:])
        nodal = {n: np.asarray(f[f'vals_nod_var{i+1}'][:]) for i, n in enumerate(names)}
        enames = decode(f['name_elem_var'][:])
        element = {n: np.asarray(f[f'vals_elem_var{i+1}eb1'][:]) for i, n in enumerate(enames)}
        coords = np.column_stack([f['coord'+a][:] for a in 'xyz'])
        corners = np.asarray(f['connect1'][:, :8], dtype=int)-1
        return np.asarray(f['time_whole'][:]), nodal, element, coords, corners


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--name', required=True); p.add_argument('--app', required=True)
    p.add_argument('--analyze-run', help='Reanalyze an existing bound receipt without repeating its solves.')
    args = p.parse_args()
    root = Path('.agent-runtime/reference-model')/(args.analyze_run or args.name)
    out = Path('validation/evidence/reference-model')/(args.name+'.json')
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    assert not out.exists()
    prior_path = None
    if args.analyze_run:
        prior_path = out.parent/(args.analyze_run+'.json')
        prior = json.loads(prior_path.read_text())
        assert prior['passed']
        for name, digest in prior['bindings'].items():
            if name != str(Path(__file__)):
                assert sha(name) == digest, name
        executed_source = Path('.archive/20261205-confined-cell-r3-executed-source')/Path(__file__).name
        assert sha(executed_source) == prior['bindings'][str(Path(__file__))]
    else:
        assert not root.exists()
        root.mkdir(parents=True)
    app = Path(args.app).resolve(); lib = (app.parent/'lib/libfour_phase_fracture-opt.so.0').resolve()
    digest = sha(lib); env = dict(os.environ, LD_PRELOAD=str(lib), OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1')
    data = reference_data(); data.Gc[:] = 0.; data.fluid_bulk[:] = 0.; data.rho0[3] = 1.
    data.capillary_offset = 0.; data.capillary_curvature = 0.
    records = []; paths = [Path(__file__), Path(__file__).with_name('damaged_grain_reference.py'), app, lib]
    if prior_path:
        paths += [prior_path, executed_source]
    for choice, beta in [('zero', 0.), ('physical', .3/8)]:
        for cells in [1, 2]:
            label = f'{choice}-n{cells}'; base = root/label; deck = root/(label+'.i'); log = root/(label+'.log')
            if args.analyze_run:
                execution = json.loads((root/(label+'-execution.json')).read_text())
                assert execution['beta_s']==beta and execution['cells_per_axis']==cells
            else:
                make(deck, cells, beta); observed = None
                with log.open('w') as stream:
                    child = subprocess.Popen([str(app), '--n-threads=1', '-i', str(deck), 'Outputs/file_base='+str(base)],
                                             stdout=stream, stderr=subprocess.STDOUT, env=env)
                    while child.poll() is None:
                        if observed is None:
                            try:
                                maps = {str(Path(line.split()[-1]).resolve()) for line in Path('/proc', str(child.pid), 'maps').read_text().splitlines()
                                        if 'libfour_phase_fracture-opt.so' in line}
                                if maps: observed = {n: sha(n) for n in maps}
                            except FileNotFoundError: pass
                        time.sleep(.01)
                execution = dict(case=label, beta_s=beta, cells_per_axis=cells, exit_code=child.returncode, observed_libraries=observed)
                (root/(label+'-execution.json')).write_text(json.dumps(execution, indent=2)+'\n')
            assert execution['exit_code'] == 0 and execution['observed_libraries'] == {str(lib): digest}, str(log)
            rows = list(csv.DictReader(Path(str(base)+'.csv').open()))
            times, nodal, element, coords, corners = fields(Path(str(base)+'.e'))
            assert len(rows) == len(times) == 3 and np.max(abs(times-[0., .1, .2])) < 1e-14
            previous = evaluate(np.eye(3), 1., np.zeros(3), 0., 0., data, beta)
            old_mass = float(rows[0]['mass']); accumulated = 0.; steps = []
            for index, row in enumerate(rows):
                t = float(row['time']); pressure = .01*t
                state = evaluate(np.eye(3), 1., np.zeros(3), pressure, 0., data, beta)
                delta_phi = state['pore']-previous['pore'] if index else 0.
                incoming = sum(float(row['incoming_'+str(i)]) for i in range(3))
                expected_incoming = delta_phi/.1 if index else 0.
                coefficient = -expected_incoming/(3*state['pore'])
                velocity_error = max(float(np.max(abs(nodal['v'+axis][index]-coefficient*coords[:, i]))) for i, axis in enumerate('xyz'))
                expected_speed = abs(coefficient)
                total_pressure = nodal['pw'][index][corners]+element['pressure_cell'][index][:, None]
                pressure_error = float(np.max(abs(total_pressure-pressure)))
                volume_error = abs(incoming-expected_incoming)
                mass_error = abs(float(row['mass'])-state['pore'])
                numerical_balance = ((float(row['mass'])-old_mass)/.1+float(row['numerical_outflow'])) if index else 0.
                power = pressure*incoming; expected_power = pressure*expected_incoming
                energy_error = abs(float(row['energy'])-state['energy'])
                if index: accumulated += .1*incoming
                cumulative_error = abs(accumulated-(state['pore']-.2))
                passed = (pressure_error < 1e-8 and mass_error < 1e-10 and abs(numerical_balance) < 1e-10
                          and velocity_error < (2e-6*expected_speed if expected_speed else 1e-12)
                          and volume_error < (2e-6*abs(expected_incoming) if expected_incoming else 1e-12)
                          and cumulative_error < (2e-6*abs(state['pore']-.2) if abs(state['pore']-.2)>1e-14 else 1e-12)
                          and abs(power-expected_power) < (2e-6*abs(expected_power) if expected_power else 1e-12)
                          and energy_error < (2e-6*abs(state['energy']) if state['energy'] else 1e-12)
                          and abs(float(row['heat'])) < 1e-12 and state['pore']>0)
                steps.append(dict(time=t, passed=bool(passed), expected_pressure=pressure, pressure_max_error=pressure_error,
                                  expected_phi=state['pore'], phase_mass_error=mass_error, numerical_mass_balance=numerical_balance,
                                  expected_incoming_volume_rate=expected_incoming, incoming_volume_rate=incoming,
                                  incoming_volume_error=volume_error, cumulative_volume_error=cumulative_error,
                                  reservoir_penalty_mass_rate=float(row['numerical_outflow'])+incoming,
                                  affine_velocity_coefficient=coefficient, velocity_max_error=velocity_error,
                                  boundary_power=power, independent_endpoint_power=expected_power,
                                  energy_error=energy_error, signed_BE_energy_remainder=power-(state['energy']-previous['energy'])/.1 if index else 0.,
                                  viscous_heating=float(row['heat']), nonlinear_iterations=float(row['nl_its']), linear_iterations=float(row['linear_its'])))
                previous = state; old_mass = float(row['mass'])
            message = log.read_text()
            records.append(dict(**execution, steps=steps, passed=all(s['passed'] for s in steps),
                                rejected_solve_lines=[s for s in message.splitlines() if re.search(r'\b(fail(?:ed|ure)?|cutback|reject(?:ed|ion)?)\b', s, re.I)],
                                accepted_times=times.tolist(), timestep_cutbacks_observed=0,
                                line_search_rejections='not separately instrumented; log failure lines retained'))
            paths += [deck, log, Path(str(base)+'.csv'), Path(str(base)+'.e'), root/(label+'-execution.json')]
            print(label, records[-1]['passed'], [(s['pressure_max_error'],s['incoming_volume_error'],s['velocity_max_error']) for s in steps], flush=True)
    passed = all(r['passed'] for r in records) and sha(lib)==digest
    out.write_text(json.dumps(dict(scope=__doc__, passed=passed, records=records, library_sha256=digest,
                                   reanalysis_of=str(prior_path) if prior_path else None,
                                   solver='serial direct LU/MUMPS, matched settings', physical_viscosity_item9_verified=False,
                                   bindings={str(p):sha(p) for p in paths}), indent=2)+'\n')
    print(out, passed, flush=True)
    assert passed


if __name__ == '__main__':
    main()
