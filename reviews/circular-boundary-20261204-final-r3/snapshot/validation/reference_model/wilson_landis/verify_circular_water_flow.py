"""Closed pure-water EG flow with natural tangential traction on one curved mesh.

The sole finite material is specialized to fixed absent solids and gas,
incompressible water and prescribed identity deformation. This is a boundary
and conservation check, not a growing fracture or published-figure match.
"""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import os
import re
import subprocess
import sys
import time
import numpy as np
from netCDF4 import Dataset, chartostring

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from input_file import block, section
from circular_mesh import quarter_disk, shape


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def generate(path, mesh, jacobian):
    boundary = "'outer symmetry_x symmetry_y'"
    variables = {v: dict(order='SECOND', block='domain') for v in ['vx', 'vy']}
    variables.update(pw=dict(block='domain'), pressure_cell=dict(family='MONOMIAL', order='CONSTANT', block='domain'),
        reaction=dict(family='MONOMIAL', order='CONSTANT', block=10),
        gauge_cg=dict(family='SCALAR', order='FIRST'), gauge_cell=dict(family='SCALAR', order='FIRST'))
    active = dict(type='ADReferenceDamageEnergy', block='domain', displacements="'zero zero'", damage='d',
        pressure_w='pw', pressure_enrichment='pressure_cell', gas_saturation='zero', G="'0 0'", K="'0 0'",
        K_s="'1 1'", reference_fraction="'0 0'", reference_density="'1 1 1 1'", fluid_bulk="'0 0'",
        toughness="'0 0'", length="'1 1'", degradation_shape="'1.01 1.01'", capillary_offset=0, capillary_curvature=0)
    flow = dict(type='ADFractureFluidBalance', block='domain', phase='w', velocity="'vx vy'", solid_velocity="'zero zero'",
        damage='d', mass_property='fracture_water_reference_mass', fraction_property='fracture_water_fraction',
        fraction_gradient_property='fracture_water_fraction_gradient', pressure_property='fracture_pressure_w',
        viscosity=1, permeability=1, include_inertia='false')
    transport = dict(type='ReferenceEGBrinkmanTransport', block='domain', prefix='eg_w', density='fracture_intrinsic_density_w',
        porosity='one', phase_fraction='fracture_water_fraction', relative_permeability='one',
        log_mobility_sensitivity='zero_property', negative_volume_flux='fracture_volume_gradient_w', viscosity=1, permeability=1)
    kernels = {v: dict(type='ADFractureWeakBalance', block='domain', variable=v,
        local=f'fracture_momentum_local_w_{i}', gradient=f'fracture_momentum_gradient_w_{i}') for i, v in enumerate(['vx', 'vy'])}
    kernels.update({v+'_body': dict(type='ADBodyForce', block='domain', variable=v, function=f) for v, f in [('vx', 'fx'), ('vy', 'fy')]})
    kernels['mass'] = dict(type='ADFractureWeakBalance', block='domain', variable='pw', gradient='fracture_mass_gradient_w')
    for v, g in [('pw', 'gauge_cg'), ('pressure_cell', 'gauge_cell')]:
        kernels[g] = dict(type='ScalarLagrangeMultiplier', block='domain', variable=v, **{'lambda': g})
    entries = [('Mesh', dict(disk=dict(type='FileMeshGenerator', file=str(mesh.resolve())),
        faces=dict(type='LowerDBlockFromSidesetGenerator', input='disk', sidesets=boundary, new_block_id=10,
                   new_block_name='BOUNDARY_SIDE_LOWERD_SUBDOMAIN_NORMAL_FLOW'))),
        ('Variables', variables),
        ('AuxVariables', dict(zero=dict(order='SECOND', block='domain'), d=dict(initial_condition=1, block='domain'),
                              cell_h=dict(family='MONOMIAL', order='CONSTANT', block='domain'))),
        ('Functions', dict(fx=dict(type='ParsedFunction', expression="'-y/16'"), fy=dict(type='ParsedFunction', expression="'x/16'"))),
        ('Materials', dict(active=active, flow=flow, transport=transport,
            constants=dict(type='ADGenericConstantMaterial', block='domain', prop_names="'one zero_property'", prop_values="'1 0'"),
            boundary_marker=dict(type='GenericConstantMaterial', block=10, prop_names='unused_boundary_marker', prop_values=0))),
        ('Kernels', kernels),
        ('DGKernels', dict(mass=dict(type='ADEGPhaseMassFlux', block='domain', variable='pressure_cell',
            negative_mass_flux='fracture_mass_gradient_w', pressure='fracture_pressure_w', mobility='eg_w_mobility'))),
        ('BCs', {v: dict(type='ADPhaseNoNormalFlow', variable=v, component=i, boundary=boundary, multiplier='reaction',
            pressure='fracture_pressure_w', fraction='fracture_water_fraction', negative_volume_flux='fracture_volume_gradient_w')
            for i, v in enumerate(['vx', 'vy'])}),
        ('AuxKernels', dict(h=dict(type='ElementLengthAux', variable='cell_h', block='domain', method='min', execute_on='INITIAL'))),
        ('Postprocessors', {**{g+'_mean': dict(type='ElementIntegralVariablePostprocessor', block='domain', variable=v,
            execute_on="'INITIAL LINEAR TIMESTEP_END'") for v, g in [('pw', 'gauge_cg'), ('pressure_cell', 'gauge_cell')]},
            **{g+'_value': dict(type='ScalarVariable', variable=g) for g in ['gauge_cg', 'gauge_cell']},
            'heating': dict(type='ADElementIntegralMaterialProperty', block='domain', mat_prop='fracture_viscous_dissipation_w')}),
        ('ScalarKernels', {g: dict(type='AverageValueConstraint', variable=g, pp_name=g+'_mean', value=0)
                          for g in ['gauge_cg', 'gauge_cell']})]
    text = ''.join(section(title, [block(n, p) for n, p in values.items()]) for title, values in entries)
    text += '''[Executioner]
  type = Steady
  solve_type = NEWTON
  nl_abs_tol = 1e-11
  nl_rel_tol = 1e-11
  nl_max_its = 5
  petsc_options_iname = '-ksp_type -pc_type -pc_factor_mat_solver_type'
  petsc_options_value = 'preonly lu mumps'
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
        text = text.replace('  nl_max_its = 5', "  nl_max_its = 5\n  petsc_options = '-snes_test_jacobian'")
    path.write_text(text)


def audit(points, cells, boundary, output):
    with Dataset(str(output)+'.e') as e:
        xy = np.array([e['coordx'][:], e['coordy'][:]]).T
        lookup = {tuple(np.round(v, 10)): i for i, v in enumerate(points)}
        exodus_to_original = np.array([lookup[tuple(np.round(v, 10))] for v in xy])
        original_to_exodus = np.argsort(exodus_to_original)
        names = list(chartostring(e['name_nod_var'][:]))
        def nodal(v):
            return np.asarray(e[f'vals_nod_var{names.index(v)+1}'][-1])[original_to_exodus]
        velocity = np.array([nodal('vx'), nodal('vy')]).T
        pressure = nodal('pw')
        enames = list(chartostring(e['name_elem_var'][:]))
        bulk = list(e['eb_prop1'][:]).index(1)+1
        conn = exodus_to_original[np.asarray(e[f'connect{bulk}'][:])-1]
        keys = {tuple(sorted(map(int, ids))): i for i, ids in enumerate(conn)}
        order = [keys[tuple(sorted(map(int, ids)))] for ids in cells]
        def bulk_field(v):
            return np.asarray(e[f'vals_elem_var{enames.index(v)+1}eb{bulk}'][-1])[order]
        enrichment, compiled_h = bulk_field('pressure_cell'), bulk_field('cell_h')
        low = list(e['eb_prop1'][:]).index(10)+1
        lower_conn = exodus_to_original[np.asarray(e[f'connect{low}'][:])-1]
        reactions = np.asarray(e[f'vals_elem_var{enames.index("reaction")+1}eb{low}'][-1])
        reaction = {tuple(sorted(map(int, ids))): v for ids, v in zip(lower_conn, reactions)}
    with Path(str(output)+'.csv').open() as f:
        row = list(csv.DictReader(f))[-1]
    gauge_cg, gauge_cell = float(row['gauge_cg_value']), float(row['gauge_cell_value'])
    nodes, weights = np.polynomial.legendre.leggauss(5)
    volume = np.zeros(len(cells)); cg = np.zeros(len(points)); cell = np.zeros(len(cells))
    h = np.array([min(np.linalg.norm(points[a]-points[b]) for i, a in enumerate(ids[:4]) for b in ids[:4][i+1:]) for ids in cells])
    assert np.max(abs(h-compiled_h)) < 1e-11
    heating = body_work = pressure_volume_work = 0.
    for k, ids in enumerate(cells):
        xy = points[ids]
        for i, xi in enumerate(nodes):
            for j, eta in enumerate(nodes):
                N, dN = shape(xi, eta); mapping = xy.T@dN
                w = weights[i]*weights[j]*np.linalg.det(mapping)
                gradient = velocity[ids].T@dN@np.linalg.inv(mapping)
                velocity_qp = N@velocity[ids]; x, y = N@xy
                strain = np.zeros((3, 3)); strain[:2, :2] = (gradient+gradient.T)/2
                strain -= np.eye(3)*np.trace(strain)/3
                heating += w*2*np.sum(strain*strain)
                body_work += w*np.dot(velocity_qp, [-y/16, x/16])
                P = np.array([(1-xi)*(1-eta), (1+xi)*(1-eta), (1+xi)*(1+eta), (1-xi)*(1+eta)])/4
                dP = np.array([[-(1-eta), -(1-xi)], [(1-eta), -(1+xi)],
                               [(1+eta), (1+xi)], [-(1+eta), (1-xi)]])/4
                p = P@pressure[ids[:4]]+enrichment[k]
                cg[ids[:4]] += w*(-dP@np.linalg.inv(mapping)@velocity_qp+gauge_cg*P)
                pressure_volume_work -= w*p*np.trace(gradient)
                volume[k] += w
    sides = {}
    for k, ids in enumerate(cells):
        for a, b, m in [(0, 1, 4), (1, 2, 5), (2, 3, 6), (3, 0, 7)]:
            side = ids[[a, b, m]]
            sides.setdefault(tuple(sorted(map(int, side))), []).append((k, side))
    pressure_lift_work = reaction_work = tangential_motion = numerical_work = 0.
    normal_moments = []
    pair_cancellation = 0.
    for key, adjacent in sides.items():
        k, ids = adjacent[0]; xy = points[ids]
        moment = 0.
        for s, w in zip(nodes, weights):
            N = np.array([s*(s-1)/2, s*(s+1)/2, 1-s*s])
            tangent = np.array([s-.5, s+.5, -2*s])@xy
            length = np.linalg.norm(tangent); normal = np.array([tangent[1], -tangent[0]])/length
            v = N@velocity[ids]; flux = np.dot(v, normal)
            if len(adjacent) == 2:
                other, other_ids = adjacent[1]
                assert ids[0] == other_ids[1] and ids[1] == other_ids[0]
                N_other = np.array([s*(s+1)/2, s*(s-1)/2, 1-s*s])
                t_other = np.array([-s-.5, -s+.5, 2*s])@points[other_ids]
                length_other = np.linalg.norm(t_other)
                n_other = np.array([t_other[1], -t_other[0]])/length_other
                v_other = N_other@velocity[other_ids]
                penalty = 4/min(h[k], h[other])*3*(h[k]**2+h[other]**2)/14
                jump = enrichment[k]-enrichment[other]
                shared = .5*np.dot(v+v_other, normal)+penalty*jump
                shared_other = .5*np.dot(v_other+v, n_other)-penalty*jump
                contribution = w*length*shared
                contribution_other = w*length_other*shared_other
                cell[k] += contribution; cell[other] += contribution_other
                pair_cancellation += contribution+contribution_other
                numerical_work += w*length*penalty*jump*jump
            else:
                p = ((1-s)*pressure[ids[0]]+(1+s)*pressure[ids[1]])/2+enrichment[k]
                pressure_lift_work += w*length*p*flux
                reaction_work += w*length*reaction[key]*flux
                tangential_motion += w*length*(np.dot(v, tangent/length))**2
                moment += w*length*flux
        if len(adjacent) == 1:
            normal_moments.append(moment)
    cell += gauge_cell*volume
    power_defect = abs(heating+numerical_work-body_work)/max(abs(body_work), 1e-30)
    compiled_heat_defect = abs(heating/float(row['heating'])-1)
    assert np.max(abs(cell)) < 3e-11 and np.max(abs(cg)) < 3e-11, (np.max(abs(cell)), np.max(abs(cg)))
    assert max(abs(np.array(normal_moments))) < 3e-11
    assert max(abs(gauge_cg), abs(gauge_cell)) < 3e-11
    assert power_defect < 1e-8 and compiled_heat_defect < 1e-9
    assert tangential_motion > 1e-6 and abs(reaction_work)/abs(body_work) < 1e-9
    assert abs(pair_cancellation) < 3e-11
    return dict(maximum_cell_mass_residual=float(np.max(abs(cell))), maximum_CG_mass_residual=float(np.max(abs(cg))),
        zero_exterior_numerical_mass_flux=True, maximum_face_normal_volume_moment=float(max(abs(np.array(normal_moments)))),
        global_cell_mass_residual=float(np.sum(cell)), paired_facet_sum=pair_cancellation, gauge_cg=gauge_cg, gauge_cell=gauge_cell,
        viscous_heating=heating, compiled_heating_relative_defect=compiled_heat_defect, body_work=body_work,
        numerical_pressure_work=numerical_work, pressure_volume_work=pressure_volume_work,
        boundary_pressure_lift_work=pressure_lift_work, boundary_reaction_work=reaction_work,
        boundary_squared_tangential_velocity=tangential_motion, relative_power_defect=power_defect)


def main():
    parser = argparse.ArgumentParser(); parser.add_argument('--name', required=True)
    parser.add_argument('--cells', type=int, default=2); parser.add_argument('--jacobian', action='store_true')
    parser.add_argument('--app', default='moose_app/four_phase_fracture-opt')
    parser.add_argument('--ranks', type=int, choices=[1, 2], default=1)
    args = parser.parse_args()
    runtime = Path('.agent-runtime/reference-model/wilson-landis')/args.name
    output = Path('build/reference-model/wilson-landis')/args.name
    evidence = Path('validation/evidence/reference-model')/(args.name+'.json')
    assert not runtime.exists() and not output.with_suffix('.e').exists() and not evidence.exists()
    runtime.mkdir(parents=True)
    mesh, deck = runtime/'disk.msh', runtime/'flow.i'
    points, cells, boundary = quarter_disk(mesh, cells=args.cells, radial_cells=2*args.cells)
    generate(deck, mesh, args.jacobian)
    app = Path(args.app).resolve(); library = (app.parent/'lib/libfour_phase_fracture-opt.so.0').resolve()
    library_hash = sha(library); observed = set(); log_path = runtime/'flow.log'
    command = [str(app), '--n-threads=1', '-i', str(deck), 'Outputs/file_base='+str(output)]
    env = dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1')
    if args.ranks == 1:
        env['LD_PRELOAD'] = str(library)
    else:
        env.pop('LD_PRELOAD', None)
        command = ['mpiexec', '-n', str(args.ranks), 'env', 'LD_PRELOAD='+str(library), *command]
    observed_processes = {}
    with log_path.open('w') as log:
        child = subprocess.Popen(command, env=env, stdout=log, stderr=subprocess.STDOUT)
        while child.poll() is None:
            for proc in Path('/proc').glob('[0-9]*'):
                try:
                    argv = proc.joinpath('cmdline').read_bytes().decode().split('\0')
                    if argv[0] != str(app) or str(deck) not in argv:
                        continue
                    stat = proc.joinpath('stat').read_text().split(') ', 1)[1].split()
                    lines = proc.joinpath('maps').read_text().splitlines()
                    paths = {str(Path(l.split()[-1]).resolve()) for l in lines if 'libfour_phase_fracture-opt.so' in l}
                    if paths:
                        observed.update(paths)
                        observed_processes[proc.name] = dict(birth=stat[19], libraries={p: sha(p) for p in paths})
                except (FileNotFoundError, PermissionError, ProcessLookupError):
                    pass
            time.sleep(.02)
    (runtime/'exit.json').write_text(json.dumps(dict(exit_code=child.returncode, actual_libraries=sorted(observed)))+'\n')
    assert child.returncode == 0 and observed == {str(library)}, (child.returncode, log_path, observed)
    assert len(observed_processes) == args.ranks
    result = audit(points, cells, boundary, output)
    jacobian = [float(v) for v in re.findall(r'\|\|J - Jfd\|\|_F/\|\|J\|\|_F\s*=\s*([0-9.eE+-]+)', log_path.read_text())]
    if args.jacobian: assert jacobian and max(jacobian) < 2e-6
    assert sha(library) == library_hash
    paths = [Path(__file__), Path(__file__).with_name('circular_mesh.py'), mesh, deck, log_path, output.with_suffix('.e'), output.with_suffix('.csv')]
    evidence.write_text(json.dumps(dict(scope=__doc__, authority=['eq:active-normal-flow-field-row', 'eq:active-normal-flow-constraint-row',
        'eq:ct-flow-viscous-stress', 'eq:active-eg-phase-flux'], result=result, jacobian_defects=jacobian, command=command,
        library_sha256=library_hash, actual_libraries=sorted(observed), exit_code=child.returncode,
        MPI_ranks=args.ranks, observed_processes=observed_processes,
        bindings={str(p): sha(p) for p in paths}), indent=2)+'\n')
    print(result, flush=True)


if __name__ == '__main__':
    main()
