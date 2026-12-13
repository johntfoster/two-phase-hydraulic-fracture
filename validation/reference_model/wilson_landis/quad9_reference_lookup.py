"""Reference-point lookup through a Cartesian core and curved QUAD9 cells.

Outside the fast Cartesian core, Bernstein control bounds retain curved-map
extrema between nodes. Inverses use the existing conditioned geometry reader.
Facet ties choose the cell with the highest center y, then x; values are
never averaged. The Cartesian core retains its existing trace convention.
"""
from pathlib import Path
import sys
import numpy as np
from rectangular_core_lookup import RectangularCore
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from conditioned_opening_geometry import inverse_map
from circular_mesh import shape
from opening_geometry import MeasurementError


def read_quad9_mesh(path):
    lines = Path(path).read_text().splitlines()
    k = lines.index('$Nodes')
    nodes = [line.split() for line in lines[k+2:k+2+int(lines[k+1])]]
    assert [int(row[0]) for row in nodes] == list(range(1, len(nodes)+1))
    points = np.array([[float(v) for v in row[1:3]] for row in nodes])
    assert all(float(row[3]) == 0 for row in nodes)
    k = lines.index('$Elements')
    rows = [line.split() for line in lines[k+2:k+2+int(lines[k+1])]]
    cells = np.array([[int(v)-1 for v in row[3+int(row[2]):]]
        for row in rows if int(row[1]) == 10], int)
    assert cells.ndim == 2 and cells.shape[1] == 9
    return points, cells


class Quad9ReferenceLookup:
    def __init__(self, cells, width, height):
        self.cells = np.asarray(cells, float).copy()
        if not np.isfinite(self.cells).all():
            raise ValueError('Require finite reference coordinates.')
        self.core = RectangularCore(self.cells, width, height)
        self.x, self.y = self.core.x, self.core.y
        grid = self.cells[:, np.array([[0, 7, 3], [4, 8, 6], [1, 5, 2]])]
        transform = np.array([[1., 0., 0.], [-.5, 2., -.5], [0., 0., 1.]])
        controls = np.einsum('ai,eijd,bj->eabd', transform, grid, transform)
        margin = 64*np.finfo(float).eps*np.maximum(1., abs(controls).max(axis=(1, 2)))
        self.lower = controls.min(axis=(1, 2))-margin
        self.upper = controls.max(axis=(1, 2))+margin

    def locate(self, x, y):
        x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float))
        if not np.isfinite(x).all() or not np.isfinite(y).all():
            raise ValueError('Nonfinite reference query.')
        if np.any(x < 0) or np.any(y < 0):
            raise ValueError('Reference query leaves the first quadrant.')
        query = np.column_stack([x.ravel(), y.ravel()])
        ids = np.empty(len(query), int)
        coordinates = np.empty((len(query), 2))
        inside = (query[:, 0] <= self.x[-1]) & (query[:, 1] <= self.y[-1])
        if inside.any():
            eid, xi, eta = self.core.locate(query[inside, 0], query[inside, 1])
            ids[inside] = eid
            coordinates[inside] = np.column_stack([xi, eta])
        for i in np.flatnonzero(~inside):
            point = query[i]
            candidates = np.flatnonzero(np.all((point >= self.lower) & (point <= self.upper), axis=1))
            matches = []
            for eid in candidates:
                nodes = self.cells[eid]
                try:
                    z = inverse_map(nodes, point)
                except MeasurementError:
                    continue
                if z is None or np.max(abs(z)) > 1+1e-10:
                    continue
                N, gradient = shape(*z)
                if np.linalg.det(nodes.T@gradient) <= 0:
                    continue
                center_jacobian = (nodes-nodes[8]).T@shape(0., 0.)[1]
                error = np.linalg.solve(center_jacobian, N@nodes-point)
                if np.linalg.norm(error, ord=np.inf) <= 8e-11:
                    matches.append((eid, z))
            if not matches:
                raise ValueError(f'No regular containing QUAD9 cell at {point.tolist()}.')
            eid, z = max(matches, key=lambda row: (
                self.cells[row[0], 8, 1], self.cells[row[0], 8, 0], -row[0]))
            ids[i], coordinates[i] = eid, z
        return (ids.reshape(x.shape), coordinates[:, 0].reshape(x.shape), coordinates[:, 1].reshape(x.shape))
