"""Cached Q2 path lengths with the original partial-cell Gauss panels.

Complete-cell lengths are reused. Each end panel keeps the original interval
and Gauss order, including when both endpoints lie in one cell.
"""
import numpy as np
from fast_q2_centerline import _cells, _order


def arclength(edges, tangent, left, right, order=16):
    cells = _cells(edges, tangent)
    x = cells['edges']
    if not x[0] <= left <= right <= x[-1]:
        raise ValueError('Arclength interval outside the path.')
    if left == right:
        return 0.
    z, w, prefix = _order(cells, order)
    i = min(int(np.searchsorted(x, left, side='right')-1), len(x)-2)
    j = max(int(np.searchsorted(x, right, side='left')-1), 0)

    def panel(cell, low, high):
        lo, hi = 2*(np.array([low, high])-x[cell])/cells['widths'][cell]-1
        local = (lo+hi)/2+(hi-lo)/2*z
        speed = np.linalg.norm(cells['constant'][cell]+local[:, None]*cells['linear'][cell], axis=-1)
        return (high-low)/2*(speed@w)

    if i == j:
        return float(panel(i, left, right))
    return float(panel(i, left, x[i+1])+prefix[j]-prefix[i+1]+panel(j, x[j], right))
