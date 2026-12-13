"""Independent boundary saddle assembly with the active finite-state flux.

Volume mass matrices anchor this algebraic diagnostic; they are not flow
equations or another solid model. Phase conservation remains a separate gate.
"""
from pathlib import Path
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import time
import numpy as np
from netCDF4 import Dataset, chartostring
from scipy.sparse import lil_matrix, bmat, block_diag, csr_matrix
from scipy.sparse.linalg import spsolve

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from input_file import block, section
from model import evaluate
from circular_mesh import quarter_disk, shape
from verify_circular_finite_solid import material


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def generate(path, mesh, F, flux_form, coupled_state=False):
    data = material(True)
    active = dict(type='ADReferenceDamageEnergy', block='domain', displacements="'ux uy'",
                  damage='d', pressure_w='pw', gas_saturation='sg', capillary_offset=0, capillary_curvature=0)
    for name, values in [('G', data.G), ('K', data.K), ('K_s', data.Ks), ('reference_fraction', data.phi0),
                         ('reference_density', data.rho0), ('fluid_bulk', data.fluid_bulk), ('toughness', data.Gc),
                         ('length', data.ell), ('degradation_shape', data.shape)]:
        active[name] = "'"+' '.join(map(str, values))+"'"
    functions = dict(fx=dict(type='ParsedFunction', expression="'.1*x+.005*x*y'"),
                     fy=dict(type='ParsedFunction', expression="'-.07*y+.004*x*y'"),
                     pw=dict(type='ParsedFunction', expression="'.04+.01*x/16'"))
    for i, v in enumerate(['ux', 'uy']):
        functions[v] = dict(type='ParsedFunction', expression=f"'{F[i,0]-(i==0)}*x+{F[i,1]-(i==1)}*y'")
    aux = {v: dict(order='SECOND', block='domain') for v in ['ux', 'uy', 'pw', 'd', 'sg', 'zero']}
    aux['d']['initial_condition'] = .2
    aux['sg']['initial_condition'] = .25
    boundary = "'outer symmetry_x symmetry_y'"
    flow = dict(type='ADFractureFluidBalance', block='domain', phase='w', velocity="'qx qy'", solid_velocity="'zero zero'",
                damage='d', mass_property='fracture_water_reference_mass', fraction_property='fracture_water_fraction',
                fraction_gradient_property='fracture_water_fraction_gradient', pressure_property='fracture_pressure_w',
                viscosity=1, permeability=1, include_inertia='false', relative_volume_flux_form=str(flux_form).lower())
    entries = [('Mesh', dict(disk=dict(type='FileMeshGenerator', file=str(mesh.resolve())),
                 faces=dict(type='LowerDBlockFromSidesetGenerator', input='disk', sidesets=boundary,
                            new_block_id=10, new_block_name='BOUNDARY_SIDE_LOWERD_SUBDOMAIN_NORMAL_FLOW'))),
        ('Variables', dict(qx=dict(order='SECOND', block='domain'), qy=dict(order='SECOND', block='domain'),
                           reaction=dict(family='MONOMIAL', order='CONSTANT', block=10))),
        ('AuxVariables', aux), ('Functions', functions),
        ('ICs', {v: dict(type='FunctionIC', variable=v, function=v) for v in ['ux', 'uy', 'pw']}),
        ('Materials', dict(active=active, flow=flow,
             boundary_marker=dict(type='GenericConstantMaterial', block=10,
                                  prop_names='unused_boundary_marker', prop_values=0))),
        ('Kernels', {**{v: dict(type='ADReaction', block='domain', variable=v) for v in ['qx', 'qy']},
                     **{v+'_load': dict(type='ADBodyForce', block='domain', variable=v, function=f) for v, f in [('qx', 'fx'), ('qy', 'fy')]}}),
        ('BCs', {v: dict(type='ADPhaseNoNormalFlow', variable=v, component=i, boundary=boundary, multiplier='reaction',
                         pressure='fracture_pressure_w', fraction='fracture_water_fraction',
                         relative_volume_flux_form=str(flux_form).lower(), negative_volume_flux='fracture_volume_gradient_w')
                 for i, v in enumerate(['qx', 'qy'])})]
    if coupled_state:
        groups = dict(entries)
        for v in ['ux', 'uy', 'pw', 'd', 'sg']:
            groups['Variables'][v] = groups['AuxVariables'].pop(v)
            if v in ['pw', 'd', 'sg']:
                groups['Variables'][v]['order'] = 'FIRST'
            groups['Kernels'][v] = dict(type='ADReaction', block='domain', variable=v)
            function = v if v in ['ux', 'uy', 'pw'] else v+'_target'
            if v in ['d', 'sg']:
                functions[function] = dict(type='ConstantFunction', value=.2 if v == 'd' else .25)
            groups['Kernels'][v+'_load'] = dict(type='ADBodyForce', block='domain', variable=v, function=function)
        for v in ['pressure_cell', 'saturation_cell']:
            groups['Variables'][v] = dict(family='MONOMIAL', order='CONSTANT', block='domain')
            groups['Kernels'][v] = dict(type='ADReaction', block='domain', variable=v)
        active['pressure_enrichment'] = 'pressure_cell'
        active['saturation_enrichment'] = 'saturation_cell'
        for v, f in [('qx', 'fx'), ('qy', 'fy')]:
            groups['ICs'][v] = dict(type='FunctionIC', variable=v, function=f)
    path.write_text(''.join(section(title, [block(n, p) for n, p in values.items()]) for title, values in entries)+'''
[Executioner]
  type = Steady
  solve_type = NEWTON
  nl_abs_tol = 1e-11
  nl_rel_tol = 1e-11
  nl_max_its = 5
  petsc_options = '-snes_test_jacobian'
  petsc_options_iname = '-ksp_type -pc_type -pc_factor_mat_solver_type'
  petsc_options_value = 'preonly lu mumps'
  [Quadrature]
    order = NINTH
  []
[]
[Outputs]
  exodus = true
[]
''')


def matrices(points, cells, boundary, F, flux_form, coupled_state=False):
    count = len(points)
    M = lil_matrix((count, count)); B = np.zeros((len(boundary), 2*count))
    load = np.zeros((count, 2)); lift = np.zeros((count, 2))
    nodes, weights = np.polynomial.legendre.leggauss(5)
    F3 = np.eye(3); F3[:2, :2] = F
    cofactor = np.linalg.det(F)*np.linalg.inv(F).T
    data = material(True)
    vertices = sorted(set(int(i) for ids in cells for i in ids[:4]))
    vertex_index = {v: i for i, v in enumerate(vertices)}
    P = lil_matrix((len(vertices), len(vertices))); pressure_load = np.zeros(len(vertices))
    for ids in cells:
        xy = points[ids]
        for i, xi in enumerate(nodes):
            for j, eta in enumerate(nodes):
                N, dN = shape(xi, eta); x, y = N@xy
                w = weights[i]*weights[j]*np.linalg.det(xy.T@dN)
                local = w*np.outer(N, N)
                if coupled_state:
                    P1 = np.array([(1-xi)*(1-eta), (1+xi)*(1-eta),
                                   (1+xi)*(1+eta), (1-xi)*(1+eta)])/4
                    loc = [vertex_index[int(v)] for v in ids[:4]]
                    pressure_load[loc] += w*P1*(.04+.01*x/16)
                    for a, ia in enumerate(loc):
                        for b, ib in enumerate(loc): P[ia, ib] += w*P1[a]*P1[b]
                load[ids] += w*N[:, None]*np.array([.1*x+.005*x*y, -.07*y+.004*x*y])
                for a, ia in enumerate(ids):
                    for b, ib in enumerate(ids): M[ia, ib] += local[a, b]
    pressure_projection = None
    if coupled_state:
        pressure_projection = np.full(count, np.nan)
        pressure_projection[vertices] = spsolve(P.tocsr(), pressure_load)
    for row, (_, ids) in enumerate(boundary):
        ids = np.array(ids)-1; xy = points[ids]
        for s, w in zip(nodes, weights):
            N = np.array([s*(s-1)/2, s*(s+1)/2, 1-s*s])
            tangent = np.array([s-.5, s+.5, -2*s])@xy
            normal_measure = np.array([tangent[1], -tangent[0]])
            x, y = N@xy; pressure = .04+.01*x/16
            if coupled_state:
                pressure = ((1-s)*pressure_projection[ids[0]]+(1+s)*pressure_projection[ids[1]])/2
            fraction = evaluate(F3, .2, np.zeros(3), pressure, .25, data)['fractions'][1]
            a = cofactor@normal_measure*(1 if flux_form else fraction)
            for c in range(2):
                B[row, c*count+ids] += w*N*a[c]
                lift[ids, c] += w*N*pressure*a[c]
    mass = block_diag([M, M]).tocsr()
    A = bmat([[mass, csr_matrix(B.T)], [csr_matrix(B), None]], format='csr')
    rhs = np.r_[(load-lift).T.ravel(), np.zeros(len(boundary))]
    reference = spsolve(A, rhs)
    wrong = spsolve(A, np.r_[load.T.ravel(), np.zeros(len(boundary))])
    assert np.max(abs(wrong-reference)) > 1e-4
    return reference, A, rhs, B, lift.T.ravel(), pressure_projection


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--name', required=True)
    parser.add_argument('--app', default='moose_app/four_phase_fracture-opt')
    parser.add_argument('--cells', type=int, default=4)
    parser.add_argument('--case', type=int, choices=[0, 1, 2])
    parser.add_argument('--coupled-state', action='store_true')
    parser.add_argument('--ranks', type=int, choices=[1, 2], default=1)
    args = parser.parse_args()
    runtime = Path('.agent-runtime/reference-model/wilson-landis')/args.name
    output = Path('build/reference-model/wilson-landis')/args.name
    evidence = Path('validation/evidence/reference-model')/(args.name+'.json')
    assert not runtime.exists() and not output.exists() and not evidence.exists()
    runtime.mkdir(parents=True); output.mkdir(parents=True)
    app = Path(args.app).resolve(); library = (app.parent/'lib/libfour_phase_fracture-opt.so.0').resolve()
    library_hash = sha(library)
    env = dict(os.environ, LD_PRELOAD=str(library), OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1')
    records = []
    for case_index, (F, flux_form) in enumerate([(np.eye(2), True), (np.array([[1.04, .17], [-.03, .98]]), True),
                         (np.array([[1.04, .17], [-.03, .98]]), False)]):
        if args.case is not None and args.case != case_index:
            continue
        name = f'case{case_index}'; mesh = runtime/(name+'.msh'); deck = runtime/(name+'.i')
        points, cells, boundary = quarter_disk(mesh, cells=args.cells, radial_cells=2*args.cells)
        generate(deck, mesh, F, flux_form, args.coupled_state)
        reference, A, rhs, B, lift, pressure_projection = matrices(points, cells, boundary, F, flux_form, args.coupled_state)
        base = output/name; log_path = runtime/(name+'.log'); observed = set()
        command = [str(app), '--n-threads=1', '-i', str(deck), 'Outputs/file_base='+str(base)]
        if args.ranks > 1:
            command = ['mpiexec', '-n', str(args.ranks), 'env', 'LD_PRELOAD='+str(library), *command]
        launch_env = dict(env)
        if args.ranks > 1:
            launch_env.pop('LD_PRELOAD')
        observed_processes = {}
        with log_path.open('w') as log:
            child = subprocess.Popen(command, env=launch_env, stdout=log, stderr=subprocess.STDOUT)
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
        log_path.with_suffix('.exit.json').write_text(json.dumps(dict(exit_code=child.returncode, actual_libraries=sorted(observed)))+'\n')
        assert child.returncode == 0, (name, child.returncode, log_path)
        assert observed == {str(library)}
        assert len(observed_processes) == args.ranks
        with Dataset(str(base)+'.e') as e:
            xy = np.array([e['coordx'][:], e['coordy'][:]]).T
            names = list(chartostring(e['name_nod_var'][:]))
            lookup = {tuple(np.round(v, 10)): i for i, v in enumerate(xy)}
            indices = [lookup[tuple(np.round(v, 10))] for v in points]
            field = np.concatenate([np.asarray(e[f'vals_nod_var{names.index(v)+1}'][-1])[indices] for v in ['qx', 'qy']])
            enames = list(chartostring(e['name_elem_var'][:]))
            ib = list(e['eb_prop1'][:]).index(10)+1
            conn = np.asarray(e[f'connect{ib}'][:])-1
            reactions = np.asarray(e[f'vals_elem_var{enames.index("reaction")+1}eb{ib}'][-1])
            keyed = {tuple(sorted(map(int, ids))): value for ids, value in zip(conn, reactions)}
            multiplier = np.array([keyed[tuple(sorted(lookup[tuple(np.round(points[i-1], 10))] for i in ids))] for _, ids in boundary])
            state_defect = None
            if args.coupled_state:
                def nodal(v):
                    return np.asarray(e[f'vals_nod_var{names.index(v)+1}'][-1])[indices]
                u = np.array([nodal(v) for v in ['ux', 'uy']]).T
                mask = np.isfinite(pressure_projection)
                state_defect = max(float(np.max(abs(u-points@(F-np.eye(2)).T))),
                    float(np.max(abs(nodal('pw')[mask]-pressure_projection[mask]))),
                    float(np.max(abs(nodal('d')[mask]-.2))), float(np.max(abs(nodal('sg')[mask]-.25))))
                ibulk = list(e['eb_prop1'][:]).index(1)+1
                for v in ['pressure_cell', 'saturation_cell']:
                    state_defect = max(state_defect, float(np.max(abs(e[f'vals_elem_var{enames.index(v)+1}eb{ibulk}'][-1]))))
                assert state_defect < 2e-11, state_defect
        actual = np.r_[field, multiplier]
        error = np.max(abs(actual-reference))/max(1., np.max(abs(reference)))
        residual = np.max(abs(A@actual-rhs))
        constraint = np.max(abs(B@field))
        reaction_work = float(multiplier@B@field)
        pressure_work = float(lift@field)
        jac = [float(v) for v in re.findall(r'\|\|J - Jfd\|\|_F/\|\|J\|\|_F\s*=\s*([0-9.eE+-]+)', log_path.read_text())]
        assert error < 2e-9 and residual < 2e-9 and constraint < 2e-10, (error, residual, constraint)
        assert abs(reaction_work) < 2e-9 and abs(pressure_work) > 1e-6
        assert jac and max(jac) < 2e-6
        records.append(dict(F=F.tolist(), relative_volume_flux_form=flux_form, solution_relative_defect=float(error),
                            residual_maximum=float(residual), mean_flux_constraint_maximum=float(constraint),
                            reaction_work=reaction_work, pressure_lift_work=pressure_work, jacobian_defects=jac,
                            independent_state_anchor_maximum_defect=state_defect,
                            actual_libraries=sorted(observed), observed_processes=observed_processes,
                            compiled_solution=actual.tolist(), command=command, exit_code=child.returncode,
                            bindings={str(p): sha(p) for p in [mesh, deck, log_path, Path(str(base)+'.e')]}))
        print(name, error, residual, constraint, max(jac), flush=True)
    assert sha(library) == library_hash
    evidence.write_text(json.dumps(dict(scope='Independent boundary saddle diagnostic with the active finite-state phase flux. Algebraic volume and optional state mass anchors only; no physical bulk-flow, phase-conservation or source-figure claim.',
        coupled_state_Jacobian=args.coupled_state, MPI_ranks=args.ranks, core_subdivisions=args.cells,
        authority=['eq:active-normal-flow-field-row', 'eq:active-normal-flow-constraint-row'], cases=records,
        library=str(library), library_sha256=library_hash, app_sha256=sha(app),
        source_sha256={str(p): sha(p) for p in [Path(__file__), Path(__file__).with_name('circular_mesh.py'), Path(__file__).with_name('verify_circular_finite_solid.py')]}), indent=2)+'\n')


if __name__ == '__main__':
    main()
