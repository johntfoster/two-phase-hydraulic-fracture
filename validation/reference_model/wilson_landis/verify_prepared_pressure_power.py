"""Audit prescribed-pressure and exterior-source work on a prepared crack.

Finite-step material remainders are measured and signed. Their use does not
prove energy stability or replace a phase-mass transport equation.
"""
from pathlib import Path
import argparse
import csv
import json
import numpy as np
from circular_fixed_crack import sha
from rectangular_circular_mesh import quarter_disk
from circular_mesh import shape
from model import evaluate
from pressure_case_data import constitutive_data
from pressure_run_record import read_run
from verify_prepared_pressure_history import fields
from verify_exterior_loaded_reference import stiffness,remote


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case');parser.add_argument('--name',required=True)
    parser.add_argument('--allow-failed-prefix', action='store_true')
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model');source = E/(args.case+'.json')
    run, context = read_run(source, args.case, args.allow_failed_prefix)
    p = run['parameters'];a,h,R,m = p['half_length'],p['spacing'],p['radius'],p['modes']
    runtime = Path('.agent-runtime/reference-model/wilson-landis')/args.name;out = E/(args.name+'.json')
    assert not runtime.exists() and not out.exists();runtime.mkdir(parents=True)
    mesh = runtime/'disk.msh'
    points,cells,boundary = quarter_disk(mesh,a+4.,4.,R,round((a+4.)/h),round(4/h),24)
    assert sha(mesh)==next(v for k,v in run['bindings'].items() if k.endswith('/disk.msh'))
    base = Path('build/reference-model/wilson-landis')/args.case
    times,nod = fields(base.with_suffix('.e'),points)
    with base.with_suffix('.csv').open() as f:rows = list(csv.DictReader(f))
    assert len(rows)==len(times)
    c = np.array([[float(row['modal_'+str(i)]) for i in range(1+2*m)] for row in rows])
    coefficient = run['reference_coefficients'];G,K,B = [coefficient[k] for k in ['G','K','B']]
    D,L = stiffness(G,K,R,m);constitutive = constitutive_data(run);q,w = np.polynomial.legendre.leggauss(5)
    energies,volumes,powers = [],[],[]
    for t,time_value in enumerate(times):
        pressure = p['pressure_rate']*max(time_value-1,0.)
        u = np.stack([nod['ux'][t],nod['uy'][t]],axis=-1)
        old_u = u if t==0 else np.stack([nod['ux'][t-1],nod['uy'][t-1]],axis=-1)
        old_d = nod['d'][t] if t==0 else nod['d'][t-1]
        energy = volume = power = 0.
        for ids in cells:
            xy = points[ids]
            for i,xi in enumerate(q):
                for j,eta in enumerate(q):
                    N,dN = shape(xi,eta);jac = xy.T@dN;inverse = np.linalg.inv(jac)
                    F = np.eye(3);F[:2,:2] += u[ids].T@dN@inverse
                    dF = np.zeros((3,3));dF[:2,:2] = (u[ids]-old_u[ids]).T@dN@inverse
                    P = np.array([(1-xi)*(1-eta),(1+xi)*(1-eta),(1+xi)*(1+eta),(1-xi)*(1+eta)])/4
                    dP = np.array([[-(1-eta),-(1-xi)],[1-eta,-(1+xi)],[1+eta,1+xi],[-(1+eta),1-xi]])/4
                    damage = float(P@nod['d'][t,ids[:4]])
                    dd = float(P@(nod['d'][t,ids[:4]]-old_d[ids[:4]]))
                    grad = np.zeros(3);grad[:2] = nod['d'][t,ids[:4]]@dP@inverse
                    dgrad = np.zeros(3);dgrad[:2] = (nod['d'][t,ids[:4]]-old_d[ids[:4]])@dP@inverse
                    state = evaluate(F,damage,grad,pressure,0.,constitutive)
                    weight = w[i]*w[j]*np.linalg.det(jac)
                    energy += weight*state['energy'];volume += weight*np.linalg.det(F)*sum(state['fractions'])
                    if t:
                        step = .05
                        def potential(s):
                            return evaluate(F+s*dF,damage+s*dd,grad+s*dgrad,pressure,0.,constitutive)['potential']
                        derivative = (-potential(2*step)+8*potential(step)-8*potential(-step)+potential(-2*step))/(12*step)
                        power += weight*derivative/(time_value-times[t-1])
        assert abs(energy-float(rows[t]['stored_energy']))/max(abs(energy),1e-20)<2e-9
        energies.append(energy);volumes.append(volume);powers.append(power)
    records = []
    for t in range(1,len(times)):
        dt = times[t]-times[t-1];pressure = p['pressure_rate']*(times[t]-1)
        u_increment = np.stack([nod['ux'][t]-nod['ux'][t-1],nod['uy'][t]-nod['uy'][t-1]],axis=-1)
        dp = p['pressure_rate']*dt;affine,_ = remote(G,K,B,dp,0.,0.)
        moment = np.zeros(1+2*m);far = np.zeros_like(moment)
        for tag,ids1 in boundary:
            if tag!=4:continue
            ids = np.array(ids1)-1;xy = points[ids]
            for z,weight in zip(q,w):
                N = np.array([z*(z-1)/2,z*(z+1)/2,1-z*z])
                tangent = np.array([z-.5,z+.5,-2*z])@xy;position = N@xy;r = np.linalg.norm(position)
                er = position/r;et = np.array([-er[1],er[0]]);theta = np.arctan2(position[1],position[0])
                H = np.zeros((2,1+2*m));H[:,0] = er
                for k in range(m):
                    n = 2*(k+1);H[:,1+2*k] = er*np.cos(n*theta);H[:,2+2*k] = et*np.sin(n*theta)
                measure = weight*R*np.linalg.det(np.array([position,tangent]))/(r*r)
                moment += measure*H.T@(N@u_increment[ids]);far += measure*H.T@(affine@position)
        dc = c[t]-c[t-1];assert np.max(abs(moment-far-L*dc))<2e-10
        field_power = float(moment@D@c[t]/dt);far_power = float(far@D@c[t]/dt)
        exterior_rate = float((.5*c[t]@(L*(D@c[t]))-.5*c[t-1]@(L*(D@c[t-1])))/dt)
        exterior_BE = float(.5*dc@(L*(D@dc))/dt)
        identity = abs(field_power-far_power-exterior_rate-exterior_BE)
        pressure_power = pressure*(volumes[t]-volumes[t-1])/dt
        material_rate = (energies[t]-energies[t-1])/dt
        material_BE = powers[t]-material_rate+pressure_power
        applied = pressure_power-far_power
        defect = applied-material_rate-exterior_rate-material_BE-exterior_BE
        scale = max(abs(pressure_power),abs(far_power),abs(field_power),1e-20)
        weak_relative = abs(powers[t]+field_power)/max(abs(powers[t]),abs(field_power),1e-20)
        assert weak_relative<2e-6 and abs(defect)/scale<2e-6 and identity/scale<2e-8,(weak_relative,defect/scale,identity/scale)
        no_pressure,no_far = abs(defect-pressure_power)/scale,abs(defect+far_power)/scale
        assert min(no_pressure,no_far)>2e-6,(no_pressure,no_far)
        records.append(dict(time=float(times[t]),material_reference_energy_rate=material_rate,
            water_pressure_work=pressure_power,prescribed_far_motion_power=far_power,
            prescribed_total_source_power=applied,endpoint_pressure_transform_work=powers[t],
            exterior_field_power=field_power,exterior_perturbation_energy_rate=exterior_rate,
            signed_material_backward_Euler_defect=material_BE,positive_exterior_backward_Euler_defect=exterior_BE,
            combined_energy_defect=defect,relative_weak_work_defect=weak_relative,
            normalized_without_water_pressure=no_pressure,normalized_without_far_motion=no_far))
    paths = [Path(__file__),source,mesh,base.with_suffix('.e'),base.with_suffix('.csv'),Path(__file__).parents[1]/'model.py']
    paths += [Path(__file__).with_name(n) for n in ['circular_fixed_crack.py','rectangular_circular_mesh.py','circular_mesh.py','verify_exterior_loaded_reference.py','verify_prepared_pressure_history.py']]
    paths += [Path(__file__).with_name('pressure_run_record.py')]
    paths += [Path(__file__).with_name('pressure_case_data.py')]
    out.write_text(json.dumps(dict(scope=__doc__,case=args.case,passed=True,execution=context,records=records,
        reference_energy=energies,current_water_volume=volumes,
        relative_work_gate=2e-6,relative_exterior_identity_gate=2e-8,
        interpretation='Independent scalar-potential directional work plus the quadratic exterior identity. Signed material finite-step defects are measured, not a dissipation or stability theorem.',
        limitations=['Uniform incompressible-water pressure bath; no phase transport or viscous heating is solved.',
                     'Loaded phase KKT and larger-load/spatial/time/source-parameter controls remain separate.'],
        bindings={str(path):sha(path) for path in paths}),indent=2)+'\n')
    print(out,max(r['relative_weak_work_defect'] for r in records),flush=True)


if __name__=='__main__':
    main()
