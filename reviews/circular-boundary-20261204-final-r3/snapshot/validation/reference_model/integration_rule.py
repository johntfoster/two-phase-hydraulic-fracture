"""One-dimensional integration rules used by independent benchmark ledgers."""
import numpy as np
from numpy.polynomial.legendre import Legendre, leggauss

ORDERS = {'FIFTH': 5, 'NINTH': 9, 'ELEVENTH': 11, 'FIFTEENTH': 15}


def rule(order='FIFTH', kind='GAUSS'):
    degree = ORDERS[order]
    if kind == 'GAUSS':
        return leggauss((degree+2)//2)
    if kind == 'GAUSS_LOBATTO':
        count = (degree+4)//2
        polynomial = Legendre.basis(count-1)
        points = np.r_[-1., polynomial.deriv().roots(), 1.]
        weights = 2/(count*(count-1)*polynomial(points)**2)
        return points, weights
    raise ValueError('Unsupported recorded integration rule: '+kind)
