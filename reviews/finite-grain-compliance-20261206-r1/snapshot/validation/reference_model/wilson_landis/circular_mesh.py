"""Single conforming QUAD9 quarter disk with a Cartesian inner patch.

The outer edge passes through circular vertices and midside nodes. Its Q2
polynomial geometry approximates the circle between those nodes.
"""
from pathlib import Path
import numpy as np


def quarter_disk(path, half_width=4., radius=16., cells=4, radial_cells=8):
    if not 0 < np.sqrt(2)*half_width < radius or cells < 2 or radial_cells < 1:
        raise ValueError('Require a positive inner square, enclosing circle and positive cell counts.')
    points, lookup, quads, boundary = [], {}, [], []

    def node(xy):
        key = tuple(np.round(xy, 12))
        if key not in lookup:
            lookup[key] = len(points)+1
            points.append(np.array(key))
        return lookup[key]

    def quad(corners, mids, center):
        quads.append([node(p) for p in [*corners, *mids, center]])

    h = half_width/cells
    for j in range(cells):
        for i in range(cells):
            c = np.array([[i,j],[i+1,j],[i+1,j+1],[i,j+1]], float)*h
            mids = (c+np.roll(c, -1, axis=0))/2
            quad(c, mids, c.mean(axis=0))
            if j == 0: boundary.append((2, [node(c[0]), node(c[1]), node(mids[0])]))
            if i == 0: boundary.append((3, [node(c[3]), node(c[0]), node(mids[3])]))

    perimeter = [np.array([half_width, j*h]) for j in range(cells+1)]
    perimeter += [np.array([half_width-i*h, half_width]) for i in range(1, cells+1)]

    def ring(point, t):
        length = np.linalg.norm(point)
        return point*(length+t*(radius-length))/length

    # Mild radial grading keeps the first outer ring near the core mesh size.
    fractions = np.expm1(np.linspace(0, np.log(4.), radial_cells+1))/3
    for k, (lo, hi) in enumerate(zip(fractions[:-1], fractions[1:])):
        for j, (a, b) in enumerate(zip(perimeter[:-1], perimeter[1:])):
            c = [ring(a,lo), ring(a,hi), ring(b,hi), ring(b,lo)]
            mid = (a+b)/2
            m = [ring(a,(lo+hi)/2), ring(mid,hi), ring(b,(lo+hi)/2), ring(mid,lo)]
            quad(c, m, ring(mid,(lo+hi)/2))
            if j == 0: boundary.append((2, [node(c[0]), node(c[1]), node(m[0])]))
            if j == len(perimeter)-2: boundary.append((3, [node(c[2]), node(c[3]), node(m[2])]))
            if k == radial_cells-1: boundary.append((4, [node(c[1]), node(c[2]), node(m[1])]))
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w') as f:
        f.write('$MeshFormat\n2.2 0 8\n$EndMeshFormat\n$PhysicalNames\n4\n')
        f.write('2 1 "domain"\n1 2 "symmetry_y"\n1 3 "symmetry_x"\n1 4 "outer"\n$EndPhysicalNames\n')
        f.write(f'$Nodes\n{len(points)}\n')
        for i, (x, y) in enumerate(points, 1): f.write(f'{i} {x:.17g} {y:.17g} 0\n')
        f.write(f'$EndNodes\n$Elements\n{len(quads)+len(boundary)}\n')
        index = 1
        for tag, ids in boundary:
            f.write(f'{index} 8 2 {tag} {tag} '+ ' '.join(map(str, ids))+'\n'); index += 1
        for ids in quads:
            f.write(f'{index} 10 2 1 1 '+ ' '.join(map(str, ids))+'\n'); index += 1
        f.write('$EndElements\n')
    return np.array(points), np.array(quads)-1, boundary


def shape(xi, eta):
    def basis(s):
        return np.array([s*(s-1)/2, s*(s+1)/2, 1-s*s]), np.array([s-.5, s+.5, -2*s])
    a, da = basis(xi); b, db = basis(eta)
    positions = [(0,0),(1,0),(1,1),(0,1),(2,0),(1,2),(2,1),(0,2),(2,2)]
    return (np.array([a[i]*b[j] for i,j in positions]),
            np.array([[da[i]*b[j], a[i]*db[j]] for i,j in positions]))


def metrics(points, quads, boundary, radius):
    nodes, weights = np.polynomial.legendre.leggauss(9)
    minimum, area, radial_error = float('inf'), 0., 0.
    for ids in quads:
        xy = points[ids]
        for i, xi in enumerate(nodes):
            for j, eta in enumerate(nodes):
                N, dN = shape(xi, eta)
                det = np.linalg.det(xy.T@dN)
                minimum = min(minimum, det)
                area += weights[i]*weights[j]*det
    for tag, ids in boundary:
        if tag != 4: continue
        xy = points[np.array(ids)-1]
        for xi in np.linspace(-1,1,101):
            N = np.array([xi*(xi-1)/2, xi*(xi+1)/2, 1-xi*xi])
            radial_error = max(radial_error, abs(np.linalg.norm(N@xy)-radius))
    # Every interior edge must have two owners with the same midside node.
    edges = {}
    for ids in quads:
        for a,b,m in [(0,1,4),(1,2,5),(2,3,6),(3,0,7)]:
            edges.setdefault(tuple(sorted((ids[a],ids[b]))), []).append(ids[m])
    assert all(len(v) in (1,2) and len(set(v)) == 1 for v in edges.values())
    external = {tuple(sorted((v[0]-1,v[1]-1))) for _,v in boundary}
    assert external == {k for k,v in edges.items() if len(v)==1}
    assert minimum > 0
    return dict(nodes=len(points), cells=len(quads), minimum_sampled_jacobian=minimum,
                quadrature_area=area, exact_quarter_circle_area=np.pi*radius**2/4,
                relative_area_error=abs(area/(np.pi*radius**2/4)-1),
                maximum_sampled_outer_radius_error=radial_error,
                conforming_shared_midsides=True, complete_boundary_coverage=True)
