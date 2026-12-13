"""Conforming QUAD9 quarter circle with a rectangular Cartesian inner patch.

The longer fine patch resolves a horizontal crack without filling an equally
wide square. The circular boundary uses the reference geometry of
eq:active-exterior-circle-measure. Its Q2 arcs approximate the exact circle.
"""
from pathlib import Path
import numpy as np


def quarter_disk(path, width=14., height=4., radius=30., nx=70, ny=20, radial_cells=24):
    if not (width > 0 and height > 0 and radius > np.hypot(width, height)):
        raise ValueError('The reference circle must enclose the positive rectangle.')
    if nx < 2 or ny < 2 or radial_cells < 1:
        raise ValueError('Require at least two core subdivisions and one radial layer.')
    points, lookup, quads, boundary = [], {}, [], []

    def node(point):
        key = tuple(np.round(point, 12))
        if key not in lookup:
            lookup[key] = len(points)+1
            points.append(np.array(key))
        return lookup[key]

    def quad(corners, midsides, center):
        quads.append([node(p) for p in [*corners, *midsides, center]])

    hx, hy = width/nx, height/ny
    for j in range(ny):
        for i in range(nx):
            corners = np.array([[i,j],[i+1,j],[i+1,j+1],[i,j+1]], float)*[hx,hy]
            mids = (corners+np.roll(corners, -1, axis=0))/2
            quad(corners, mids, corners.mean(axis=0))
            if j == 0:
                boundary.append((2, [node(corners[0]), node(corners[1]), node(mids[0])]))
            if i == 0:
                boundary.append((3, [node(corners[3]), node(corners[0]), node(mids[3])]))
    perimeter = [np.array([width,j*hy]) for j in range(ny+1)]
    perimeter += [np.array([width-i*hx,height]) for i in range(1,nx+1)]

    def ring(point, t):
        length = np.linalg.norm(point)
        return point*(length+t*(radius-length))/length

    fractions = np.expm1(np.linspace(0, np.log(4.), radial_cells+1))/3
    for k, (lo,hi) in enumerate(zip(fractions[:-1],fractions[1:])):
        for j, (a,b) in enumerate(zip(perimeter[:-1],perimeter[1:])):
            corners = [ring(a,lo),ring(a,hi),ring(b,hi),ring(b,lo)]
            mid = (a+b)/2
            mids = [ring(a,(lo+hi)/2),ring(mid,hi),ring(b,(lo+hi)/2),ring(mid,lo)]
            quad(corners, mids, ring(mid,(lo+hi)/2))
            if j == 0:
                boundary.append((2,[node(corners[0]),node(corners[1]),node(mids[0])]))
            if j == len(perimeter)-2:
                boundary.append((3,[node(corners[2]),node(corners[3]),node(mids[2])]))
            if k == radial_cells-1:
                boundary.append((4,[node(corners[1]),node(corners[2]),node(mids[1])]))
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w') as f:
        f.write('$MeshFormat\n2.2 0 8\n$EndMeshFormat\n$PhysicalNames\n4\n')
        f.write('2 1 "domain"\n1 2 "symmetry_y"\n1 3 "symmetry_x"\n1 4 "outer"\n$EndPhysicalNames\n')
        f.write(f'$Nodes\n{len(points)}\n')
        for i,(x,y) in enumerate(points,1):
            f.write(f'{i} {x:.17g} {y:.17g} 0\n')
        f.write(f'$EndNodes\n$Elements\n{len(quads)+len(boundary)}\n')
        index = 1
        for tag,ids in boundary:
            f.write(f'{index} 8 2 {tag} {tag} '+' '.join(map(str,ids))+'\n')
            index += 1
        for ids in quads:
            f.write(f'{index} 10 2 1 1 '+' '.join(map(str,ids))+'\n')
            index += 1
        f.write('$EndElements\n')
    return np.array(points), np.array(quads)-1, boundary
