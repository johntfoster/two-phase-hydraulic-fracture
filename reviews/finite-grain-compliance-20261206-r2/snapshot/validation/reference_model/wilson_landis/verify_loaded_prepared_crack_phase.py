"""Independent loaded phase KKT check against the previous accepted damage."""
from pathlib import Path
import argparse
import json
import numpy as np
from circular_fixed_crack import sha
from rectangular_circular_mesh import quarter_disk
from circular_mesh import shape
from model import evaluate
from pressure_case_data import constitutive_data
from pressure_run_record import read_run
from verify_prepared_pressure_history import fields
from verify_prepared_crack_phase import derivative


def nodal_kkt_violation(residual,values,old,prescribed):
    lower,upper = values-old<1e-8,values>1-1e-8
    violation = abs(residual)
    violation[lower] = np.maximum(-residual[lower],0.)
    violation[upper] = np.maximum(residual[upper],0.)
    # History already at one leaves a singleton admissible interval.
    # Both bound reactions may act; the raw energy derivative is unrestricted.
    violation[prescribed | (old>=1-1e-12)] = 0.
    return float(np.max(violation))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case');parser.add_argument('--name',required=True)
    parser.add_argument('--allow-failed-prefix', action='store_true')
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model');source = E/(args.case+'.json')
    run, context = read_run(source, args.case, args.allow_failed_prefix)
    p = run['parameters'];a,h,R = p['half_length'],p['spacing'],p['radius']
    runtime = Path('.agent-runtime/reference-model/wilson-landis')/args.name;out = E/(args.name+'.json')
    assert not runtime.exists() and not out.exists();runtime.mkdir(parents=True)
    mesh = runtime/'disk.msh'
    points,cells,_ = quarter_disk(mesh,a+4.,4.,R,round((a+4.)/h),round(4/h),24)
    assert sha(mesh)==next(v for k,v in run['bindings'].items() if k.endswith('/disk.msh'))
    field = Path('build/reference-model/wilson-landis')/(args.case+'.e')
    times,nod = fields(field,points);assert len(times)>1 and abs(times[-1]-p['end'])<1e-12
    pressure = p['pressure_rate']*(times[-1]-1)
    u = np.stack([nod['ux'][-1],nod['uy'][-1]],axis=-1)
    constitutive = constitutive_data(run);step = 1e-4;q,w = np.polynomial.legendre.leggauss(5)
    local,gradient,zero_pressure = [np.zeros(len(points)) for _ in range(3)]
    for ids in cells:
        xy = points[ids]
        for i,xi in enumerate(q):
            for j,eta in enumerate(q):
                N,dN = shape(xi,eta);jac = xy.T@dN;inverse = np.linalg.inv(jac)
                F = np.eye(3);F[:2,:2] += u[ids].T@dN@inverse
                P = np.array([(1-xi)*(1-eta),(1+xi)*(1-eta),(1+xi)*(1+eta),(1-xi)*(1+eta)])/4
                dP = np.array([[-(1-eta),-(1-xi)],[1-eta,-(1+xi)],[1+eta,1+xi],[-(1+eta),1-xi]])/4
                G = dP@inverse;damage = float(P@nod['d'][-1,ids[:4]])
                grad = np.zeros(3);grad[:2] = nod['d'][-1,ids[:4]]@G
                weight = w[i]*w[j]*np.linalg.det(jac)
                for imposed_pressure in [pressure,0.]:
                    dc = derivative(lambda d:evaluate(F,d,grad,imposed_pressure,0.,constitutive)['potential'],damage,step,0.,1.)
                    microstress = np.zeros(2)
                    for k in range(2):
                        def potential(value):
                            modified = grad.copy();modified[k] = value
                            return evaluate(F,damage,modified,imposed_pressure,0.,constitutive)['potential']
                        microstress[k] = derivative(potential,grad[k],step)
                    if imposed_pressure==0.:
                        zero_pressure[ids[:4]] += weight*(dc*P+G@microstress)
                    else:
                        local[ids[:4]] += weight*dc*P;gradient[ids[:4]] += weight*(G@microstress)
    nodes = np.unique(cells[:,:4]);values = nod['d'][-1,nodes];old = nod['d'][-2,nodes]
    assert np.min(values-old)>=-1e-12 and np.max(values)<=1+1e-12
    starter = (abs(points[nodes,1])<1e-10)&(points[nodes,0]<=a+1e-10)
    lower,upper = values-old<1e-8,values>1-1e-8
    def violation(residual):
        return nodal_kkt_violation(residual[nodes],values,old,starter)
    scale = float(np.dot(constitutive.phi0,constitutive.Gc))
    error = violation(local+gradient)/scale;no_gradient = violation(local)/scale
    wrong_pressure = violation(zero_pressure)/scale
    assert error<1e-5,(error,no_gradient,wrong_pressure)
    assert min(no_gradient,wrong_pressure)>1e-5,(no_gradient,wrong_pressure)
    saved = runtime/'loaded-nodal-phase-residual.npz'
    np.savez(saved,points=points[nodes],damage=values,old_damage=old,local=local[nodes],gradient=gradient[nodes],zero_pressure=zero_pressure[nodes],starter=starter,lower=lower,upper=upper)
    paths = [Path(__file__),source,mesh,field,saved,Path(__file__).parents[1]/'model.py']
    paths += [Path(__file__).with_name(n) for n in ['circular_fixed_crack.py','rectangular_circular_mesh.py','circular_mesh.py','verify_prepared_crack_phase.py','verify_prepared_pressure_history.py']]
    paths += [Path(__file__).with_name('pressure_run_record.py')]
    paths += [Path(__file__).with_name('pressure_case_data.py')]
    out.write_text(json.dumps(dict(scope=__doc__,case=args.case,passed=True,execution=context,pressure=float(pressure),
        maximum_scaled_KKT_violation=error,scaled_KKT_gate=1e-5,reference_fracture_energy_scale=scale,
        negative_controls=dict(without_gradient=no_gradient,residual_at_zero_pressure=wrong_pressure),
        increasing_free_nodes=int(np.sum(~(starter|lower|upper))),active_history_nodes=int(np.sum(lower&~starter)),
        fixed_history_nodes=int(np.sum((old>=1-1e-12)&~starter)),fixed_history_tolerance=1e-12,
        derivative_step=step,active_history_tolerance=1e-8,
        interpretation='Final loaded state compared with the immediately previous accepted damage, using scalar-potential derivatives at the actual pressure.',
        limitations=['Discrete local KKT check, not a global-minimum or propagation-threshold proof.',
                     'Spatial/time/source-parameter studies and source-figure adoption remain separate.'],
        bindings={str(path):sha(path) for path in paths}),indent=2)+'\n')
    print(out,error,no_gradient,wrong_pressure,flush=True)


if __name__=='__main__':
    main()
