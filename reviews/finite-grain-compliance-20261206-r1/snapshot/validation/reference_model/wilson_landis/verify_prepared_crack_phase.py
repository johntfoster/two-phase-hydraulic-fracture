"""Check initial crack bounds and KKT residuals from the scalar finite potential."""
from pathlib import Path
import argparse
import json
import numpy as np
from netCDF4 import Dataset, chartostring
from circular_fixed_crack import sha
from rectangular_circular_mesh import quarter_disk
from circular_mesh import shape
from model import evaluate
from pressure_case_data import constitutive_data


def derivative(fun,x,step,lower=None,upper=None):
    if lower is not None and x-2*step < lower:
        return (-25*fun(x)+48*fun(x+step)-36*fun(x+2*step)+16*fun(x+3*step)-3*fun(x+4*step))/(12*step)
    if upper is not None and x+2*step > upper:
        return (25*fun(x)-48*fun(x-step)+36*fun(x-2*step)-16*fun(x-3*step)+3*fun(x-4*step))/(12*step)
    return (-fun(x+2*step)+8*fun(x+step)-8*fun(x-step)+fun(x-2*step))/(12*step)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case');parser.add_argument('--name',required=True)
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    source = E/(args.case+'.json');run = json.loads(source.read_text())
    assert run['exit_code']==0 and all(sha(p)==h for p,h in run['bindings'].items())
    p = run['parameters'];assert p['pressure']==0.
    out = E/(args.name+'.json');runtime = Path('.agent-runtime/reference-model/wilson-landis')/args.name
    assert not out.exists() and not runtime.exists();runtime.mkdir(parents=True)
    a,h,R = p['half_length'],p['spacing'],p['radius']
    mesh = runtime/'disk.msh'
    points,cells,_ = quarter_disk(mesh,a+4.,4.,R,round((a+4.)/h),round(4/h),24)
    assert sha(mesh)==next(v for k,v in run['bindings'].items() if k.endswith('/disk.msh'))
    field = Path('build/reference-model/wilson-landis')/(args.case+'.e')
    with Dataset(field) as e:
        xy = np.stack([e['coordx'][:],e['coordy'][:]],axis=-1)
        lookup = {tuple(np.round(v,10)):i for i,v in enumerate(xy)}
        order = [lookup[tuple(np.round(v,10))] for v in points]
        names = list(chartostring(e['name_nod_var'][:]))
        nod = {name:np.asarray(e[f'vals_nod_var{names.index(name)+1}'][-1])[order] for name in ['ux','uy','d']}
        initial_damage = np.asarray(e[f'vals_nod_var{names.index("d")+1}'][0])[order]
    u = np.stack([nod['ux'],nod['uy']],axis=-1)
    constitutive = constitutive_data(run);step = 1e-4
    local,gradient = np.zeros(len(points)),np.zeros(len(points))
    q,w = np.polynomial.legendre.leggauss(5)
    for ids in cells:
        xy = points[ids]
        for i,xi in enumerate(q):
            for j,eta in enumerate(q):
                N,dN = shape(xi,eta);jac = xy.T@dN;inverse = np.linalg.inv(jac)
                F = np.eye(3);F[:2,:2] += u[ids].T@dN@inverse
                P = np.array([(1-xi)*(1-eta),(1+xi)*(1-eta),(1+xi)*(1+eta),(1-xi)*(1+eta)])/4
                dP = np.array([[-(1-eta),-(1-xi)],[1-eta,-(1+xi)],[1+eta,1+xi],[-(1+eta),1-xi]])/4
                G = dP@inverse;damage = float(P@nod['d'][ids[:4]])
                grad = np.zeros(3);grad[:2] = nod['d'][ids[:4]]@G
                dc = derivative(lambda d:evaluate(F,d,grad,0.,0.,constitutive)['potential'],damage,step,0.,1.)
                microstress = np.zeros(2)
                for k in range(2):
                    def potential(value):
                        modified = grad.copy();modified[k] = value
                        return evaluate(F,damage,modified,0.,0.,constitutive)['potential']
                    microstress[k] = derivative(potential,grad[k],step)
                weight = w[i]*w[j]*np.linalg.det(jac)
                local[ids[:4]] += weight*dc*P
                gradient[ids[:4]] += weight*(G@microstress)
    nodes = np.unique(cells[:,:4])
    values = nod['d'][nodes]
    assert np.min(values)>=-1e-12 and np.max(values)<=1+1e-12
    starter = (abs(points[nodes,1])<1e-10)&(points[nodes,0]<=a+1e-10)
    assert np.max(abs(values[starter]-1))<1e-12
    lower,upper = values<1e-8,values>1-1e-8
    def violation(residual):
        r = residual[nodes]
        v = abs(r)
        v[lower] = np.maximum(-r[lower],0.)
        v[upper] = np.maximum(r[upper],0.)
        v[starter] = 0.
        return float(np.max(v))
    scale = float(np.dot(constitutive.phi0,constitutive.Gc))
    error = violation(local+gradient)/scale
    omitted_gradient,omitted_local = violation(local)/scale,violation(gradient)/scale
    assert error<1e-4,(error,omitted_gradient,omitted_local)
    assert min(omitted_gradient,omitted_local)>1e-4
    table = runtime/'nodal-phase-residual.npz'
    np.savez(table,points=points[nodes],damage=values,local=local[nodes],gradient=gradient[nodes],starter=starter,lower=lower,upper=upper)
    paths = [Path(__file__),source,mesh,field,table,Path(__file__).parents[1]/'model.py']
    paths += [Path(__file__).with_name(n) for n in ['circular_fixed_crack.py','rectangular_circular_mesh.py','circular_mesh.py']]
    paths += [Path(__file__).with_name('pressure_case_data.py')]
    out.write_text(json.dumps(dict(scope=__doc__,case=args.case,passed=True,
        maximum_scaled_KKT_violation=error,reference_fracture_energy_scale=scale,
        omission_controls=dict(without_gradient=omitted_gradient,without_local=omitted_local),
        damage_bounds=[float(np.min(values)),float(np.max(values))],
        initial_guess_to_prepared_minimum_change=float(np.min(nod['d']-initial_damage)),
        interior_nodes=int(np.sum(~(starter|lower|upper))),lower_nodes=int(np.sum(lower)),upper_nodes=int(np.sum(upper&~starter)),starter_nodes=int(np.sum(starter)),
        derivative_step=step,scaled_KKT_gate=1e-4,
        interpretation='Zero-pressure initial-state minimization with0/1 bounds. The exponential solver guess may decrease during preparation. Irreversible loading history begins after this state.',
        limitations=['Sampled constitutive derivatives and discrete nodal KKT check, not a global-minimum proof.',
                     'This verifies initial data, not a propagation pressure or source-figure match.'],
        bindings={str(path):sha(path) for path in paths}),indent=2)+'\n')
    print(out,error,omitted_gradient,omitted_local,flush=True)


if __name__=='__main__':
    main()
