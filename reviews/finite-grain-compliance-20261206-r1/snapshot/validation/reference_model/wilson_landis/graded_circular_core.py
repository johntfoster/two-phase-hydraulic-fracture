"""QUAD9 quarter disk with independently prescribed Cartesian core axes.

Numerical reference geometry only; no constitutive or flow closure changes.
The graded outer ring uses the same polar construction and physical tags as
rectangular_circular_mesh. Source and live-run generators remain unchanged.
"""
from pathlib import Path
import numpy as np


def quarter_disk_axes(path, x_edges, y_edges, radius, radial_cells=24):
    x = np.asarray(x_edges,float); y = np.asarray(y_edges,float)
    assert x.ndim == y.ndim == 1 and len(x) >= 3 and len(y) >= 3
    assert np.all(np.isfinite(x)) and np.all(np.isfinite(y))
    assert x[0] == y[0] == 0 and min(np.diff(x).min(),np.diff(y).min()) > 0
    width,height = x[-1],y[-1]
    assert np.isfinite(radius) and radius > np.hypot(width,height) and radial_cells >= 1
    points,lookup,quads,boundary = [],{},[],[]
    def node(point):
        key = tuple(np.round(point,12))
        if key not in lookup:
            lookup[key] = len(points)+1; points.append(np.array(key))
        return lookup[key]
    def quad(corners,mids,center):
        quads.append([node(p) for p in [*corners,*mids,center]])
    for j in range(len(y)-1):
        for i in range(len(x)-1):
            c = np.array([[x[i],y[j]],[x[i+1],y[j]],[x[i+1],y[j+1]],[x[i],y[j+1]]])
            mids = (c+np.roll(c,-1,axis=0))/2
            quad(c,mids,c.mean(axis=0))
            if j == 0: boundary.append((2,[node(c[0]),node(c[1]),node(mids[0])]))
            if i == 0: boundary.append((3,[node(c[3]),node(c[0]),node(mids[3])]))
    perimeter = [np.array([width,z]) for z in y]
    perimeter += [np.array([z,height]) for z in x[-2::-1]]
    def ring(point,t):
        # Keep the core/ring interface exactly on the shared coordinates.
        # Multiplication and division by the same norm can perturb a rounded
        # half-way midpoint and create two node keys on a graded axis.
        if t == 0:
            return np.asarray(point).copy()
        length = np.linalg.norm(point)
        return point*(length+t*(radius-length))/length
    fractions = np.expm1(np.linspace(0,np.log(4.),radial_cells+1))/3
    for k,(lo,hi) in enumerate(zip(fractions[:-1],fractions[1:])):
        for j,(a,b) in enumerate(zip(perimeter[:-1],perimeter[1:])):
            c = [ring(a,lo),ring(a,hi),ring(b,hi),ring(b,lo)];mid = (a+b)/2
            m = [ring(a,(lo+hi)/2),ring(mid,hi),ring(b,(lo+hi)/2),ring(mid,lo)]
            quad(c,m,ring(mid,(lo+hi)/2))
            if j == 0: boundary.append((2,[node(c[0]),node(c[1]),node(m[0])]))
            if j == len(perimeter)-2: boundary.append((3,[node(c[2]),node(c[3]),node(m[2])]))
            if k == radial_cells-1: boundary.append((4,[node(c[1]),node(c[2]),node(m[1])]))
    path = Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('x') as f:
        f.write('$MeshFormat\n2.2 0 8\n$EndMeshFormat\n$PhysicalNames\n4\n')
        f.write('2 1 "domain"\n1 2 "symmetry_y"\n1 3 "symmetry_x"\n1 4 "outer"\n$EndPhysicalNames\n')
        f.write(f'$Nodes\n{len(points)}\n')
        for i,(a,b) in enumerate(points,1): f.write(f'{i} {a:.17g} {b:.17g} 0\n')
        f.write(f'$EndNodes\n$Elements\n{len(quads)+len(boundary)}\n')
        index = 1
        for tag,ids in boundary:
            f.write(f'{index} 8 2 {tag} {tag} '+' '.join(map(str,ids))+'\n');index += 1
        for ids in quads:
            f.write(f'{index} 10 2 1 1 '+' '.join(map(str,ids))+'\n');index += 1
        f.write('$EndElements\n')
    return np.array(points),np.array(quads)-1,boundary
