"""Check actual imported rectangle measures and reject a wrong facet length.

Manufactured reference-flux conservation, not coupled flow verification.
"""
from pathlib import Path
import argparse
import hashlib
import json

import numpy as np
from netCDF4 import Dataset

from transverse_mesh import reference_shapes, rectangular_layout
from verify_fracture_transport import shapes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mesh-case',required=True); parser.add_argument('--name',required=True)
    args = parser.parse_args(); E = Path('validation/evidence/reference-model')
    receipt = E/(args.mesh_case+'.json'); meta = json.loads(receipt.read_text()); assert meta['passed']
    output = E/(args.name+'.json'); assert not output.exists()
    exodus = next(Path(p) for p in meta['bindings'] if p.endswith('.e'))
    assert hashlib.sha256(exodus.read_bytes()).hexdigest() == meta['bindings'][str(exodus)]
    with Dataset(exodus) as f:
        conn = np.asarray(f['connect1'][:])-1
        X = np.asarray(np.column_stack([f['coordx'][:],f['coordy'][:]]))[conn]
    layout = rectangular_layout(X); nodes,weights = np.polynomial.legendre.leggauss(3)
    maximum = wrong = 0.
    for e,cell in enumerate(X):
        flux = wrong_flux = 0.
        for axis in [0,1]:
            length = layout['heights'][e] if axis == 0 else layout['widths'][e]
            for side in [-1.,1.]:
                for z,w in zip(nodes,weights):
                    xi,eta = (side,z) if axis == 0 else (z,side)
                    N = reference_shapes(cell,xi,eta)[0]; x,y = N@cell
                    W = np.array([1+.2*x,.1*y])
                    flux += w*length/2*side*W[axis]
                    wrong_flux += w*layout['hmin'][e]/2*side*W[axis]
        exact = .3*layout['areas'][e]
        maximum = max(maximum,abs(flux-exact)/layout['areas'][e])
        wrong = max(wrong,abs(wrong_flux-exact)/layout['areas'][e])
    assert maximum < 1e-10 and wrong > 1e-3
    square = np.array([[-1,-1],[1,-1],[1,1],[-1,1],[0,-1],[1,0],[0,1],[-1,0],[0,0]],float)
    square = 2+(square+1)*.75/2
    maximum_shape_error = 0.
    for xi in nodes:
        for eta in nodes:
            old = shapes(xi,eta,.75); new = reference_shapes(square,xi,eta)[:4]
            maximum_shape_error = max(maximum_shape_error,max(float(np.max(abs(a-b))) for a,b in zip(old,new)))
    assert maximum_shape_error < 5e-14
    rejected = []
    curved = X.copy(); curved[0,8,0] += .01
    for name,bad in [('missing_cell',X[:-1]),('duplicate_cell',np.concatenate([X,X[:1]])),('nonaffine_cell',curved)]:
        try:
            rectangular_layout(bad)
        except ValueError:
            rejected.append(name)
        else:
            raise AssertionError('Invalid rectangle layout was accepted: '+name)
    paths = [Path(__file__),receipt,exodus,Path(__file__).with_name('transverse_mesh.py'),
             Path(__file__).with_name('verify_fracture_transport.py')]
    output.write_text(json.dumps(dict(scope=__doc__,passed=True,elements=len(X),
        maximum_affine_flux_divergence_defect=maximum,
        wrong_hmin_facet_length_divergence_defect=wrong,
        uniform_reference_shape_maximum_defect=maximum_shape_error,rejected_layouts=rejected,
        coupled_propagation_or_aperture_resolution_established=False,
        opening_resolution_item9='outstanding',
        bindings={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),indent=2)+'\n')
    print(output,maximum,wrong,maximum_shape_error)


if __name__ == '__main__':
    main()
