"""Scalar mineral root, inventories and entropy detector in the closed core.

Use the principal Lambert root at the executed intact, rigid states. Bound
pore volume using the exact extrema of the cellwise quadratic effective load.
"""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
from scipy.special import lambertw
from verify_core_flood import read


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case');parser.add_argument('--name',required=True);a=parser.parse_args()
    E=Path('validation/evidence/reference-model');out=E/(a.name+'.json');assert not out.exists()
    receipt=E/(a.case+'.json');run=json.loads(receipt.read_text())
    assert run['exit_code']==0 and run['all_ranks_library_verified']
    assert run['parameters']['stage']=='closed_capillary_matrix_redistribution'
    sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    for p,digest in run['bindings'].items():assert sha(p)==digest,p
    base=Path('build/reference-model')/a.case;times,edges,state,rows=read(base)
    h=np.diff(edges,axis=1).ravel();xi,w=np.polynomial.legendre.leggauss(3);w=w/2
    linear=np.column_stack(((1-xi)/2,(1+xi)/2))
    quadratic=np.column_stack((xi*(xi-1)/2,1-xi*xi,xi*(xi+1)/2))
    S=np.einsum('qj,tcj->tcq',linear,state['S'][:,:,[0,-1]])
    P=np.einsum('qj,tcj->tcq',linear,state['P'][:,:,[0,-1]])
    curvature=run['parameters']['capillary_curvature'];phi0=.75;Ks=run['parameters']['K_s'];K=1.5
    coefficient=(phi0-K/Ks)/Ks
    def mineral(load):
        argument=coefficient/phi0*load
        assert np.all(argument > -1/np.e)
        z=-np.real(lambertw(argument))
        phi=1-phi0*np.exp(z)
        return z,phi
    effective=P+curvature*S*S/2;z,phi=mineral(effective)
    mass_errors={}
    for phase,composition,aux,post in [('gas',S,'mg','mass_gas'),('water',1-S,'mw','mass_water')]:
        average=np.einsum('q,tcq->tc',w,phi*composition)
        total=average@h
        mass_errors[phase]=dict(cell_average=float(np.max(abs(average-state[aux]))),
                               global_mass=float(np.max(abs(total-rows[post]))))
    energy_density=coefficient*(effective*np.exp(z))**2/2+phi*curvature*S*S/2
    expected_energy=np.einsum('q,tcq,c->t',w,energy_density,h)
    energy_error=float(np.max(abs(expected_energy-rows['stored_energy'])/np.maximum(abs(expected_energy),1e-20)))
    leftS,rightS=state['S'][:,:,0],state['S'][:,:,-1]
    leftP,rightP=state['P'][:,:,0],state['P'][:,:,-1]
    deltaS=rightS-leftS;deltaP=rightP-leftP
    quadratic_coefficient=curvature*deltaS**2/2
    linear_coefficient=deltaP+curvature*leftS*deltaS
    vertex=np.zeros_like(leftS)
    np.divide(-linear_coefficient,2*quadratic_coefficient,out=vertex,where=quadratic_coefficient>0)
    vertex=np.clip(vertex,0,1)
    load_vertex=leftP+deltaP*vertex+curvature*(leftS+deltaS*vertex)**2/2
    loads=np.stack([leftP+curvature*leftS**2/2,rightP+curvature*rightS**2/2,load_vertex])
    _,extreme_phi=mineral(loads)
    lower,upper=float(np.min(extreme_phi)),float(np.max(extreme_phi))
    q=np.einsum('qj,tcj->tcq',quadratic,state['qg'])
    basis=np.column_stack((np.ones(3),xi/2))
    fit=np.linalg.lstsq(np.sqrt(w)[:,None]*basis,
        np.einsum('q,tcq->qtc',np.sqrt(w),q).reshape(3,-1),rcond=None)[0]
    divergence=fit[1].reshape(len(times),len(h))/h
    rates=np.zeros_like(S);rates[1:]=np.diff(phi*S,axis=0)/np.diff(times)[:,None,None]
    entropy=-np.log(S*(1-S)+1e-4);means=np.einsum('q,tcq->tc',w,entropy)
    spread=np.maximum(means.max(axis=1)-means.min(axis=1),1e-8)
    # Continuous quadratic phase flux and zero transport speed give zero facet detector.
    flux_jump=float(np.max(abs(state['qg'][:,:-1,-1]-state['qg'][:,1:,0])))
    residual=abs((2*S-1)/(S*(1-S)+1e-4))*abs(rates+divergence[:,:,None])/phi
    residual_error=float(np.max(abs(np.einsum('q,tcq->tc',w,residual)-state['R'])))
    spread_error=float(np.max(abs(spread-rows['entropy_spread'])))
    passed=bool(0<lower<=upper<=1 and energy_error<2e-9 and residual_error<2e-5 and
        spread_error<2e-12 and flux_jump<1e-12 and
        all(max(v.values())<1e-12 for v in mass_errors.values()))
    paths=[Path(__file__),receipt,base.with_suffix('.e'),base.with_suffix('.csv'),
           Path(__file__).with_name('verify_core_flood.py')]
    out.write_text(json.dumps(dict(passed=passed,scope=__doc__,case=a.case,
        explicit_physical_beta_s=1/Ks,independent_mineral_mass_errors=mass_errors,
        maximum_relative_stored_energy_error=energy_error,
        current_pore_fraction_bounds_from_cell_load_extrema=[lower,upper],
        continuous_phase_flux_jump=flux_jump,maximum_entropy_residual_reconstruction_error=residual_error,
        maximum_same_state_entropy_spread_error=spread_error,
        fracture_or_finite_compliance_propagation_verified=False,
        bindings={str(p):sha(p) for p in paths}),indent=2)+'\n')
    print(out,passed,energy_error,residual_error,[lower,upper],flush=True)
    assert passed


if __name__=='__main__':
    main()
