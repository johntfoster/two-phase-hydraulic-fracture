"""Retain the finite-grain backward-Euler remainder in closed-core work.

At fixed intact deformation, E_s=0.5*C*(p_E*r)^2 and
delta(phi)=-phi_s0*r_old*expm1(delta(log r)). The capillary remainder uses
the old pore fraction. This checks the small finite-compliance correction
without replacing it by zero or differencing rounded pore fractions.
"""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
from scipy.special import lambertw
from verify_core_flood import read


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--name',required=True);a=parser.parse_args()
    E=Path('validation/evidence/reference-model');out=E/(a.name+'.json');assert not out.exists()
    sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest();paths=[Path(__file__),Path(__file__).with_name('verify_core_flood.py')];records=[]
    for n in [16,32,64]:
        case=f'physical-grain-capillary-redistribution-n{n}-r1';receipt=E/(case+'.json');run=json.loads(receipt.read_text())
        assert run['exit_code']==0 and run['all_ranks_library_verified']
        for p,h in run['bindings'].items():assert sha(p)==h,p
        base=Path('build/reference-model')/case;t,edges,state,rows=read(base);width=np.diff(edges,axis=1).ravel()
        xi,w=np.polynomial.legendre.leggauss(8);weights=width[:,None]*w[None,:]/2
        L=np.column_stack(((1-xi)/2,(1+xi)/2));N=np.column_stack((xi*(xi-1)/2,1-xi*xi,xi*(xi+1)/2))
        S=np.einsum('qj,tcj->tcq',L,state['S'][:,:,[0,-1]]);P=np.einsum('qj,tcj->tcq',L,state['P'][:,:,[0,-1]])
        c=run['parameters']['capillary_curvature'];phi0=.75;Ks=run['parameters']['K_s'];C=(phi0-1.5/Ks)/Ks
        pE=P+c*S*S/2;z=-np.real(lambertw(C*pE/phi0));r=np.exp(z)
        delta_phi=-phi0*r[:-1]*np.expm1(np.diff(z,axis=0))
        force=pE*r;delta_grain=.5*C*np.diff(force,axis=0)*(force[1:]+force[:-1])
        grain=np.sum(weights[None,:,:]*(pE[1:]*delta_phi-delta_grain),axis=(1,2))
        capillary=np.sum(weights[None,:,:]*(.5*c*(1-phi0*r[:-1])*np.diff(S,axis=0)**2),axis=(1,2))
        qg=np.einsum('qj,tcj->tcq',N,state['qg']);qw=np.einsum('qj,tcj->tcq',N,state['qw'])
        bulk=np.sum(weights[None,:,:]*(qg*qg+qw*qw),axis=(1,2))[1:]
        pg=state['P']+c*state['S'];p=state['P']
        facet=np.sum(4/np.minimum(width[:-1],width[1:])*((pg[:,:-1,-1]-pg[:,1:,0])**2+(p[:,:-1,-1]-p[:,1:,0])**2),axis=1)[1:]
        rate=np.diff(rows['stored_energy'])/np.diff(t);scale=np.maximum(np.maximum(abs(rate),bulk+facet),1e-20)
        relative=float(np.max(abs(rate+(capillary+grain)/np.diff(t)+bulk+facet)/scale))
        correction=float(np.max(abs(grain/np.diff(t))/scale))
        assert relative<2e-6 and np.min(grain)>-1e-25
        records.append(dict(case=case,cells=n,maximum_relative_full_work_defect=relative,
            maximum_relative_grain_remainder_correction=correction,grain_backward_Euler_remainders=grain.tolist(),
            stable_pore_increment_used=True))
        paths += [receipt,base.with_suffix('.e'),base.with_suffix('.csv')]
    out.write_text(json.dumps(dict(passed=True,scope=__doc__,records=records,bindings={str(p):sha(p) for p in paths}),indent=2)+'\n')
    print(out,[(r['cells'],r['maximum_relative_full_work_defect'],r['maximum_relative_grain_remainder_correction']) for r in records],flush=True)


if __name__=='__main__':
    main()
