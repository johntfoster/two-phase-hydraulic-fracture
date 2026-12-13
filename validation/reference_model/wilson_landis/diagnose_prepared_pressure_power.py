"""Diagnose complete pressure work with analytic and step-refined directions.

This independent one-solid pressure-bath audit preserves failed states and the
unchanged work gates. It supplies no propagation or fluid-transport evidence.
"""
from pathlib import Path
import argparse
import csv
import json
import numpy as np
from circular_fixed_crack import sha
from rectangular_circular_mesh import quarter_disk
from circular_mesh import shape
from batched_pressure_potential import evaluate
from pressure_potential_direction import directional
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
    # Quadratic geometry and Q1 damage maps are reconstructed independently.
    Ns=[];dNs=[];Ps=[];dPs=[];qw=[]
    for i,xi in enumerate(q):
        for j,eta in enumerate(q):
            N,dN=shape(xi,eta);Ns.append(N);dNs.append(dN);qw.append(w[i]*w[j])
            Ps.append(np.array([(1-xi)*(1-eta),(1+xi)*(1-eta),(1+xi)*(1+eta),(1-xi)*(1+eta)])/4)
            dPs.append(np.array([[-(1-eta),-(1-xi)],[1-eta,-(1+xi)],[1+eta,1+xi],[-(1+eta),1-xi]])/4)
    dNs=np.array(dNs);Ps=np.array(Ps);dPs=np.array(dPs)
    jac=np.einsum('eni,qnj->eqij',points[cells],dNs);inverse=np.linalg.inv(jac)
    Gq=np.einsum('qnj,eqjk->eqnk',dNs,inverse)
    Gp=np.einsum('qnj,eqjk->eqnk',dPs,inverse)
    weights=np.linalg.det(jac)*np.array(qw)[None,:]
    assert np.all(weights>0)
    steps=[.05,.025,.0125,.00625]
    energies,volumes,powers,fd_powers=[],[],[],[]
    for t,time_value in enumerate(times):
        pressure=p['pressure_rate']*max(time_value-1,0.)
        u=np.stack([nod['ux'][t],nod['uy'][t]],axis=-1)
        old_u=u if t==0 else np.stack([nod['ux'][t-1],nod['uy'][t-1]],axis=-1)
        old_d=nod['d'][t] if t==0 else nod['d'][t-1]
        F=np.broadcast_to(np.eye(3),weights.shape+(3,3)).copy()
        F[...,:2,:2]+=np.einsum('eni,eqnj->eqij',u[cells],Gq)
        dF=np.zeros_like(F);dF[...,:2,:2]=np.einsum('eni,eqnj->eqij',(u-old_u)[cells],Gq)
        damage=np.einsum('qn,en->eq',Ps,nod['d'][t,cells[:,:4]])
        dd=np.einsum('qn,en->eq',Ps,(nod['d'][t]-old_d)[cells[:,:4]])
        grad=np.zeros(weights.shape+(3,));dgrad=np.zeros_like(grad)
        grad[...,:2]=np.einsum('en,eqnk->eqk',nod['d'][t,cells[:,:4]],Gp)
        dgrad[...,:2]=np.einsum('en,eqnk->eqk',(nod['d'][t]-old_d)[cells[:,:4]],Gp)
        state=evaluate(F,damage,grad,pressure,constitutive)
        energy=float(np.sum(weights*state['energy']));volume=float(np.sum(weights*state['water_volume']))
        assert abs(energy-float(rows[t]['stored_energy']))/max(abs(energy),1e-20)<2e-9
        energies.append(energy);volumes.append(volume)
        if t:
            dt=time_value-times[t-1]
            powers.append(float(np.sum(weights*directional(F,damage,grad,pressure,constitutive,dF,dd,dgrad)))/dt)
            finite=[]
            for step in steps:
                def potential(s):
                    return evaluate(F+s*dF,damage+s*dd,grad+s*dgrad,pressure,constitutive)['potential']
                value=(-potential(2*step)+8*potential(step)-8*potential(-step)+potential(-2*step))/(12*step)
                finite.append(float(np.sum(weights*value))/dt)
            fd_powers.append(finite)
        else:
            powers.append(0.);fd_powers.append([0.]*len(steps))
        print('state',t,'time',time_value,'analytic_power',powers[-1],flush=True)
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
        state_passed=weak_relative<2e-6 and abs(defect)/scale<2e-6 and identity/scale<2e-8
        no_pressure,no_far = abs(defect-pressure_power)/scale,abs(defect+far_power)/scale
        state_passed=state_passed and min(no_pressure,no_far)>2e-6
        records.append(dict(time=float(times[t]),passed=bool(state_passed),
            finite_difference_work=[dict(step=s,power=v,relative_weak_defect=abs(v+field_power)/max(abs(v),abs(field_power),1e-20),relative_difference_from_analytic=abs(v-powers[t])/max(abs(v),abs(powers[t]),1e-20)) for s,v in zip(steps,fd_powers[t])],material_reference_energy_rate=material_rate,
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
    paths += [Path(__file__).with_name(n) for n in ['batched_pressure_potential.py','pressure_potential_direction.py']]
    out.write_text(json.dumps(dict(scope=__doc__,case=args.case,passed=all(r['passed'] for r in records),execution=context,records=records,
        reference_energy=energies,current_water_volume=volumes,
        relative_work_gate=2e-6,relative_exterior_identity_gate=2e-8,
        interpretation='Analytic envelope-directional work with step-refined scalar-potential diagnostics plus the quadratic exterior identity. Signed material finite-step defects are measured, not a dissipation or stability theorem.',
        limitations=['Uniform incompressible-water pressure bath; no phase transport or viscous heating is solved.',
                     'Loaded phase KKT and larger-load/spatial/time/source-parameter controls remain separate.'],
        bindings={str(path):sha(path) for path in paths}),indent=2)+'\n')
    print(out,max(r['relative_weak_work_defect'] for r in records),flush=True)
    assert all(r['passed'] for r in records), 'Saved failed work states; unchanged gates remain enforced'


if __name__=='__main__':
    main()
