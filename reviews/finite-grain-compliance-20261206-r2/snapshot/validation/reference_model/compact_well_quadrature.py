"""Independent compact-source quadrature and support-face checks on QUAD9 grids."""
from pathlib import Path
import numpy as np
from transverse_mesh import rectangular_layout


def read_quads(path):
    text=Path(path).read_text();nodes={}
    for line in text.split('$Nodes\n',1)[1].split('$EndNodes',1)[0].splitlines()[1:]:
        data=line.split();assert float(data[3])==0.;nodes[int(data[0])]=[float(data[1]),float(data[2])]
    cells=[]
    for line in text.split('$Elements\n',1)[1].split('$EndElements',1)[0].splitlines()[1:]:
        data=line.split()
        if int(data[1])==10:cells.append([nodes[int(i)] for i in data[3+int(data[2]):]])
    X=np.asarray(cells);rectangular_layout(X);return X


def source_check(path,radius,order=3,center=(3.,3.)):
    if not 0<radius<3:raise ValueError('Require source support inside the six-unit square.')
    X=read_quads(path);layout=rectangular_layout(X);lo=X[:,0];hi=X[:,2];center=np.asarray(center,float)
    z,w=np.polynomial.legendre.leggauss(order);actual=np.zeros(len(X))
    for a,wa in zip(z,w):
        for b,wb in zip(z,w):
            point=(lo+hi)/2+(hi-lo)*np.array([a,b])/2;t=(point-center)/radius
            value=225/(256*radius**2)*np.prod((1-t*t)**2,axis=1)*np.all(abs(t)<1,axis=1)
            actual+=wa*wb*np.prod(hi-lo,axis=1)/4*value
    primitive=lambda x:15/16*(x-2*x**3/3+x**5/5)
    a=np.clip((lo-center)/radius,-1,1);b=np.clip((hi-center)/radius,-1,1)
    exact=np.prod(primitive(b)-primitive(a),axis=1)
    aligned=all(np.min(abs(edges-edge))<2e-13 for edges,c in zip([layout['x_edges'],layout['y_edges']],center) for edge in [c-radius,c+radius])
    error=float(np.max(abs(actual-exact)))
    return dict(cells=len(X),quadrature_points_per_axis=order,support_faces_aligned=aligned,
        exact_integral=float(exact.sum()),quadrature_integral=float(actual.sum()),
        maximum_cell_weight_error=error,passed=bool(aligned and error<2e-14 and abs(actual.sum()-1)<2e-14))
