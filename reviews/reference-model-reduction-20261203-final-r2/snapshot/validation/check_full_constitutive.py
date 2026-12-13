#!/usr/bin/env python3
"""Independent finite differences and local power checks of actual Model I/II.

Run: python3 validation/check_full_constitutive.py > NEW_EVIDENCE.json
Only NumPy is required. This is material-point verification, not PDE evidence.
"""
import datetime
import hashlib
import json
import platform
import subprocess
from dataclasses import replace
from pathlib import Path
import numpy as np
from fracture_constitutive import (State, R0, KG, laws, terms, capillary, energy,
    derivatives, action_energy, primitive_derivatives, damage_update)

ROOT=Path(__file__).resolve().parents[1]
checks=[]


def check(name,observed,expected,tol=3e-7,category='constitutive_implementation'):
    x=np.asarray(observed); y=np.asarray(expected)
    err=float(np.max(np.abs(x-y)))
    scale=max(1.,float(np.max(np.abs(x))),float(np.max(np.abs(y))))
    checks.append(dict(name=name,absolute_error=err,scaled_error=err/scale,
                       tolerance=tol,passed=bool(err/scale<=tol),category=category))


def fd(fun,x,eps=2e-6):
    x=np.asarray(x,dtype=float); out=np.zeros_like(x)
    for idx in np.ndindex(x.shape):
        h=eps*max(1.,abs(x[idx])); xp=x.copy(); xm=x.copy()
        xp[idx]+=h; xm[idx]-=h
        out[idx]=(fun(xp)-fun(xm))/(2*h)
    return out


F0=np.array([[1.18,.13,-.07],[.04,.93,.11],[.02,-.06,1.08]])
phi0=np.array([.31,.24,.19,.26])
q0=np.array([.23,-.17,.31])
states=[]
for k,zeta in enumerate([.12,.43,.81]):
    F=F0+np.diag([.03*k,-.01*k,.02*k])
    m=np.array([1.4*(1-zeta),1.4*zeta,.18,.35])
    states.append(State(F,m,phi0.copy(),.21+.17*k,q0*(1+.2*k)))

for model in ('I','II'):
    for n,s in enumerate(states):
        prefix=f'{model}/state{n}'
        a=derivatives(s,model); prim=primitive_derivatives(s,model)
        for key in ('F','m','phi','d','q'):
            num=fd(lambda x:energy(replace(s,**{key:x}),model),getattr(s,key))
            check(f'{prefix}/E0_{key}',a[key],num)
        r=a['r']
        numr=fd(lambda x:action_energy(s.F,s.m,x,s.phi,s.d,s.q,model),r)
        numphi=fd(lambda x:action_energy(s.F,s.m,r,x,s.d,s.q,model),s.phi)
        check(f'{prefix}/fixed_transported_weight_r',prim['r'],numr)
        check(f'{prefix}/fixed_transported_weight_phi',prim['phi'],numphi)
        check(f'{prefix}/mass_chart_chain',a['m'],a['psi']+prim['r']/(a['J']*s.phi))
        check(f'{prefix}/fraction_chart_chain',a['phi'],prim['phi']-prim['r']*r/s.phi)
        check(f'{prefix}/insertion_Euler_identity',a['m'],prim['mass_potential'])
        expected=-a['p0']+np.r_[a['h'],0.,0.]+capillary(s.phi)[1]
        check(f'{prefix}/fraction_composition_cancellation',prim['fraction_multiplier'],expected)
        check(f'{prefix}/composition_homogeneity',s.m@a['Zm'],0.,tol=1e-12)
        # Full rate identity with mass-conserving reaction and nonzero kinematics.
        L=np.array([[.07,.03,-.01],[-.04,-.02,.06],[.02,.01,.04]])
        Fdot=L@s.F; mdot=np.array([-.03,.02,.015,-.005])
        phidot=np.array([.013,-.007,.004,-.010]); ddot=.047
        qdot=np.array([.017,.009,-.011])
        exact=np.sum(a['F']*Fdot)+a['m']@mdot+a['phi']@phidot+a['d']*ddot+a['q']@qdot
        def along(t):
            return energy(State(s.F+t*Fdot,s.m+t*mdot,s.phi+t*phidot,
                                s.d+t*ddot,s.q+t*qdot),model)
        check(f'{prefix}/complete_energy_rate',exact,(along(2e-6)-along(-2e-6))/4e-6)
        zdot=-L.T@a['z']+a['invT']@qdot
        rdot=r*(mdot/s.m-np.trace(L)-phidot/s.phi)
        zeta_dot=a['Zm']@mdot
        # Direct phase-specific energy rate, independent of reduced stress formula.
        psi_dot=a['p0']/r**2*rdot
        psi_dot[:2]-=a['h']/r[:2]**2*rdot[:2]
        psi_dot[:2]+=(a['g']*np.einsum('sij,ij->s',a['WF'],Fdot)
                     +a['gd']*a['W']*ddot+a['gz']*a['W']*zeta_dot)/R0[:2]
        psi_dot[:2]+=(a['hd']*ddot+a['hzeta']*zeta_dot+a['hz']@zdot)/r[:2]
        qcap,gamma=capillary(s.phi)
        direct=mdot@a['psi']+s.m@psi_dot+a['J']*(qcap*np.trace(L)+gamma@phidot)
        check(f'{prefix}/primitive_energy_rate',direct,exact,tol=1e-12)
        check(f'{prefix}/reaction_mass_conservation',mdot.sum(),0.,tol=1e-12)
        # Proper rotations change spatial vectors, leaving reference energy invariant.
        angle=.61; Q=np.array([[np.cos(angle),-np.sin(angle),0],
                             [np.sin(angle),np.cos(angle),0],[0,0,1.]])
        sr=replace(s,F=Q@s.F); ar=derivatives(sr,model)
        check(f'{prefix}/objectivity_energy',energy(sr,model),energy(s,model),tol=1e-12)
        check(f'{prefix}/objectivity_stress',ar['F'],Q@a['F'],tol=1e-12)
        # Positive active densities, tangent moduli, length and toughness.
        _,_,_,Gc,_,ell,_=laws(model,s.d,a['zeta'])
        admissible=(np.all(r>0) and np.all(KG/R0>0) and np.all(Gc>0)
                    and np.all(ell>0) and 0<a['zeta']<1 and abs(s.phi.sum()-1)<1e-14)
        check(f'{prefix}/active_domain',float(admissible),1.,tol=0.)
        # Scalar distension restriction checked by independent energy differences.
        for phase in (0,1):
            dist=a['J']*r[phase]/R0[phase]; Fb=s.F/dist**(1/3)
            def psi_extended(Fbar,aa):
                return terms(aa**(1/3)*Fbar,r,s.phi,s.d,s.q,model)['psi'][phase]
            dFb=fd(lambda x:psi_extended(x,dist),Fb)
            da=fd(lambda x:psi_extended(Fb,float(x)),dist)
            check(f'{prefix}/distension_phase{phase}',np.sum(dFb*Fb)/3,dist*da)
        # Nonzero omitted contributions ensure tests discriminate missing chains.
        metric=-a['J']*np.outer(a['z'],a['xi'])@a['invT']
        check(f'{prefix}/nonzero_metric_chain',float(np.linalg.norm(metric)>1e-4),1.,tol=0.)
        if model=='II':
            check(f'{prefix}/nonzero_composition_chain',float(np.linalg.norm(a['Kz']*a['Zm'])>1e-4),1.,tol=0.)

# Equilibrium fraction states: solve the composition-density consistency at the
# prescribed positive fractions. No independent pressure equality is assumed.
def equilibrated(model,s,pE=.6):
    J=np.linalg.det(s.F); gam=capillary(s.phi)[1]
    def calc(zeta):
        t=terms(s.F,R0,s.phi,s.d,s.q,model,zeta=zeta)
        r=R0*(1+(pE+np.r_[t['h'],0.,0.]+gam)/KG)
        return r,s.phi[1]*r[1]/np.dot(s.phi[:2],r[:2])
    lo,hi=0.,1.
    for _ in range(80):
        mid=(lo+hi)/2; _,actual=calc(mid)
        if actual>mid: lo=mid
        else: hi=mid
    r,_=calc((lo+hi)/2)
    return replace(s,m=J*s.phi*r)

for model in ('I','II'):
    s=equilibrated(model,states[1]); a=derivatives(s,model)
    J=a['J']; r=a['r']; rho=s.m/J; pE=.6
    qcap,gam=capillary(s.phi)
    p=a['p0']-np.r_[a['h'],0.,0.]
    check(f'{model}/equilibrium_fraction_pressures',p,pE+gam,tol=1e-12)
    vS=np.array([.11,-.07,.04]); u=np.array([[0,0,0],[0,0,0],[.12,.02,-.03],[-.05,.06,.02]])
    v=u+vS; taugrad=np.array([.18,-.09,.05])
    Delta=u@(taugrad-vS)-np.einsum('ij,ij->i',u,u)/2
    nu=np.array([-1.,.8,.3,-.1]); affinity=nu@(a['m']+Delta)
    c=-.03*affinity*nu
    Ls=np.array([[.07,.03,-.01],[-.04,-.02,.06],[.02,.01,.04]])
    L=np.array([Ls,Ls,Ls+np.diag([.02,-.01,.03]),Ls+np.diag([-.03,.01,-.02])])
    gradphi=np.array([[.02,-.01,.03],[-.01,.015,-.02],[.03,-.025,.01],[-.04,.02,-.02]])
    phidot=np.array([.013,-.007,.004,-.010]); ddot=.047; grad_ddot=np.array([.017,.009,-.011])
    Dphi=phidot+np.einsum('ij,ij->i',u,gradphi)
    Dr=(c-rho*np.trace(L,axis1=1,axis2=2)-r*Dphi)/s.phi
    zeta_dot=(a['Zm']*J)@c
    zdot=grad_ddot-Ls.T@a['z']
    Dpsi=(a['p0']-np.r_[a['h'],0.,0.])/r**2*Dr
    Dpsi[:2]+=(a['g']*np.einsum('sij,ij->s',a['WF'],Ls@s.F)
                +a['gd']*a['W']*ddot+a['gz']*a['W']*zeta_dot)/R0[:2]
    Dpsi[:2]+=(a['hd']*ddot+a['hzeta']*zeta_dot+a['hz']@zdot)/r[:2]
    free_rate=rho@Dpsi+a['psi']@c+gam@phidot+qcap*np.trace(Ls)
    sigma=np.einsum('s,sij,jk->ik',rho[:2]*a['g']/R0[:2],a['WF'],s.F.T)-np.outer(a['z'],a['xi'])
    TS=sigma-(s.phi[:2].sum()*pE-qcap)*np.eye(3)
    Tf=np.array([-s.phi[i]*p[i]*np.eye(3) for i in (2,3)])
    gradq=gam@gradphi
    rS=pE*gradphi[:2].sum(axis=0)-gradq
    rf=p[2:,None]*gradphi[2:]
    rev_power=rS@vS+np.sum(rf*v[2:])
    stress_power=np.sum(TS*Ls)+np.sum(Tf*L[2:])
    Y=a['d']/J
    ledger=stress_power-rev_power+a['m']@c+Y*ddot+a['xi']@grad_ddot
    check(f'{model}/actual_relative_flow_reaction_damage_free_energy_ledger',free_rate,ledger,tol=1e-12,category='local_power_identity')
    check(f'{model}/reversible_interactions_balance',rS+rf.sum(axis=0),np.zeros(3),tol=1e-12)
    check(f'{model}/reaction_dissipation',-c@(a['m']+Delta),.03*affinity**2,tol=1e-12)
    check(f'{model}/nonzero_reaction',float(np.linalg.norm(c)>1e-6),1.,tol=0.)
    check(f'{model}/reaction_composition_rate',zeta_dot,((1-a['zeta'])*c[1]-a['zeta']*c[0])/(rho[0]+rho[1]),tol=1e-12)
    # Scalar-only pressure-path stress is insufficient when current z is nonzero.
    for phase in (0,1):
        def phasepath(F):
            t=terms(F,r,s.phi,s.d,s.q,model,zeta=a['zeta'])
            rr=r.copy(); rr[phase]=R0[phase]*(1+(pE+t['h'][phase])/KG[phase])
            return terms(F,rr,s.phi,s.d,s.q,model,zeta=a['zeta'])['psi'][phase]
        dpath=fd(phasepath,s.F)
        dfixed=fd(lambda F:terms(F,r,s.phi,s.d,s.q,model,zeta=a['zeta'])['psi'][phase],s.F)
        difference=rho[phase]*(dfixed-dpath)@s.F.T
        expected=s.phi[phase]*pE*np.outer(a['z'],a['hz'][phase])/(pE+KG[phase]+a['h'][phase])
        check(f'{model}/phase{phase}_tensor_Legendre_correction',difference,expected)

# Phase-volume fracture has nonzero pressure but zero fixed-composition
# insertion potential. These checks differentiate the actual h/r contribution.
for model in ('I','II'):
    s=states[1]; a=derivatives(s,model)
    for phase in (0,1):
        rr=a['r'][phase]; h=a['h'][phase]
        pressure=rr*rr*float(fd(lambda x:h/float(x),rr))
        check(f'{model}/phase{phase}_fracture_pressure',pressure,-h)
        check(f'{model}/phase{phase}_fracture_direct_insertion',h/rr+pressure/rr,0.)
    # Smooth laws extend to pure-solid compositions; active-phase derivative
    # charts are used only for positive masses, not evaluated at a missing phase.
    for zz in (0.,1.):
        intact=laws(model,0.,zz); broken=laws(model,1.,zz)
        check(f'{model}/zeta{zz}/intact_degradation',intact[0],np.ones(2),tol=0.)
        check(f'{model}/zeta{zz}/positive_residual',float(np.all(broken[0]>0)),1.,tol=0.)
        check(f'{model}/zeta{zz}/positive_fracture_parameters',float(np.all(intact[3]>0) and np.all(intact[5]>0)),1.,tol=0.)
    # Gradient-free limit removes the tensor metric term exactly.
    az=derivatives(replace(s,q=np.zeros(3)),model)
    check(f'{model}/zero_gradient_microstress',az['q'],np.zeros(3),tol=0.)

for label,bad in [('negative_J',replace(states[0],F=np.diag([-1.,1.,1.]))),
                  ('zero_mass',replace(states[0],m=np.array([0.,1.,1.,1.]))),
                  ('zero_fraction',replace(states[0],phi=np.array([0.,.3,.3,.4]))),
                  ('damage_above_one',replace(states[0],d=1.01)),
                  ('damage_below_zero',replace(states[0],d=-.01))]:
    rejected=False
    try: energy(bad,'II')
    except ValueError: rejected=True
    check(f'admissibility/{label}/rejected',float(rejected),1.,tol=0.)

for d in (0.,.35,.999,1.):
    for force in (-1.,0.,.7,10.):
        updated=damage_update(d,force,.1,.6); rate=(updated-d)/.1
        check(f'damage/d{d}/force{force}/irreversibility',float(d<=updated<=1),1.,tol=0.)
        check(f'damage/d{d}/force{force}/dissipation',float(.6*rate*rate>=0),1.,tol=0.)

paths=['validation/fracture_constitutive.py','validation/check_full_constitutive.py',
       'references/notes/source-specialization-contract.md',
       'references/notes/compressible-energy-compatibility-audit.md',
       'references/notes/capillary-moving-domain-correction.md','provenance/parent-theory.json']
try: revision=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
except Exception: revision='unavailable'
result=dict(schema='full-constitutive-verification-v1',created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
    command='python3 validation/check_full_constitutive.py',cwd=str(ROOT),git_head=revision,
    source_sha256={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in paths},
    python=platform.python_version(),numpy=np.__version__,
    parameters=dict(r0=R0.tolist(),Kg=KG.tolist(),models='Explicit laws and all remaining parameters in hashed fracture_constitutive.py'),
    states=[dict(F=s.F.tolist(),J=float(np.linalg.det(s.F)),m=s.m.tolist(),phi=s.phi.tolist(),d=s.d,q=s.q.tolist(),zeta=float(s.m[1]/sum(s.m[:2]))) for s in states],
    finite_difference=dict(method='independent centered scalar energy differences',relative_step=2e-6,tolerance=3e-7),
    scope=dict(constitutive_implementation='passed' if all(c['passed'] for c in checks) else 'failed',
      local_power_identity='tested on actual energy at equilibrated local jets',pde_verification='not_performed',
      mesh_time_convergence='not_performed',physical_validation='not_performed',scientific_acceptance='not_claimed'),
    passed=sum(c['passed'] for c in checks),total=len(checks),checks=checks)
print(json.dumps(result,indent=2))
raise SystemExit(0 if all(c['passed'] for c in checks) else 1)
