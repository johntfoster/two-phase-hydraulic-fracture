"""Locate points on the actual affine rectangular core of a QUAD9 mesh.

Curved exterior cells remain outside this lookup. Full core geometry, including
midsides and centers, is checked before sampling. Interior ties use the cell
to the right and above, retaining a documented one-sided enriched trace.
"""
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from transverse_mesh import rectangular_layout


class RectangularCore:
    def __init__(self, cells, width, height):
        cells = np.asarray(cells, float)
        if width <= 0 or height <= 0 or cells.ndim != 3 or cells.shape[1:] != (9, 2):
            raise ValueError('Require positive core dimensions and QUAD9 reference geometry.')
        inside = np.all((cells >= -1e-10) & (cells <= np.array([width, height])+1e-10), axis=(1, 2))
        self.elements = np.flatnonzero(inside)
        if not len(self.elements):
            raise ValueError('No cells cover the declared rectangular core.')
        self.layout = rectangular_layout(cells[self.elements])
        self.x = self.layout['x_edges']; self.y = self.layout['y_edges']
        if np.max(abs(np.array([self.x[0], self.x[-1], self.y[0], self.y[-1]])-[0, width, 0, height])) > 1e-10:
            raise ValueError('Actual core edges do not span the declared domain.')

    def locate(self, x, y):
        x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float))
        if not np.all(np.isfinite(x)) or not np.all(np.isfinite(y)):
            raise ValueError('Nonfinite trace coordinate.')
        if np.any((x < self.x[0]) | (x > self.x[-1]) | (y < self.y[0]) | (y > self.y[-1])):
            raise ValueError('Trace point lies outside the actual rectangular core.')
        i = np.minimum(np.searchsorted(self.x, x, side='right')-1, len(self.x)-2)
        j = np.minimum(np.searchsorted(self.y, y, side='right')-1, len(self.y)-2)
        local = np.array([self.layout['grid'][(int(a), int(b))] for a, b in zip(i.ravel(), j.ravel())]).reshape(x.shape)
        elements = self.elements[local]
        xi = 2*(x-self.x[i])/(self.x[i+1]-self.x[i])-1
        eta = 2*(y-self.y[j])/(self.y[j+1]-self.y[j])-1
        return elements, xi, eta
