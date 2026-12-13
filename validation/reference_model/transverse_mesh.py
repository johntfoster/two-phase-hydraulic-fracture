"""Conforming Cartesian QUAD9 mesh graded normal to a straight crack.

The reference domain and source support remain fixed. This is numerical
geometry for GOAL item 9, not an opening measurement or a physical closure.
"""
from pathlib import Path
import numpy as np

from wilson_landis.circular_mesh import shape


def reference_shapes(points, xi, eta):
    """Q2/Q1 values and gradients on the actual reference element map."""
    N,G = shape(xi,eta)
    mapping = np.asarray(points).T@G
    determinant = float(np.linalg.det(mapping))
    if determinant <= 0:
        raise ValueError('Reference element has nonpositive mapping determinant.')
    inverse = np.linalg.inv(mapping)
    P = np.array([(1-xi)*(1-eta),(1+xi)*(1-eta),(1+xi)*(1+eta),(1-xi)*(1+eta)])/4
    B = np.array([[-(1-eta),-(1-xi)],[1-eta,-(1+xi)],
                  [1+eta,1+xi],[-(1+eta),1-xi]])/4
    return N,G@inverse,P,B@inverse,determinant


def rectangular_layout(cells):
    """Reference measures and neighbors for a complete axis-aligned rectangle grid."""
    cells = np.asarray(cells,float)
    if cells.ndim != 3 or cells.shape[1:] != (9,2):
        raise ValueError('Require complete reference QUAD9 cells.')
    lower = cells[:,0]; upper = cells[:,2]
    widths = upper[:,0]-lower[:,0]; heights = upper[:,1]-lower[:,1]
    if min(widths.min(),heights.min()) <= 0:
        raise ValueError('Require positively oriented rectangles.')
    corners = np.stack([lower,np.column_stack([upper[:,0],lower[:,1]]),upper,
                        np.column_stack([lower[:,0],upper[:,1]])],axis=1)
    expected = np.concatenate([corners,(corners+np.roll(corners,-1,axis=1))/2,
                               ((lower+upper)/2)[:,None,:]],axis=1)
    if np.max(abs(cells-expected)) > 1e-11:
        raise ValueError('This layout requires affine axis-aligned tensor rectangles.')
    x = np.unique(corners[:,:,0]); y = np.unique(corners[:,:,1])
    grid = {(int(np.searchsorted(x,a)),int(np.searchsorted(y,b))):e
            for e,(a,b) in enumerate(lower)}
    if len(grid) != len(cells) or len(cells) != (len(x)-1)*(len(y)-1):
        raise ValueError('Incomplete or overlapping reference tensor grid.')
    for (i,j),e in grid.items():
        if np.max(abs(upper[e]-[x[i+1],y[j+1]])) > 1e-11:
            raise ValueError('A reference rectangle skips a grid edge.')
    return dict(grid=grid,widths=widths,heights=heights,areas=widths*heights,
                hmin=np.minimum(widths,heights),x_edges=x,y_edges=y)


def write_mesh(path, nx=8, inner_cells=84, core_half_width=.75,
               growth=1.25, outer_maximum=.75):
    if nx < 2 or inner_cells < 1 or not 0 < core_half_width < 3:
        raise ValueError('Require positive core dimensions inside the six-unit square.')
    if growth <= 1 or outer_maximum <= 0:
        raise ValueError('Require growth above one and positive outer spacing.')
    spacing = core_half_width/inner_cells
    widths = []; covered = 0.; width = spacing
    while covered < 3-core_half_width:
        width = min(width*growth,outer_maximum)
        widths.append(width); covered += width
    widths = np.asarray(widths)*(3-core_half_width)/covered
    positive = np.r_[np.linspace(0,core_half_width,inner_cells+1),
                     core_half_width+np.cumsum(widths)]
    positive[-1] = 3.
    y = 3+np.r_[-positive[:0:-1],positive]
    x = np.linspace(0,6,nx+1)

    def quadratic_axis(edges):
        result = np.empty(2*len(edges)-1)
        result[::2] = edges; result[1::2] = (edges[:-1]+edges[1:])/2
        return result

    xx,yy = np.meshgrid(quadratic_axis(x),quadratic_axis(y))
    points = np.column_stack([xx.ravel(),yy.ravel()])
    ny = len(y)-1; stride = 2*nx+1
    def node(i,j):
        return j*stride+i
    cells = []; boundary = []
    for j in range(ny):
        for i in range(nx):
            ids = [node(2*i,2*j),node(2*i+2,2*j),node(2*i+2,2*j+2),node(2*i,2*j+2),
                   node(2*i+1,2*j),node(2*i+2,2*j+1),node(2*i+1,2*j+2),node(2*i,2*j+1),node(2*i+1,2*j+1)]
            cells.append(ids)
            if i == 0: boundary.append((2,[ids[k] for k in [0,3,7]]))
            if i == nx-1: boundary.append((3,[ids[k] for k in [1,2,5]]))
            if j == 0: boundary.append((4,[ids[k] for k in [0,1,4]]))
            if j == ny-1: boundary.append((5,[ids[k] for k in [3,2,6]]))
    path = Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('w') as f:
        f.write('$MeshFormat\n2.2 0 8\n$EndMeshFormat\n$PhysicalNames\n5\n')
        f.write('2 1 "domain"\n1 2 "left"\n1 3 "right"\n1 4 "bottom"\n1 5 "top"\n$EndPhysicalNames\n')
        f.write(f'$Nodes\n{len(points)}\n')
        for index,(a,b) in enumerate(points,1):
            f.write(f'{index} {a:.17g} {b:.17g} 0\n')
        f.write(f'$EndNodes\n$Elements\n{len(cells)+len(boundary)}\n')
        index = 1
        for tag,ids in boundary:
            f.write(f'{index} 8 2 {tag} {tag} '+' '.join(str(k+1) for k in ids)+'\n'); index += 1
        for ids in cells:
            f.write(f'{index} 10 2 1 1 '+' '.join(str(k+1) for k in ids)+'\n'); index += 1
        f.write('$EndElements\n')
    return dict(points=points,cells=np.asarray(cells),boundary=boundary,
                x_edges=x,y_edges=y,core_reference_spacing=spacing,
                nx=nx,ny=ny,inner_cells_per_half=inner_cells)
