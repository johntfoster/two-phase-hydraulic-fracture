"""Independent diffusion reference and closed phase ledgers for capillary EG flow."""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
from verify_core_flood import read
from capillary_matrix_redistribution import CURVATURE, POROSITY, DIFFUSIVITY


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case');parser.add_argument('--name',required=True);a=parser.parse_args()
    E=Path('validation/evidence/reference-model');out=E/(a.name+'.json');assert not out.exists()
    receipt=E/(a.case+'.json');run=json.loads(receipt.read_text())
    sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    assert run['exit_code']==0 and run['all_ranks_library_verified']
    assert run['parameters']['stage']=='closed_capillary_matrix_redistribution'
    for p,digest in run['bindings'].items():assert sha(p)==digest,p
    base=Path('build/reference-model')/a.case
    times,edges,state,rows=read(base);h=np.diff(edges,axis=1).ravel()
    assert abs(times[-1]-run['parameters']['end'])<1e-12
    assert np.all(np.diff(times)>0)
    S,P=state['S'],state['P'];slopes=np.diff(S[:,:,[0,-1]],axis=-1).squeeze(-1)/h
    nu=state['nu'][:-1]
    entropy=-.5*(nu[:,:-1]*slopes[1:,:-1]+nu[:,1:]*slopes[1:,1:])
    entropy+=4/np.minimum(h[:-1],h[1:])*.5*(nu[:,:-1]+nu[:,1:])*(S[1:,:-1,-1]-S[1:,1:,0])
    defects={}
    for phase,kind in [('g','gas'),('w','water')]:
        mass=state['mg' if phase=='g' else 'mw']*h
        aggregate=float(np.max(abs(mass.sum(axis=1)-rows['mass_'+kind])))
        pressure=P+CURVATURE*S if phase=='g' else P
        jump=pressure[1:,:-1,-1]-pressure[1:,1:,0]
        q=state['q'+phase][1:]
        numerical=.5*(q[:,:-1,-1]+q[:,1:,0])+4/np.minimum(h[:-1],h[1:])*jump
        if phase=='g':numerical+=entropy
        face=np.column_stack((np.zeros(len(times)-1),numerical,np.zeros(len(times)-1)))
        local=np.diff(mass,axis=0)/np.diff(times)[:,None]+np.diff(face,axis=1)
        defects[kind]=dict(global_mass=float(np.max(abs(mass.sum(axis=1)-mass[0].sum()))),
            elemental_rate=float(np.max(abs(local))),constitutive_cell_to_global=aggregate,
            boundary_physical_flux=float(max(np.max(abs(q[:,0,0])),np.max(abs(q[:,-1,-1])))))
    xi,w=np.polynomial.legendre.leggauss(8);weights=h[:,None]*w[None,:]/2
    x=edges[:,0,None]+h[:,None]*(xi+1)/2
    linear=np.column_stack(((1-xi)/2,(1+xi)/2))
    quadratic=np.column_stack((xi*(xi-1)/2,1-xi*xi,xi*(xi+1)/2))
    actualS=np.einsum('qj,cj->cq',linear,S[-1,:,[0,-1]].T)
    actualP=np.einsum('qj,cj->cq',linear,P[-1,:,[0,-1]].T)
    amplitude=.1*np.exp(-DIFFUSIVITY*np.pi**2*times[-1])
    expectedS=.5+amplitude*np.cos(np.pi*x)
    expectedP=-CURVATURE/2*amplitude*np.cos(np.pi*x)
    expectedQ=CURVATURE/2*np.pi*amplitude*np.sin(np.pi*x)
    meanP=float(np.sum(weights*actualP));actualP-=meanP
    errors=dict(saturation_L1=float(np.sum(weights*abs(actualS-expectedS))),
        mean_free_pressure_L2=float(np.sqrt(np.sum(weights*(actualP-expectedP)**2))))
    for phase,sign in [('g',1),('w',-1)]:
        q=np.einsum('qj,cj->cq',quadratic,state['q'+phase][-1])
        errors[phase+'_physical_flux_L2']=float(np.sqrt(np.sum(weights*(q-sign*expectedQ)**2)))
    flux_sum=float(np.max(abs(state['qg']+state['qw'])))
    maximum_EV=float(np.max(abs(state['nu'])))
    maximum_speed=float(np.max(abs(state['speed'])))
    maximum_cap=float(np.max(abs(state['cap'])))
    energy=np.asarray(rows['stored_energy']);energy_increase=float(np.max(np.diff(energy)))
    allS=np.einsum('qj,tcj->tcq',linear,S[:,:,[0,-1]])
    qg=np.einsum('qj,tcj->tcq',quadratic,state['qg'])
    qw=np.einsum('qj,tcj->tcq',quadratic,state['qw'])
    bulk=np.sum(weights[None,:,:]*(qg*qg+qw*qw),axis=(1,2))
    pgas=P+CURVATURE*S
    water_jump=P[:,:-1,-1]-P[:,1:,0]
    gas_jump=pgas[:,:-1,-1]-pgas[:,1:,0]
    facet=np.sum(4/np.minimum(h[:-1],h[1:])*(water_jump**2+gas_jump**2),axis=1)
    remainder=.5*CURVATURE*POROSITY*np.sum(weights[None,:,:]*np.diff(allS,axis=0)**2,axis=(1,2))
    energy_rate=np.diff(energy)/np.diff(times)
    total_dissipation=bulk[1:]+facet[1:]
    work_defect=energy_rate+remainder/np.diff(times)+total_dissipation
    work_scale=np.maximum(np.maximum(abs(energy_rate),total_dissipation),1e-20)
    relative_work=float(np.max(abs(work_defect)/work_scale))
    entropy_zero=maximum_EV<1e-14

    bound=float(max(0.,-np.min(S),np.max(S)-1))
    ledgers=all(d['global_mass']<1e-9 and d['elemental_rate']<5e-8 and
        d['constitutive_cell_to_global']<1e-12 and d['boundary_physical_flux']<1e-12 for d in defects.values())
    passed=bool(ledgers and bound==0 and errors['saturation_L1']<.01 and
        errors['mean_free_pressure_L2']<.002 and max(errors[k] for k in errors if 'flux' in k)<.002 and
        flux_sum<1e-8 and maximum_EV<2e-7 and maximum_speed<1e-9 and maximum_cap<1e-10 and energy_increase<1e-12 and entropy_zero and relative_work<2e-6)
    paths=[Path(__file__),receipt,base.with_suffix('.e'),base.with_suffix('.csv'),
        Path(__file__).with_name('verify_core_flood.py'),Path(__file__).with_name('capillary_matrix_redistribution.py')]
    out.write_text(json.dumps(dict(scope=__doc__,case=a.case,passed=passed,errors_at_final_time=errors,
        time=float(times[-1]),cells=len(h),steps=len(times)-1,phase_mass_defects=defects,
        raw_saturation_bounds=[float(np.min(S)),float(np.max(S))],maximum_raw_bound_violation=bound,
        maximum_total_physical_flux=flux_sum,maximum_entropy_viscosity=maximum_EV,
        maximum_transport_speed=maximum_speed,maximum_linear_viscosity=maximum_cap,
        maximum_stored_energy_increase=energy_increase,stored_energy_initial_final=[float(energy[0]),float(energy[-1])],
        maximum_relative_closed_energy_work_defect=relative_work,
        closed_energy_work=dict(bulk_Darcy_dissipation=bulk[1:].tolist(),facet_pressure_penalty_dissipation=facet[1:].tolist(),capillary_backward_Euler_remainder=remainder.tolist(),signed_work_defect=work_defect.tolist()),
        final_mean_water_pressure=meanP,reference='Rigid incompressible-grain cosine diffusion; compare mean-free pressure. Finite material and separate masses retained.',
        mesh_time_convergence_verified=False,compressible_capillary_or_fracture_verified=False,
        bindings={str(p):sha(p) for p in paths}),indent=2)+'\n')
    print(out,passed,errors,defects,flush=True)
    assert passed,'Preserve failed capillary reference or phase-ledger comparison.'


if __name__=='__main__':
    main()
