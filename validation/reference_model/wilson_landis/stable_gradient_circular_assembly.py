"""Reference QUAD9 virtual work from primitive displacement gradients.

Keep the original quadrature, fields and damage inequality projection.
"""
import numpy as np
from circular_kgd_fields import basis
from stable_gradient_pressure_potential import directional
from audit_explicit_pressurized_equilibrium import inactive

def assemble(X, conn, count_nodes, u, d, pressure, data, nodes, weights):
    count = len(conn)
    mechanics = np.zeros((count_nodes, 2))
    local = np.zeros(count_nodes)
    gradient_part = np.zeros(count_nodes)
    for xi, wx in zip(nodes, weights):
        for eta, wy in zip(nodes, weights):
            _, G, P, B = [v[0] for v in basis(xi, eta)]
            jac = np.einsum('eni,nj->eij', X, G)
            det = np.linalg.det(jac)
            assert np.all(det > 0)
            inverse = np.linalg.inv(jac)
            Gx, Bx = G@inverse, B@inverse
            H = np.zeros((count, 3, 3))
            H[:, :2, :2] = np.einsum('eni,enj->eij', u[conn], Gx)
            damage = d[conn[:, :4]]@P
            gradient = np.zeros((count, 3))
            gradient[:, :2] = np.einsum('en,enj->ej', d[conn[:, :4]], Bx)
            pressure_q = pressure[conn[:, :4]]@P
            dv = wx*wy*det
            zH, zd, zg = np.zeros_like(H), np.zeros(count), np.zeros_like(gradient)
            for node in range(9):
                for component in range(2):
                    delta = zH.copy()
                    delta[:, component, :2] = Gx[:, node]
                    value = directional(H, damage, gradient, pressure_q, data,
                                        delta, zd, zg, beta_s=0.)
                    np.add.at(mechanics[:, component], conn[:, node], dv*value)
            for node in range(4):
                value = directional(H, damage, gradient, pressure_q, data,
                                    zH, np.full(count, P[node]), zg, beta_s=0.)
                np.add.at(local, conn[:, node], dv*value)
                delta = zg.copy()
                delta[:, :2] = Bx[:, node]
                value = directional(H, damage, gradient, pressure_q, data,
                                    zH, zd, delta, beta_s=0.)
                np.add.at(gradient_part, conn[:, node], dv*value)
    return mechanics, local, gradient_part
