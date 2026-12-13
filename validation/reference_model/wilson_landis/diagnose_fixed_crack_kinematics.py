"""Reconstruct finite strains in the prescribed-pressure fixed-crack checks."""
from pathlib import Path
import argparse
import json
import numpy as np
from netCDF4 import Dataset, chartostring
from circular_fixed_crack import sha
from rectangular_circular_mesh import quarter_disk
from circular_mesh import shape


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('case')
    p.add_argument('--name',required=True)
    args = p.parse_args()
    E = Path('validation/evidence/reference-model')
    source = E/(args.case+'.json');run = json.loads(source.read_text())
    assert run['exit_code'] == 0 and all(sha(p)==h for p,h in run['bindings'].items())
    out = E/(args.name+'.json');runtime = Path('.agent-runtime/reference-model/wilson-landis')/args.name
    assert not out.exists() and not runtime.exists();runtime.mkdir(parents=True)
    parameters = run['parameters'];a,h = parameters['half_length'],parameters['spacing']
    mesh = runtime/'disk.msh'
    points,cells,_ = quarter_disk(mesh,a+4.,4.,parameters['radius'],round((a+4.)/h),round(4/h),24)
    assert sha(mesh) == next(v for k,v in run['bindings'].items() if k.endswith('/disk.msh'))
    output = Path('build/reference-model/wilson-landis')/(args.case+'.e')
    with Dataset(output) as e:
        xy = np.stack([e['coordx'][:],e['coordy'][:]],axis=-1)
        lookup = {tuple(np.round(v,10)):i for i,v in enumerate(xy)}
        order = [lookup[tuple(np.round(v,10))] for v in points]
        names = list(chartostring(e['name_nod_var'][:]))
        nod = {name:np.asarray(e[f'vals_nod_var{names.index(name)+1}'][-1])[order] for name in ['ux','uy','d']}
    u = np.stack([nod['ux'],nod['uy']],axis=-1)
    q,_ = np.polynomial.legendre.leggauss(5)
    minimum_J = minimum_stretch = float('inf');maximum_J = maximum_stretch = maximum_gradient = 0.
    location = None
    for ids in cells:
        xy = points[ids]
        for xi in q:
            for eta in q:
                N,dN = shape(xi,eta)
                H = u[ids].T@dN@np.linalg.inv(xy.T@dN)
                F = np.eye(3);F[:2,:2] += H
                stretches = np.linalg.svd(F,compute_uv=False)
                J = float(np.linalg.det(F));norm = float(np.linalg.norm(H))
                minimum_J = min(minimum_J,J);maximum_J = max(maximum_J,J)
                minimum_stretch = min(minimum_stretch,float(stretches[-1]))
                maximum_stretch = max(maximum_stretch,float(stretches[0]))
                if norm > maximum_gradient:
                    maximum_gradient = norm
                    P = np.array([(1-xi)*(1-eta),(1+xi)*(1-eta),(1+xi)*(1+eta),(1-xi)*(1+eta)])/4
                    location = dict(reference_position=(N@xy).tolist(),damage=float(P@nod['d'][ids[:4]]),F=F.tolist())
    paths = [Path(__file__),source,mesh,output]
    paths += [Path(__file__).with_name(n) for n in ['rectangular_circular_mesh.py','circular_mesh.py']]
    out.write_text(json.dumps(dict(scope=__doc__,case=args.case,minimum_sampled_J=minimum_J,
        maximum_sampled_J=maximum_J,minimum_sampled_principal_stretch=minimum_stretch,
        maximum_sampled_principal_stretch=maximum_stretch,maximum_sampled_displacement_gradient_norm=maximum_gradient,
        maximum_gradient_location=location,interpretation='Kinematic diagnostic only. A small global pressure or displacement does not impose uniformly small local strain in a diffuse crack.',
        bindings={str(path):sha(path) for path in paths}),indent=2)+'\n')
    print(out,maximum_gradient,minimum_stretch,maximum_stretch,flush=True)


if __name__ == '__main__':
    main()
