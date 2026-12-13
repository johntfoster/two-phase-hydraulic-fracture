"""Batch the explicit essential-boundary test lift on reference rectangles.

Retain essential_boundary_work.work's four work contributions and support
definition. All saved states remain raw. Only the virtual boundary test is
extended by zero to interior nodes. Cache reference interpolation geometry
across time steps; do not approximate or discard small boundary increments.
"""
import copy
import numpy as np
from model import Data
from transverse_mesh import reference_shapes, rectangular_layout
from intrinsic_fraction_gradient import rectangle_shape_hessians
from damaged_grain_field_reference import directional, fractions_and_gradient
from batched_bracketed_compliant_reference import evaluate
from essential_boundary_work import test_lift


class Reference:
    def __init__(self, X, parameters, beta_s):
        self.X = np.asarray(X)
        self.p = parameters
        self.beta = beta_s
        m = parameters['material']
        assert beta_s == m['beta_s'] == parameters['beta_s']
        self.m = m
        self.phases = ['g', 'w'] if parameters['gas'] else ['w']
        self.indices = [0, 1] if parameters['gas'] else [1]
        self.layout = rectangular_layout(X)
        self.data = Data(G=np.array([m['G'], 0.]), K=np.array([m['K'], 0.]), Ks=np.array([m['K_s'], 1.]),
            phi0=np.array([m['reference_solid_fraction'], 0.]),
            rho0=np.array([m['reference_density'][0], 1., *m['reference_density'][1:]]),
            fluid_bulk=np.array([parameters.get('gas_bulk', 1.), parameters['water_bulk']]),
            Gc=np.array([m['toughness'], 0.]), ell=np.array([m['length'], 1.]),
            shape=np.array([m['degradation_shape'], 1.01]),
            capillary_offset=parameters.get('capillary_offset', 0.), capillary_curvature=parameters['capillary_curvature'])
        self.mechanical = copy.deepcopy(self.data)
        self.mechanical.fluid_bulk = np.zeros(2)
        self.mechanical.capillary_offset = self.mechanical.capillary_curvature = 0.
        self.nodes, self.weights = np.polynomial.legendre.leggauss(
            {'FIFTH':3, 'SEVENTH':4, 'NINTH':5}[parameters.get('quadrature_order', 'FIFTH')])
        self.cache = {}

    def geometry(self, xi, eta, elements):
        key = (float(xi), float(eta))
        if key not in self.cache:
            values = [reference_shapes(points, xi, eta) for points in self.X]
            self.cache[key] = (values[0][0], np.array([v[1] for v in values]), values[0][2],
                               np.array([v[3] for v in values]), np.array([v[4] for v in values]))
        N, G, P, B, det = self.cache[key]
        return N, G[elements], P, B[elements], det[elements]

    def work(self, u, old_u, damage, pw, saturation, velocity, dt):
        m, data, phases, indices = self.m, self.data, self.phases, self.indices
        solid_velocity = (u-old_u)/dt
        lift = test_lift(self.X, solid_velocity)
        supported = np.flatnonzero(np.any(lift != 0., axis=(1, 2)))
        zero = dict(material_lift_work=0., pressure_volume_lift_work=0., pressure_facet_lift_work=0.,
                    negative_drag_lift_work=0., essential_test_work=0., support_cells=0)
        if not len(supported):
            return zero

        def state(elements, xi, eta, gradients=False):
            N, G, P, B, det = self.geometry(xi, eta, elements)
            size = len(elements)
            F = np.broadcast_to(np.eye(3), (size, 3, 3)).copy()
            F[:, :2, :2] += np.einsum('eni,enj->eij', u[elements], G)
            d = damage[elements]@P
            gradient = np.zeros((size, 3))
            gradient[:, :2] = np.einsum('en,enj->ej', damage[elements], B)
            pressure, S = pw[elements]@P, saturation[elements]@P
            values = evaluate(F, d, gradient, pressure, S, data, self.beta, include_energy=False)
            J, inverse = np.linalg.det(F), np.linalg.inv(F)
            b = np.zeros((size, 3)); b[:, :2] = np.einsum('n,eni->ei', N, lift[elements])
            gb = np.zeros((size, 3, 3)); gb[:, :2, :2] = np.einsum('eni,enj->eij', lift[elements], G)
            result = dict(F=F, d=d, gradient=gradient, J=J, inverse=inverse, b=b, gb=gb,
                          spatial_gb=gb@inverse, det=det, values=values)
            if gradients:
                H, Hd = rectangle_shape_hessians(xi, eta, self.layout['widths'][elements], self.layout['heights'][elements])
                Fgradient = np.zeros((size, 3, 3, 3))
                Fgradient[:, :2] = np.einsum('eni,enjk->eijk', u[elements], H)
                gradpw, gradS = np.zeros((size, 3)), np.zeros((size, 3))
                gradpw[:, :2] = np.einsum('en,enj->ej', pw[elements], B)
                gradS[:, :2] = np.einsum('en,enj->ej', saturation[elements], B)
                exact = fractions_and_gradient(F, d, gradient, pressure, S, Fgradient,
                    np.einsum('en,enjk->ejk', damage[elements], Hd), gradpw, gradS, data, beta_s=self.beta)
                assert np.max(abs(exact['fractions']-values['fractions'])) < 1e-12
                result['fraction_gradient'] = exact['spatial_fraction_gradient']
                result['relative'] = {}
                for phase in phases:
                    relative = np.zeros((size, 3))
                    relative[:, :2] = np.einsum('n,eni->ei', N, velocity[phase][elements]-solid_velocity[elements])
                    result['relative'][phase] = relative
                result['saturation'] = S
            return result

        material = pressure_volume = drag = pressure_face = 0.
        for xi, wx in zip(self.nodes, self.weights):
            for eta, wy in zip(self.nodes, self.weights):
                r = state(supported, xi, eta, True)
                weight = wx*wy*r['det']
                material += np.sum(weight*directional(r['F'], r['d'], r['gradient'], r['values']['pE'],
                    self.mechanical, r['gb'], np.zeros(len(supported)), np.zeros((len(supported), 3)), beta_s=self.beta))
                g = -m['degradation_shape']*np.expm1(np.log((m['degradation_shape']-1)/m['degradation_shape'])*(1-r['d'])**2)
                for phase, i in zip(phases, indices):
                    phi = r['values']['fractions'][:, i]
                    pressure = r['values']['pg' if phase == 'g' else 'pw']
                    divergence = phi*np.trace(r['spatial_gb'], axis1=-2, axis2=-1)
                    divergence += np.sum(r['fraction_gradient'][:, i]*r['b'], axis=-1)
                    pressure_volume += np.sum(weight*r['J']*pressure*divergence)
                    sf = r['saturation'] if phase == 'g' else 1-r['saturation']
                    mu = m['gas_viscosity'] if phase == 'g' else m['water_viscosity']
                    D = g*mu/(m['permeability']*(sf*sf+1e-4))
                    drag -= np.sum(weight*r['J']*D*phi*phi*np.sum(r['relative'][phase]*r['b'], axis=-1))
        support = set(supported)
        for axis in [0, 1]:
            pairs = [(left, self.layout['grid'][(i+(axis == 0), j+(axis == 1))])
                     for (i, j), left in self.layout['grid'].items()
                     if (i+(axis == 0), j+(axis == 1)) in self.layout['grid']
                     and (left in support or self.layout['grid'][(i+(axis == 0), j+(axis == 1))] in support)]
            if not pairs:
                continue
            left, right = np.array(pairs, int).T
            edge = self.layout['heights' if axis == 0 else 'widths'][left]
            normal = np.eye(3)[axis]
            for z, w in zip(self.nodes, self.weights):
                l = state(left, 1 if axis == 0 else z, z if axis == 0 else 1)
                r = state(right, -1 if axis == 0 else z, z if axis == 0 else -1)
                lc = l['J'][:, None, None]*np.swapaxes(l['inverse'], -1, -2)
                rc = r['J'][:, None, None]*np.swapaxes(r['inverse'], -1, -2)
                cn = ((lc+rc)@normal)/2
                dot = np.sum(cn*(l['b']+r['b'])/2, axis=-1)
                for phase, index in zip(phases, indices):
                    key = 'pg' if phase == 'g' else 'pw'
                    pressure_face += np.sum(edge*w/2*.5*(l['values'][key]+r['values'][key])
                        *(r['values']['fractions'][:, index]-l['values']['fractions'][:, index])*dot)
        return dict(material_lift_work=float(material), pressure_volume_lift_work=float(pressure_volume),
            pressure_facet_lift_work=float(pressure_face), negative_drag_lift_work=float(drag),
            essential_test_work=float(material+pressure_volume+pressure_face+drag), support_cells=len(supported))
