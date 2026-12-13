"""Batch the independent aggregate mechanical weak work on QUAD9 rectangles.

Keep the scalar auditor's volume/facet work, FE increment directions, trace
checks and thresholds. The mineral fractions use independently bracketed
roots; their analytic spatial gradients and work derivatives retain the
qualified Lambert-W reference, providing a root-consistency check.
"""
from pathlib import Path
import argparse
import copy
import hashlib
import json
import os
import time
os.environ['OPENBLAS_NUM_THREADS'] = '1'
os.environ['OMP_NUM_THREADS'] = '1'
import numpy as np
from netCDF4 import Dataset, chartostring
from model import Data
from transverse_mesh import reference_shapes, rectangular_layout
from intrinsic_fraction_gradient import rectangle_shape_hessians
from damaged_grain_field_reference import directional, fractions_and_gradient
from batched_bracketed_compliant_reference import evaluate
from accepted_history_snapshot import require_closed_history_data


def audit(case, omit_fraction_gradient=False):
    started, cpu = time.perf_counter(), time.process_time()
    E = Path('validation/evidence/reference-model')
    receipt = E/(case+'.json')
    run = json.loads(receipt.read_text())
    assert require_closed_history_data(run) and run['all_ranks_library_verified']
    p = run['parameters']; m = p['material']; beta = p['beta_s']
    assert p['material_interface'] == 'one_solid_s_g_w' and not p['matched']
    assert p['condense_solid_velocity'] and not p['freeze']
    assert beta == m['beta_s'] == (1/m['K_s'] if p['grain_compliance_choice'] == 'physical' else 0.)
    sha = lambda f: hashlib.sha256(Path(f).read_bytes()).hexdigest()
    controls = [E/(n+'.json') for n in ['finite-grain-compliance-field-reference-r1',
        'batched-bracketed-compliant-energy-controls-r1', 'batched-bracketed-suction-branch-controls-r1']]
    for path in [receipt, *controls]:
        result = json.loads(path.read_text())
        if path in controls:
            assert result['passed']
        for f, h in result['bindings'].items():
            assert sha(f) == h, f
    phases = ['g', 'w'] if p['gas'] else ['w']
    indices = [0, 1] if p['gas'] else [1]
    data = Data(G=np.array([m['G'], 0.]), K=np.array([m['K'], 0.]), Ks=np.array([m['K_s'], 1.]),
        phi0=np.array([m['reference_solid_fraction'], 0.]),
        rho0=np.array([m['reference_density'][0], 1., *m['reference_density'][1:]]),
        fluid_bulk=np.array([p.get('gas_bulk', 1.), p['water_bulk']]),
        Gc=np.array([m['toughness'], 0.]), ell=np.array([m['length'], 1.]),
        shape=np.array([m['degradation_shape'], 1.01]),
        capillary_offset=p.get('capillary_offset', 0.), capillary_curvature=p['capillary_curvature'])
    mechanical = copy.deepcopy(data)
    mechanical.fluid_bulk = np.zeros(2)
    mechanical.capillary_offset = mechanical.capillary_curvature = 0.
    exodus = Path('build/reference-model')/(case+'.e')
    initial_hash = sha(exodus)
    with Dataset(exodus) as f:
        assert f['connect1'].elem_type == 'QUAD9'
        conn = np.asarray(f['connect1'][:], dtype=int)-1
        X = np.column_stack([np.asarray(f['coordx'][:]), np.asarray(f['coordy'][:])])[conn]
        names = list(chartostring(f['name_nod_var'][:]))
        en = list(chartostring(f['name_elem_var'][:]))
        nod = {n:np.asarray(f[f'vals_nod_var{names.index(n)+1}'][:])[:, conn] for n in
               ['ux', 'uy', 'd', 'pw', 'sg']+['v'+phase+axis for phase in phases for axis in ['x', 'y']]}
        cell = {n:np.asarray(f[f'vals_elem_var{en.index(n)+1}eb1'][:])
                for n in ['pressure_cell', 'saturation_cell'] if n in en}
        times = np.asarray(f['time_whole'][:])
    assert len(times) > 1 and np.all(np.diff(times) > 0)
    layout = rectangular_layout(X); count = len(conn)
    u = np.stack([nod['ux'], nod['uy']], axis=-1)
    boundary = np.any((abs(X) < 1e-12)|(abs(X-6) < 1e-12), axis=-1)
    boundary_increment = float(np.max(abs(np.diff(u, axis=0)[:, boundary, :])))
    seed = (abs(X[:, :4, 1]-3) < 1e-8)&(X[:, :4, 0] >= 2-1e-12)&(X[:, :4, 0] <= 4+1e-12)
    seed_increment = float(np.max(abs(np.diff(nod['d'][:, :, :4], axis=0)[:, seed])))
    homogeneous = boundary_increment == 0. and seed_increment == 0.
    velocity = {phase:np.stack([nod['v'+phase+'x'], nod['v'+phase+'y']], axis=-1) for phase in phases}
    all_elements = np.arange(count)
    geometry_cache = {}

    def geometry(xi, eta):
        key = (float(xi), float(eta))
        if key not in geometry_cache:
            values = [reference_shapes(points, xi, eta) for points in X]
            H, Hd = rectangle_shape_hessians(xi, eta, layout['widths'], layout['heights'])
            geometry_cache[key] = (values[0][0], np.array([v[1] for v in values]), values[0][2],
                                  np.array([v[3] for v in values]), np.array([v[4] for v in values]), H, Hd)
        return geometry_cache[key]

    def state(k, xi, eta, elements, gradient=False):
        N, GG, P, BB, dets, HH, HHd = geometry(xi, eta)
        G, B, det = GG[elements], BB[elements], dets[elements]
        size = len(elements)
        F = np.broadcast_to(np.eye(3), (size, 3, 3)).copy()
        F[:, :2, :2] += np.einsum('eni,enj->eij', u[k, elements], G)
        d = nod['d'][k, elements, :4]@P
        grad = np.zeros((size, 3))
        grad[:, :2] = np.einsum('en,enj->ej', nod['d'][k, elements, :4], B)
        pw = nod['pw'][k, elements, :4]@P+cell['pressure_cell'][k, elements]
        S = nod['sg'][k, elements, :4]@P
        if 'saturation_cell' in cell:
            S += cell['saturation_cell'][k, elements]
        physical = evaluate(F, d, grad, pw, S, data, beta, include_energy=False)
        J, inverse = np.linalg.det(F), np.linalg.inv(F)
        dt = times[k]-times[k-1]
        du = u[k, elements]-u[k-1, elements]
        vs = np.einsum('n,eni->ei', N, du/dt)
        grad_vs = np.einsum('eni,enj->eij', du/dt, G)@inverse[:, :2, :2]
        solid_dilation = np.trace(grad_vs, axis1=-2, axis2=-1)
        g = -m['degradation_shape']*np.expm1(np.log((m['degradation_shape']-1)/m['degradation_shape'])*(1-d)**2)
        gradpw, gradS = np.zeros((size, 3)), np.zeros((size, 3))
        gradpw[:, :2] = np.einsum('en,enj->ej', nod['pw'][k, elements, :4], B)
        gradS[:, :2] = np.einsum('en,enj->ej', nod['sg'][k, elements, :4], B)
        result = dict(F=F, d=d, grad=grad, pE=physical['pE'], J=J, inverse=inverse,
                      reference_det=det, G=G, P=P, B=B)
        for phase, i in zip(phases, indices):
            phi = physical['fractions'][:, i]
            v = np.einsum('n,eni->ei', N, velocity[phase][k, elements])
            relative = np.zeros((size, 3)); relative[:, :2] = v-vs
            q = phi[:, None]*relative
            W = J[:, None]*np.einsum('eij,ej->ei', inverse, q)
            gradv = np.zeros((size, 3, 3))
            gradv[:, :2, :2] = np.einsum('eni,enj->eij', velocity[phase][k, elements], G)
            gradv = gradv@inverse
            sym = (gradv+np.swapaxes(gradv, -1, -2))/2
            dev = sym-np.eye(3)*np.trace(sym, axis1=-2, axis2=-1)[:, None, None]/3
            mu = m['gas_viscosity'] if phase == 'g' else m['water_viscosity']
            sf = S if phase == 'g' else 1-S
            result[phase] = dict(phi=phi, pressure=physical['pg' if phase == 'g' else 'pw'], W=W,
                relative=relative, drag=J*g*mu/(m['permeability']*(sf*sf+1e-4))*np.sum(q*q, axis=-1),
                shear=J*2*(1-g)*phi*mu*np.sum(dev*dev, axis=(-2, -1)),
                relative_dilation=np.trace(gradv, axis1=-2, axis2=-1)-solid_dilation,
                pressure_gradient=gradpw+(p['capillary_curvature']*gradS if phase == 'g' else 0.))
        if gradient:
            F_gradient = np.zeros((size, 3, 3, 3))
            F_gradient[:, :2] = np.einsum('eni,enjk->eijk', u[k, elements], HH[elements])
            damage_hessian = np.einsum('en,enjk->ejk', nod['d'][k, elements, :4], HHd[elements])
            exact = fractions_and_gradient(F, d, grad, pw, S, F_gradient, damage_hessian,
                                            gradpw, gradS, data, beta_s=beta)
            result['fraction_root_consistency_defect'] = float(np.max(abs(exact['fractions']-physical['fractions'])))
            for phase, i in zip(phases, indices):
                r = result[phase]
                fraction_term = np.sum(exact['spatial_fraction_gradient'][:, i]*r['relative'], axis=-1)
                if omit_fraction_gradient:
                    fraction_term = np.zeros_like(fraction_term)
                r['volume_pressure_power'] = -J*r['pressure']*(r['phi']*r['relative_dilation']+fraction_term)
        return result

    nodes, weights = np.polynomial.legendre.leggauss({'FIFTH':3, 'SEVENTH':4, 'NINTH':5}[p.get('quadrature_order', 'FIFTH')])
    faces = []
    for axis in [0, 1]:
        pairs = [(left, layout['grid'][(i+(axis == 0), j+(axis == 1))])
                 for (i, j), left in layout['grid'].items()
                 if (i+(axis == 0), j+(axis == 1)) in layout['grid']]
        left, right = np.array(pairs, int).T
        faces.append((axis, left, right, layout['heights' if axis == 0 else 'widths'][left]))
    records = []; cofactor_error = trace_error = gradient_error = 0.
    for k in range(1, len(times)):
        dt = times[k]-times[k-1]
        material = damage_heat = drag_heat = shear_heat = 0.
        pressure_volume = pressure_face = original_pressure_volume = original_pressure_face = 0.
        for xi, wx in zip(nodes, weights):
            for eta, wy in zip(nodes, weights):
                current = state(k, xi, eta, all_elements, True)
                dF = np.zeros((count, 3, 3)); dgrad = np.zeros((count, 3))
                dF[:, :2, :2] = np.einsum('eni,enj->eij', u[k]-u[k-1], current['G'])
                delta = nod['d'][k, :, :4]-nod['d'][k-1, :, :4]
                dd = delta@current['P']; dgrad[:, :2] = np.einsum('en,enj->ej', delta, current['B'])
                slope = directional(current['F'], current['d'], current['grad'], current['pE'],
                                    mechanical, dF, dd, dgrad, beta_s=beta)
                point_weights = wx*wy*current['reference_det']
                material += np.sum(point_weights*slope)/dt
                damage_heat += p.get('damage_viscosity', .001)*np.sum(point_weights*current['J']*(dd/dt)**2)
                gradient_error = max(gradient_error, current['fraction_root_consistency_defect'])
                for phase in phases:
                    r = current[phase]
                    drag_heat += np.sum(point_weights*r['drag'])
                    shear_heat += np.sum(point_weights*r['shear'])
                    original_pressure_volume += np.sum(point_weights*r['volume_pressure_power'])
                    pressure_volume += np.sum(point_weights*np.sum(r['pressure_gradient']*r['W'], axis=-1))
        for axis, left, right, edge_length in faces:
            normal = np.eye(3)[axis]
            for z, weight in zip(nodes, weights):
                l = state(k, 1 if axis == 0 else z, z if axis == 0 else 1, left)
                r = state(k, -1 if axis == 0 else z, z if axis == 0 else -1, right)
                lc = l['J'][:, None, None]*np.swapaxes(l['inverse'], -1, -2)
                rc = r['J'][:, None, None]*np.swapaxes(r['inverse'], -1, -2)
                cofactor_error = max(cofactor_error, float(np.max(abs(lc@normal-rc@normal))))
                for phase in phases:
                    lp, rp = l[phase], r[phase]
                    trace_error = max(trace_error, float(np.max(abs(lp['relative']-rp['relative']))))
                    normal_relative = np.sum(((lc+rc)/2@normal)*(lp['relative']+rp['relative'])/2, axis=-1)
                    original_pressure_face -= np.sum(edge_length*weight/2*(lp['pressure']+rp['pressure'])/2*(rp['phi']-lp['phi'])*normal_relative)
                    pressure_face -= np.sum(edge_length*weight/2*(lp['pressure']-rp['pressure'])*((lp['W']+rp['W'])/2@normal))
        new_upper = int(np.count_nonzero((nod['d'][k, :, :4] >= 1-1e-12)&(nod['d'][k-1, :, :4] < 1-1e-10)))
        pressure = original_pressure_volume+original_pressure_face
        weak = float(material+damage_heat+drag_heat+shear_heat+pressure)
        scale = max(abs(material), abs(damage_heat+drag_heat+shear_heat), abs(pressure), 1e-20)
        records.append(dict(time=float(times[k]), material_pressure_potential_direction_power=float(material),
            damage_dissipation=float(damage_heat), darcy_heating=float(drag_heat), intrinsic_shear_heating=float(shear_heat),
            pressure_volume_work=float(original_pressure_volume), centered_pressure_fraction_face_work=float(original_pressure_face),
            integrated_by_parts_pressure_work=float(pressure_volume+pressure_face),
            pressure_integration_by_parts_quadrature_difference=float(pressure-pressure_volume-pressure_face),
            absolute_weak_work_defect=weak, relative_weak_work_defect=abs(weak)/scale, new_upper_damage_vertices=new_upper,
            passed=bool(abs(weak)/scale < 2e-6 and new_upper == 0)))
    assert sha(exodus) == initial_hash
    paths = [Path(__file__), receipt, exodus, *controls]+[Path(__file__).with_name(n+'.py') for n in
        ['model', 'transverse_mesh', 'intrinsic_fraction_gradient', 'damaged_grain_field_reference',
         'batched_bracketed_compliant_reference', 'accepted_history_snapshot', 'verify_intrinsic_fracture_mechanical_work']]
    return dict(scope=__doc__, case=case, beta_s=beta, records=records,
        passed=all(r['passed'] for r in records) and cofactor_error < 1e-11 and trace_error < 1e-11 and gradient_error < 1e-12 and homogeneous,
        relative_work_gate=2e-6, fraction_root_consistency_gate=1e-12,
        maximum_essential_displacement_increment=boundary_increment, maximum_fixed_seed_damage_increment=seed_increment,
        homogeneous_essential_test_passed=homogeneous, maximum_fraction_root_consistency_defect=gradient_error,
        maximum_face_normal_cofactor_jump=cofactor_error, maximum_relative_velocity_trace_jump=trace_error,
        fraction_gradient_evaluation='analytic implicit scalar-root derivative with bracketed-root consistency check',
        reference_geometry='actual_affine_QUAD9_rectangles', omit_fraction_gradient=omit_fraction_gradient,
        accepted_history_snapshot=run.get('accepted_history_snapshot', False), source_run_completion_verified=run['exit_code'] == 0,
        compressible_fluid_free_energy_and_chemical_source_work_audited=False, propagation_or_energy_stability_established=False,
        physical_opening_resolution_verified=False, wall_seconds=time.perf_counter()-started, cpu_seconds=time.process_time()-cpu,
        bindings={str(f):sha(f) for f in paths})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case'); parser.add_argument('--name', required=True)
    args = parser.parse_args()
    output = Path('validation/evidence/reference-model')/(args.name+'.json')
    assert not output.exists()
    result = audit(args.case)
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(output, result['passed'], 'seconds', result['wall_seconds'], flush=True)
    assert result['passed'], 'Preserve raw failures; essential-test work is a separate audit.'


if __name__ == '__main__':
    main()
