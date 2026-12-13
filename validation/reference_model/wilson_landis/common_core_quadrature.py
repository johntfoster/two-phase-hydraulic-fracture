"""Integrate over the common partition of two actual rectangular mesh cores.

Split at every edge of either grid before applying Gaussian quadrature.
This retains EG cell jumps and avoids interpolating one solution onto the
other mesh. Curved exterior elements are deliberately excluded.
"""
import numpy as np


def common_quadrature(left, right):
    x = np.unique(np.round(np.r_[left.x, right.x], 12))
    y = np.unique(np.round(np.r_[left.y, right.y], 12))
    np.testing.assert_allclose([left.x[0], left.x[-1], left.y[0], left.y[-1]],
        [right.x[0], right.x[-1], right.y[0], right.y[-1]], rtol=0, atol=1e-10)
    assert np.all(np.diff(x) > 1e-10) and np.all(np.diff(y) > 1e-10)
    x0, y0 = np.meshgrid(x[:-1], y[:-1])
    dx, dy = np.meshgrid(np.diff(x), np.diff(y))
    x0, y0, dx, dy = [v.ravel() for v in [x0, y0, dx, dy]]
    nodes, weights = np.polynomial.legendre.leggauss(3)
    for xi, wx in zip(nodes, weights):
        for eta, wy in zip(nodes, weights):
            yield x0+(1+xi)*dx/2, y0+(1+eta)*dy/2, wx*wy*dx*dy/4
