"""Cache batched independent states for the scalar fluid-work assembly.

Keep two adjacent saved times and reuse actual QUAD9 reference geometry.
The mineral energy uses the qualified independent bracketed reference.
"""
from collections import OrderedDict
import numpy as np
from transverse_mesh import reference_shapes
from batched_bracketed_compliant_reference import evaluate


def factory(X, displacement, nod, cell, velocity, solid_velocity, layout,
            data, parameters, chemical):
    p = parameters; m = p['material']; beta = p['beta_s']
    assert beta == m['beta_s'] == (1/m['K_s'] if p['grain_compliance_choice'] == 'physical' else 0.)
    phases = ['g', 'w'] if p['gas'] else ['w']
    indices = dict(g=0, w=1)
    count = len(X); geometry = {}; saved = OrderedDict()
    def state(k, e, xi, eta):
        point = float(xi), float(eta)
        if point not in geometry:
            values = [reference_shapes(points, xi, eta) for points in X]
            N, P = values[0][0], values[0][2]
            assert all(np.array_equal(v[0], N) and np.array_equal(v[2], P) for v in values)
            geometry[point] = N, np.array([v[1] for v in values]), P, np.array([v[3] for v in values]), np.array([v[4] for v in values])
        N, G, P, B, det = geometry[point]
        if k not in saved:
            saved[k] = {}
            while len(saved) > 2:
                saved.popitem(last=False)
        saved.move_to_end(k)
        if point not in saved[k]:
            F = np.broadcast_to(np.eye(3), (count, 3, 3)).copy()
            F[:, :2, :2] += np.einsum('eni,enj->eij', displacement[k], G)
            J, inverse = np.linalg.det(F), np.linalg.inv(F)
            damage = nod['d'][k, :, :4]@P
            pressure = nod['pw'][k, :, :4]@P+cell['pressure_cell'][k]
            saturation = nod['sg'][k, :, :4]@P
            if 'saturation_cell' in cell:
                saturation += cell['saturation_cell'][k]
            gradient = np.zeros((count, 3))
            gradient[:, :2] = np.einsum('en,enj->ej', nod['d'][k, :, :4], B)
            physical = evaluate(F, damage, gradient, pressure, saturation, data, beta)
            assert np.all(J > 0) and all(np.all(physical['fractions'][:, indices[a]] > 0) for a in phases)
            g = -m['degradation_shape']*np.expm1(np.log((m['degradation_shape']-1)/m['degradation_shape'])*(1-damage)**2)
            metric = np.swapaxes(inverse, -1, -2)@np.diag([1., 1., 0.])@inverse/layout['hmin'][:, None, None]**2
            H = np.trace(metric, axis1=-2, axis2=-1)[:, None, None]*np.eye(3)+metric/3
            gradS = np.zeros((count, 3))
            gradS[:, :2] = np.einsum('en,enj->ej', nod['sg'][k, :, :4], B)
            result = dict(energy=physical['energy'], gradS=gradS)
            for a in phases:
                i = indices[a]; phase_pressure = physical['pg' if a == 'g' else 'pw']
                ratio = 1+phase_pressure/data.fluid_bulk[i] if data.fluid_bulk[i] else np.ones(count)
                rho = data.rho0[i+2]*ratio
                assert np.all(rho > 0)
                phi = physical['fractions'][:, i]
                relative = np.zeros((count, 3))
                relative[:, :2] = np.einsum('n,eni->ei', N, velocity[a][k]-solid_velocity[k])
                viscosity = m['gas_viscosity' if a == 'g' else 'water_viscosity']
                sf = saturation if a == 'g' else 1-saturation
                D = np.eye(3)*(viscosity*g/(m['permeability']*(sf*sf+1e-4)))[:, None, None]+H*(viscosity*(1-g)/phi)[:, None, None]
                mobility = (J*rho)[:, None, None]*inverse@np.linalg.solve(D, np.swapaxes(inverse, -1, -2))
                W = (J*rho)[:, None]*np.einsum('eij,ej->ei', inverse, phi[:, None]*relative)
                result[a] = dict(mass=physical['masses'][:, i], mu=chemical(phase_pressure, i),
                                 pressure=phase_pressure, rho=rho, W=W, mobility=mobility)
            saved[k][point] = result
        cached = saved[k][point]
        result = dict(energy=cached['energy'][e], N=N, P=P, B=B[e], reference_det=det[e], gradS=cached['gradS'][e])
        result.update({a:{key:value[e] for key,value in cached[a].items()} for a in phases})
        return result
    return state
