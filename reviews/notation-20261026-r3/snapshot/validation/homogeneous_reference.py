#!/usr/bin/env python3
"""Independent closed-box reference for the four-phase constitutive witness.

All velocities vanish and the finite deformation is held by fixed boundaries.
Reaction and irreversible uniform damage remain coupled through composition,
compressible phase-volume equilibrium, and the same stored energy. Parameters
are nondimensional examples, not material identification. No spatial solver.
"""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import root

R0=np.array([2.,3.,.8,1.2]); KG=np.array([10.,12.,4.,8.])
MU=np.array([1.4,.9]); BULK=np.array([2.6,1.8])
NU=np.array([-1.,.8,0.,.2])
STRETCH=1.35; J=STRETCH; RATE=.08; ETA=.6
W=MU*(J**(-2/3)*(STRETCH**2+2)-3)/2+BULK*np.log(J)**2/2


def coefficients(model,d,zeta):
    if model=='I':
        k=np.array([.015,.025]); kp=np.zeros(2)
        gc=np.array([.7,1.1]); gp=np.zeros(2)
        ell=np.array([.18,.27]); ep=np.zeros(2)
    else:
        k=np.full(2,.02+.01*zeta);kp=np.full(2,.01)
        gc=np.full(2,.7+.55*zeta-.15*zeta*zeta)
        gp=np.full(2,.55-.3*zeta)
        ell=np.full(2,.18+.09*zeta);ep=np.full(2,.09)
    g=k+(1-k)*(1-d)**2;gd=-2*(1-k)*(1-d)
    gz=kp*(2*d-d*d)
    h=gc*d*d/(2*ell);hd=gc*d/ell
    hz=(gp/ell-gc*ep/ell**2)*d*d/2
    return g,gd,gz,h,hd,hz


def initial_mass():
    phi=np.array([.3,.25,.2,.25]);p=.2;S=phi[2]/sum(phi[2:])
    gamma=np.array([.3+.8*(1-S)**2,.3+.8*S*S])
    return J*phi*R0*(1+np.r_[p,p,p+gamma]/KG)


M0=initial_mass()


def state(model,extent,d):
    m=M0+J*NU*extent
    if np.any(m<=0):
        raise ValueError('Inactive phase: benchmark left its admissible domain')
    zeta=m[1]/sum(m[:2]);g,gd,gz,h,hd,hz=coefficients(model,d,zeta)
    def algebra(x):
        p,S=x
        gamma=np.array([.3+.8*(1-S)**2,.3+.8*S*S])
        intrinsic=R0*(1+np.r_[p+h,p+gamma]/KG)
        phi=m/(J*intrinsic)
        return np.array([sum(phi)-1,phi[2]-S*sum(phi[2:])])
    result=root(algebra,[.2,4/9],tol=1e-11)
    if np.linalg.norm(algebra(result.x),np.inf)>2e-10:
        raise RuntimeError(str(result.message))
    p,S=result.x;gamma=np.array([.3+.8*(1-S)**2,.3+.8*S*S])
    r=R0*(1+np.r_[p+h,p+gamma]/KG);phi=m/(J*r)
    if np.any(r<=0) or np.any(phi<=0) or not 0<S<1:
        raise ValueError('Nonpositive active state')
    x=r/R0
    Kz=np.dot(m[:2],gz*W/R0[:2])+J*np.dot(phi[:2],hz)
    Z=np.r_[-zeta,1-zeta,0.,0.]/sum(m[:2])
    mu=KG*np.log(x)/R0+Kz*Z
    mu[:2]+=g*W/R0[:2]
    psi=KG*(np.log(x)+1/x-1)/R0
    psi[:2]+=g*W/R0[:2]+h/r[:2]
    qcap=.3*sum(phi[2:])+.8*phi[2]*phi[3]/sum(phi[2:])
    energy=float(m@psi+J*qcap)
    damage=float(np.dot(m[:2],gd*W/R0[:2])+J*np.dot(phi[:2],hd))
    affinity=float(NU@mu)
    rate=-RATE*affinity
    dd=max(0.,-damage/ETA) if d<1 else 0.
    dissipation=J*RATE*affinity**2+ETA*dd**2
    return dict(m=m,phi=phi,r=r,p=p,zeta=zeta,energy=energy,damage=damage,
                affinity=affinity,rate=rate,dd=dd,dissipation=dissipation)


def rhs(model,t,y):
    a=state(model,y[0],y[1])
    return [a['rate'],a['dd'],a['dissipation']]


def run(model,end=1.):
    reference=solve_ivp(lambda t,y:rhs(model,t,y),[0,end],[0,0,0],
                        method='DOP853',rtol=2e-11,atol=2e-13,dense_output=True)
    if not reference.success:
        raise RuntimeError(reference.message)
    exact=reference.y[:2,-1]
    a0=state(model,0,0);ae=state(model,*exact)
    ledger=ae['energy']-a0['energy']+reference.y[2,-1]
    rows=[]
    for n in [20,40,80,160]:
        dt=end/n;y=np.zeros(2)
        for step in range(n):
            previous=y.copy()
            def residual(new):
                a=state(model,*new)
                return new-previous-dt*np.array([a['rate'],a['dd']])
            sol=root(residual,y,tol=1e-10)
            if np.linalg.norm(residual(sol.x),np.inf)>1e-10:
                raise RuntimeError('Backward Euler nonlinear solve failed')
            y=sol.x
            if y[1]<previous[1]-1e-12 or y[1]>1+1e-12:
                raise AssertionError('Damage constraint failed')
        error=float(np.linalg.norm(y-exact))
        rows.append(dict(steps=n,dt=dt,error_l2_state=error,final=y.tolist()))
    orders=[float(np.log(rows[k-1]['error_l2_state']/rows[k]['error_l2_state'])/np.log(2))
            for k in range(1,len(rows))]
    states=[state(model,*reference.sol(t)[:2]) for t in np.linspace(0,end,101)]
    mass_defect=max(abs(sum(a['m'])-sum(M0)) for a in states)
    assert abs(ledger)<2e-9,(model,ledger)
    assert mass_defect<1e-12
    assert min(orders)>.85 and max(orders)<1.15,(model,orders)
    assert abs(exact[0])>1e-6 and exact[1]>1e-5
    assert all(a['dissipation']>=0 for a in states)
    return dict(model=model,reference_method='DOP853 rtol=2e-11 atol=2e-13',
                final_extent_damage=exact.tolist(),final_p=ae['p'],
                final_phi=ae['phi'].tolist(),energy_initial=a0['energy'],
                energy_final=ae['energy'],integrated_dissipation=float(reference.y[2,-1]),
                energy_ledger_defect=float(ledger),mass_defect=float(mass_defect),
                backward_euler=rows,observed_orders=orders,
                min_phase_fraction=float(min(np.min(a['phi']) for a in states)))


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path)
    args=ap.parse_args()
    data=dict(category='homogeneous coupled analytical reduction and time convergence',
              physical_validation=False,spatial_pde_validation=False,
              source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              command='python3 validation/homogeneous_reference.py --output validation/evidence/homogeneous-reference.json',
              parameters=dict(r0=R0.tolist(),kg=KG.tolist(),mu=MU.tolist(),bulk=BULK.tolist(),
                              stoichiometry=NU.tolist(),stretch=STRETCH,rate_mobility=RATE,
                              damage_viscosity=ETA,initial_mass=M0.tolist(),end_time=1.),
              results=[run('I'),run('II')])
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(json.dumps(data,indent=2)+'\n')
    print(json.dumps(data,indent=2))


if __name__=='__main__':
    main()
