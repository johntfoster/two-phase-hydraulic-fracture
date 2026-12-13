"""Check active intrinsic momentum against a prescribed-damage ODE reference.

Only transverse flow momentum is solved. F=I, pressure and saturation are
prescribed; toughness=0 freezes uniform porosity. This is a fixed-state flow
fixture, not crack growth, physical aperture resolution or mechanical equilibrium.
"""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import math
import os
import subprocess
import time
import traceback

import numpy as np
from netCDF4 import Dataset, chartostring
from input_file import section, block
from intrinsic_damage_layer_reference_r1 import solve, universal_constant


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def make(path, cells, permeability, height=8., length=1., viscosity=1.):
    entries = [
        ('Variables', dict(qw=dict(order='SECOND'))),
        ('AuxVariables', dict(disp=dict(order='SECOND'), zero={}, vs={}, pw={}, sg={}, damage={})),
        ('Functions', dict(profile=dict(type='ParsedFunction', expression=f"'exp(-x/{length})'"))),
        ('ICs', dict(profile=dict(type='FunctionIC', variable='damage', function='profile'))),
        ('Materials', dict(
            active=dict(type='ADReferenceDamageEnergy', displacements='disp', damage='damage',
                        pressure_w='pw', gas_saturation='sg', G=1, K=2.5, K_s=30000,
                        reference_fraction=.8, reference_density="'2.6 .0012 1'",
                        fluid_bulk="'0 0'", toughness=0, length=length, degradation_shape=1.01,
                        beta_s=1/30000, capillary_offset=0, capillary_curvature=0,
                        compute_fraction_gradients='false'),
            flow=dict(type='ADFractureFluidBalance', phase='w', velocity="'zero qw'",
                      solid_velocity="'zero vs'", damage='damage',
                      mass_property='fracture_water_reference_mass',
                      fraction_property='fracture_water_fraction',
                      fraction_gradient_property='fracture_water_fraction_gradient',
                      pressure_property='fracture_pressure_w', viscosity=viscosity,
                      permeability=permeability, include_inertia='false',
                      relative_volume_flux_form='true', brinkman_shear='intrinsic_newtonian',
                      mean_pressure_gradient="'0 -1 0'"),
            drag=dict(type='ADParsedMaterial', property_name='drag_power', coupled_variables='qw',
                      material_property_names='fracture_drag_weight',
                      expression=f"'{viscosity/permeability}*fracture_drag_weight*qw^2'"))),
        ('Kernels', dict(momentum=dict(type='ADFractureWeakBalance', variable='qw',
                                     local='fracture_momentum_local_w_1',
                                     gradient='fracture_momentum_gradient_w_1'))),
        ('Postprocessors', dict(
            flux=dict(type='ElementIntegralVariablePostprocessor', variable='qw'),
            heating=dict(type='ADElementIntegralMaterialProperty', mat_prop='fracture_viscous_dissipation_w'),
            drag=dict(type='ADElementIntegralMaterialProperty', mat_prop='drag_power'),
            pore=dict(type='ADElementIntegralMaterialProperty', mat_prop='fracture_water_fraction')))
    ]
    for values in entries[-1][1].values():
        values['execute_on'] = "'INITIAL TIMESTEP_END'"
    text = (f'[Mesh]\n  type = GeneratedMesh\n  dim = 1\n  nx = {cells}\n'
            f'  xmax = {height}\n  elem_type = EDGE3\n[]\n')
    text += ''.join(section(title, [block(name, values) for name, values in content.items()])
                    for title, content in entries)
    text += '''[Executioner]
  type = Steady
  solve_type = NEWTON
  nl_abs_tol = 1e-12
  nl_rel_tol = 1e-13
  nl_max_its = 12
  petsc_options_iname = '-ksp_type -pc_type -pc_factor_mat_solver_type'
  petsc_options_value = 'preonly lu mumps'
  [Quadrature]
    order = FIFTH
  []
[]
[Outputs]
  exodus = true
  csv = true
[]
'''
    path.write_text(text)


def profile(path, y):
    with Dataset(path) as data:
        x = np.asarray(data['coordx'][:], float)
        conn = np.asarray(data['connect1'][:], int) - 1
        names = list(chartostring(data['name_nod_var'][:]))
        values = np.asarray(data[f'vals_nod_var{names.index("qw") + 1}'][-1], float)
        damage = np.asarray(data[f'vals_nod_var{names.index("damage") + 1}'][-1], float)
        sorted_nodes = np.argsort(x)
        damage_width = float(np.interp(.5, damage[sorted_nodes][::-1], x[sorted_nodes][::-1]))
        left = x[conn[:, 0]]
        order = np.argsort(left)
        left, conn = left[order], conn[order]
        right = x[conn[:, 1]]
        element = np.minimum(np.searchsorted(left, y, side='right') - 1, len(left) - 1)
        assert np.all(element >= 0) and np.all(right > left)
        xi = 2 * (y - left[element]) / (right[element] - left[element]) - 1
        basis = np.column_stack([xi*(xi-1)/2, xi*(xi+1)/2, 1-xi*xi])
        return np.sum(basis * values[conn[element]], axis=1), damage_width


def half_width(y, excess):
    target = excess[0] / 2
    indices = np.flatnonzero(excess <= target)
    assert excess[0] > 0 and len(indices) and indices[0] > 0
    i = int(indices[0])
    return float(y[i-1] + (target-excess[i-1]) * (y[i]-y[i-1]) / (excess[i]-excess[i-1]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name', required=True)
    parser.add_argument('--cpu', type=int, default=10)
    args = parser.parse_args()
    os.sched_setaffinity(0, {args.cpu})
    os.nice(10)
    root = Path('.agent-runtime/reference-model') / args.name
    build = Path('build/reference-model') / args.name
    evidence = Path('validation/evidence/reference-model') / (args.name + '.json')
    plan_path = evidence.with_name(args.name + '-plan.json')
    plan = json.loads(plan_path.read_text())
    assert not root.exists() and not build.exists() and not evidence.exists()
    root.mkdir(); build.mkdir()
    app = Path('moose_app/four_phase_fracture-opt').resolve()
    library = Path('moose_app/lib/libfour_phase_fracture-opt.so.0').resolve()
    digest = sha(library)
    paths = [Path(__file__), plan_path, Path(__file__).with_name('intrinsic_damage_layer_reference_r1.py'),
             app, library, Path('moose_app/src/materials/ADFractureFluidBalance.C'),
             Path('moose_app/src/materials/ADReferenceDamageEnergy.C')]
    for path, expected in plan['bindings'].items():
        assert sha(path) == expected, path
    result = dict(scope=__doc__, passed=False, cases=[], references=[],
                  physical_opening_gate9_verified=False, physical_pressure_coupling_verified=False)
    try:
        constant = universal_constant()
        assert constant['relative_error'] < 2e-7
        result['universal_integral_control'] = constant
        fraction = 1 - .8
        for permeability in plan['permeabilities']:
            references = [solve(permeability, n, fraction=fraction) for n in [131072, 262144]]
            coarse, reference = references
            reference_change = abs(coarse['excess_flux'] / reference['excess_flux'] - 1)
            assert reference_change < 2e-5
            result['references'].append(dict(permeability=permeability, delta=reference['delta'],
                excess_flux=reference['excess_flux'], normalized_excess=reference['normalized_excess'],
                refined_relative_change=reference_change))
            for resolution in [8, 16]:
                cells = math.ceil(8 * resolution / reference['delta'])
                label = f'k{permeability:g}'.replace('.', 'p') + f'-r{resolution}'
                deck, log = root / (label + '.i'), root / (label + '.log')
                base = build / label
                make(deck, cells, permeability)
                observed = None
                started = time.monotonic()
                with log.open('x') as stream:
                    child = subprocess.Popen([str(app), '--n-threads=1', '-i', str(deck),
                                              'Outputs/file_base=' + str(base)], stdout=stream,
                                             stderr=subprocess.STDOUT,
                                             env=dict(os.environ, LD_PRELOAD=str(library),
                                                      OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1'))
                    birth = int(Path('/proc', str(child.pid), 'stat').read_text().rsplit(')', 1)[1].split()[19])
                    while child.poll() is None:
                        if observed is None:
                            try:
                                loaded = {line.split()[-1] for line in Path('/proc', str(child.pid), 'maps').read_text().splitlines()
                                          if 'libfour_phase_fracture-opt.so.' in line}
                                if loaded:
                                    observed = {path: sha(path) for path in loaded}
                            except FileNotFoundError:
                                pass
                        if time.monotonic() - started > 180:
                            child.terminate()
                            try:
                                child.wait(timeout=5)
                            except subprocess.TimeoutExpired:
                                child.kill(); child.wait()
                            raise RuntimeError((label, 'declared 180-second case limit'))
                        time.sleep(.02)
                execution = dict(case=label, pid=child.pid, birth_ticks=birth, exit_code=child.returncode,
                                 observed_libraries=observed)
                result['cases'].append(execution)
                paths += [deck, log]
                assert child.returncode == 0 and observed and set(observed.values()) == {digest}, execution
                field, table = base.with_suffix('.e'), base.with_suffix('.csv')
                paths += [field, table]
                row = {key: float(value) for key, value in list(csv.DictReader(table.open()))[-1].items()}
                actual_excess = 2 * (row['flux'] - 8 * permeability)
                flux_error = abs(actual_excess / reference['excess_flux'] - 1)
                q, damage_width = profile(field, reference['y'])
                profile_error = float(np.sqrt(np.trapezoid((q-reference['q'])**2, reference['y']) /
                                              np.trapezoid((reference['q']-permeability)**2, reference['y'])))
                work = abs(row['flux'] - row['heating'] - row['drag'])
                work_relative = work / max(abs(row['flux']), 1e-30)
                assert abs(row['pore'] - 8 * fraction) < 1e-12
                assert work < 2e-10 and work_relative < 2e-7
                if resolution == 16:
                    assert flux_error < 1e-3 and profile_error < 1e-3
                execution.update(cells=cells, permeability=permeability, normal_cells_per_delta=resolution,
                    volume_flux=2*row['flux'], excess_flux=actual_excess,
                    relative_excess_flux_error=flux_error, relative_excess_profile_L2=profile_error,
                    relative_weak_work_defect=work_relative, weak_work_defect=work,
                    reference_delta=reference['delta'], fixed_mechanical_opening=0.,
                    prescribed_damage_half_width=math.log(2), measured_damage_half_width=damage_width,
                    excess_flux_half_maximum_width=half_width(reference['y'], q-permeability),
                    reference_excess_half_maximum_width=half_width(reference['y'], reference['q']-permeability),
                    passed=True)
                print(label, cells, flux_error, profile_error, work_relative, flush=True)
        result.update(passed=True, all_fine_reference_and_work_checks_passed=True,
                      pressure_and_saturation_prescribed=True, prescribed_gas_saturation=0.,
                      saturation_gradient_and_jump=0., entropy_stabilization_contribution=0.,
                      no_phase_mass_or_mechanical_system_solved=True,
                      physical_or_KGD_propagation_convergence_claimed=False)
    except Exception as error:
        result.update(error=repr(error), traceback=traceback.format_exc())
    finally:
        result['library_unchanged'] = sha(library) == digest
        result['bindings'] = {str(path): sha(path) for path in paths if path.exists()}
        evidence.write_text(json.dumps(result, indent=2) + '\n')
    print(evidence, result['passed'], flush=True)
    assert result['passed'], result.get('error')


if __name__ == '__main__':
    main()
