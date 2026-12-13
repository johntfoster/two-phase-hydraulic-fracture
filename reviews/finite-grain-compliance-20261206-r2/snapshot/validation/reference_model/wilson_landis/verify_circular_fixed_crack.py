"""Independent scalar-potential work and modal checks for a fixed diffuse crack."""
from pathlib import Path
import argparse
import csv
import json
import numpy as np
from netCDF4 import Dataset, chartostring
from circular_fixed_crack import sha
from rectangular_circular_mesh import quarter_disk
from circular_mesh import shape
from verify_exterior_loaded_reference import stiffness, remote
from model import evaluate
from pressure_case_data import constitutive_data
from pressure_run_record import read_run


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case')
    parser.add_argument('--name',required=True)
    parser.add_argument('--allow-failed-prefix', action='store_true')
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    run_path, out = E/(args.case+'.json'), E/(args.name+'.json')
    run, context = read_run(run_path, args.case, args.allow_failed_prefix)
    runtime = Path('.agent-runtime/reference-model/wilson-landis')/args.name
    assert not runtime.exists() and not out.exists()
    runtime.mkdir(parents=True)
    p = run['parameters']; a,h,R,m = p['half_length'],p['spacing'],p['radius'],p['modes']
    mesh = runtime/'disk.msh'
    points,cells,boundary = quarter_disk(mesh,a+4.,4.,R,round((a+4.)/h),round(4./h),24)
    original = next(Path(path) for path in run['bindings'] if path.endswith('/disk.msh'))
    assert sha(mesh) == sha(original)
    base = Path('build/reference-model/wilson-landis')/args.case
    with Dataset(base.with_suffix('.e')) as e:
        xy = np.stack([e['coordx'][:],e['coordy'][:]],axis=-1)
        lookup = {tuple(np.round(v,10)):i for i,v in enumerate(xy)}
        order = [lookup[tuple(np.round(v,10))] for v in points]
        names = list(chartostring(e['name_nod_var'][:]))
        nod = {name:np.asarray(e[f'vals_nod_var{names.index(name)+1}'][-1])[order] for name in ['ux','uy','d']}
    with base.with_suffix('.csv').open() as f:
        row = list(csv.DictReader(f))[-1]
    u = np.stack([nod['ux'],nod['uy']],axis=-1)
    c = np.array([float(row['modal_'+str(i)]) for i in range(1+2*m)])
    q,w = np.polynomial.legendre.leggauss(5)
    constitutive = constitutive_data(run); energy = volume = bulk_work = 0.; min_pore = min_J = float('inf')
    for ids in cells:
        xy = points[ids]
        for i,xi in enumerate(q):
            for j,eta in enumerate(q):
                N,dN = shape(xi,eta); jac = xy.T@dN; inverse = np.linalg.inv(jac)
                H = u[ids].T@dN@inverse
                F = np.eye(3); F[:2,:2] += H
                direction = np.zeros((3,3));direction[:2,:2] = H
                P = np.array([(1-xi)*(1-eta),(1+xi)*(1-eta),(1+xi)*(1+eta),(1-xi)*(1+eta)])/4
                dP = np.array([[-(1-eta),-(1-xi)],[1-eta,-(1+xi)],[1+eta,1+xi],[-(1+eta),1-xi]])/4
                damage = float(P@nod['d'][ids[:4]])
                grad = np.zeros(3);grad[:2] = nod['d'][ids[:4]]@dP@inverse
                state = evaluate(F,damage,grad,p['pressure'],0.,constitutive)
                weight = w[i]*w[j]*np.linalg.det(jac)
                energy += weight*state['energy'];volume += weight*np.linalg.det(F)
                min_pore = min(min_pore,float(sum(state['fractions'])))
                min_J = min(min_J,float(np.linalg.det(F)))
                step = .05
                def potential(t):
                    return evaluate(F+t*direction,damage,grad,p['pressure'],0.,constitutive)['potential']
                derivative = (-potential(2*step)+8*potential(step)-8*potential(-step)+potential(-2*step))/(12*step)
                bulk_work += weight*derivative
    coeff = run['reference_coefficients']
    D,L = stiffness(coeff['G'],coeff['K'],R,m)
    stress = run['remote_total_stress']
    affine,_ = remote(coeff['G'],coeff['K'],coeff['B'],p['pressure'],stress,stress)
    b = np.zeros(len(c));far = np.zeros(len(c));stress_work = 0.
    for tag,ids in boundary:
        if tag != 4:
            continue
        ids = np.array(ids)-1;xy = points[ids]
        for z,weight in zip(q,w):
            N = np.array([z*(z-1)/2,z*(z+1)/2,1-z*z])
            tangent = np.array([z-.5,z+.5,-2*z])@xy
            position = N@xy; r = np.linalg.norm(position)
            er = position/r;et = np.array([-er[1],er[0]]);theta = np.arctan2(position[1],position[0])
            basis = np.zeros((2,len(c)));basis[:,0] = er
            for k in range(m):
                n = 2*(k+1);basis[:,1+2*k] = er*np.cos(n*theta);basis[:,2+2*k] = et*np.sin(n*theta)
            measure = weight*R*np.linalg.det(np.array([position,tangent]))/(r*r)
            b += measure*basis.T@(N@u[ids]);far += measure*basis.T@(affine@position)
            stress_work += weight*stress*np.dot(N@u[ids],[tangent[1],-tangent[0]])
    exterior_work = float(b@D@c-stress_work)
    modal_defect = float(np.max(abs(b-far-L*c)))
    relative_work = abs(bulk_work+exterior_work)/max(abs(bulk_work),abs(exterior_work),1e-20)
    energy_error = abs(energy-float(row['stored_energy']))/max(abs(energy),1e-20)
    volume_error = abs(volume-float(row['current_volume']))/volume
    assert modal_defect < 2e-10 and relative_work < 2e-6,(modal_defect,relative_work)
    assert energy_error < 2e-9 and volume_error < 2e-12,(energy_error,volume_error)
    assert min_pore > 0 and min_J > 0
    paths = [Path(__file__),run_path,mesh,base.with_suffix('.e'),base.with_suffix('.csv')]
    paths += [Path(__file__).with_name(name) for name in ['circular_fixed_crack.py','rectangular_circular_mesh.py','circular_mesh.py','verify_exterior_loaded_reference.py']]
    paths += [Path(__file__).parents[1]/'model.py']
    paths += [Path(__file__).with_name('pressure_run_record.py')]
    paths += [Path(__file__).with_name('pressure_case_data.py')]
    out.write_text(json.dumps(dict(scope=__doc__,case=args.case,passed=True,execution=context,
        modal_defect=modal_defect,relative_virtual_work_defect=relative_work,
        pressure_transform_bulk_work=bulk_work,loaded_exterior_work=exterior_work,
        independent_energy=energy,relative_energy_error=energy_error,relative_volume_error=volume_error,
        minimum_sampled_J=min_J,minimum_sampled_pore_fraction=min_pore,
        opening_probe=float(row['opening_probe']),perturbation_exterior_energy=float(.5*c@(L*(D@c))),
        tolerances=dict(modal_absolute=2e-10,work_relative=2e-6,energy_relative=2e-9,volume_relative=2e-12),
        limitations=['Fixed diffuse damage and prescribed pressure; no mass solve, growth or figure agreement.',
                     'Positive J and phase volumes checked at material quadrature points only.'],
        bindings={str(path):sha(path) for path in paths}),indent=2)+'\n')
    print(out,relative_work,energy_error,min_pore,flush=True)


if __name__ == '__main__':
    main()
