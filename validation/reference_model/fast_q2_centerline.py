"""Reuse the exact linear tangent on each straight-reference Q2 edge.

The current path may curve. Integrate its speed with the requested original
Gauss order and cache complete-cell lengths. Partial-cell integrals retain
that order. This is a geometry evaluation change, not a straight-current-path
or constant-stretch approximation.
"""
import weakref
import numpy as np

_cache = weakref.WeakKeyDictionary()


def _cells(edges, tangent):
    edges = np.asarray(edges, float)
    assert edges.ndim == 1 and np.all(np.diff(edges) > 0)
    if tangent in _cache:
        result = _cache[tangent]
        assert np.array_equal(edges, result['edges'])
        return result
    width = np.diff(edges)
    midpoint = (edges[:-1]+edges[1:])/2
    offset = width/(2*np.sqrt(3.))
    minus = np.asarray([tangent(x) for x in midpoint-offset])
    plus = np.asarray([tangent(x) for x in midpoint+offset])
    constant = (plus+minus)/2
    linear = (plus-minus)*np.sqrt(3.)/2
    assert constant.ndim == 2 and np.all(np.isfinite(constant)) and np.all(np.isfinite(linear))
    for z in [-.8, 0., .8]:
        actual = np.asarray([tangent(x) for x in midpoint+z*width/2])
        expected = constant+z*linear
        assert np.max(abs(actual-expected)) <= 2e-12*max(1., np.max(abs(actual))), 'Path tangent is not linear on a Q2 reference edge.'
    result = dict(edges=edges.copy(), widths=width, constant=constant, linear=linear, orders={})
    _cache[tangent] = result
    return result


def _order(cells, order):
    if order not in cells['orders']:
        z, w = np.polynomial.legendre.leggauss(order)
        speed = np.linalg.norm(cells['constant'][:, None, :]+cells['linear'][:, None, :]*z[None, :, None], axis=-1)
        lengths = cells['widths']/2*(speed@w)
        cells['orders'][order] = z, w, np.r_[0., np.cumsum(lengths)]
    return cells['orders'][order]


def arclength(edges, tangent, left, right, order=16):
    cells = _cells(edges, tangent)
    x = cells['edges']
    if not x[0] <= left <= right <= x[-1]:
        raise ValueError('Arclength interval outside the path.')
    z, w, prefix = _order(cells, order)

    def primitive(point):
        if point == x[-1]:
            return prefix[-1]
        i = int(np.searchsorted(x, point, side='right')-1)
        length = point-x[i]
        local = -1+length/cells['widths'][i]*(z+1)
        speed = np.linalg.norm(cells['constant'][i]+local[:, None]*cells['linear'][i], axis=-1)
        return prefix[i]+length/2*(speed@w)

    return float(primitive(right)-primitive(left))
