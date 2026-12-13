"""Independent one-solid scalar energy for GOAL item10.

Forces difference the unrelaxed energy with mineral volume held fixed at its
independently bracketed stationary value. No compiled stress/damage formulas
are imported. The pre-amendment scalar reader remains unchanged for old runs.
"""
import numpy as np
from model import elastic, mineral_volume


def evaluate(F,d,q,pw,S,data,beta_s,fixed_r=None):
    assert data.phi0[1]==0 and data.mass is None and np.isfinite(beta_s) and beta_s>=0
    phi0,G,K,Ks,Gc,ell,shape=[float(getattr(data,n)[0]) for n in
                            ['phi0','G','K','Ks','Gc','ell','shape']]
    J=float(np.linalg.det(F));assert J>0
    spatial=np.linalg.solve(np.asarray(F).T,q)
    h=Gc/2*(d*d/ell+ell*np.dot(spatial,spatial))
    pE=pw-data.capillary_offset+data.capillary_curvature*S*S/2
    pg=pw+data.capillary_curvature*S
    chi=d*d*(3-2*d);C=(phi0-K/Ks)/Ks*(1-chi)+phi0*beta_s*chi
    x=K/Ks*(1-chi)
    r=mineral_volume(phi0,C*(pE+h),x*np.log(J)) if fixed_r is None else fixed_r
    A=x*np.log(J)-phi0*np.log(r)
    if C==0:
        assert A==0, 'Constrained zero-compliance endpoint requires mineral volume1.'
        penalty=0.
    else:
        penalty=A*A/(2*C)
    solid=elastic(F,d,G,K,shape)+penalty+phi0*r*h
    potential=solid+phi0*pE*r-J*pE
    pore=1-phi0*r/J;fractions=pore*np.array([S,1-S]);pressures=np.array([pg,pw])
    ratios=np.ones(2);energy=solid
    for f in range(2):
        if data.fluid_bulk[f]>0:
            ratios[f]+=pressures[f]/data.fluid_bulk[f]
            if ratios[f]<=0:raise ValueError('Nonpositive fluid density')
            energy+=J*fractions[f]*ratios[f]*data.fluid_bulk[f]*(np.log(ratios[f])+1/ratios[f]-1)
    energy+=J*pore*(data.capillary_offset+data.capillary_curvature*S*S/2)
    return dict(energy=energy,potential=potential,J=J,r=r,C=C,h=h,pE=pE,pg=pg,
                solid_fraction=phi0*r/J,pore=pore,fractions=fractions,
                masses=J*fractions*data.rho0[2:]*ratios)


def properties(F,d,q,pw,S,data,beta_s,pw_gradient=None,saturation_gradient=None):
    state=evaluate(F,d,q,pw,S,data,beta_s);r=state['r'];step=1e-6
    result=dict(fracture_J=state['J'],fracture_reference_energy=state['energy'],
        fracture_solid_fraction=state['solid_fraction'],fracture_mineral_volume=r,
        fracture_solid_reference_mass=float(data.phi0[0]*data.rho0[0]),
        fracture_gas_fraction=state['fractions'][0],fracture_water_fraction=state['fractions'][1],
        fracture_gas_reference_mass=state['masses'][0],fracture_water_reference_mass=state['masses'][1],
        fracture_equivalent_pressure=state['pE'],fracture_pressure_g=state['pg'],fracture_pressure_w=pw)
    def potential(f=F,damage=d,gradient=q):
        return evaluate(f,damage,gradient,pw,S,data,beta_s,fixed_r=r)['potential']
    for i in range(3):
        for j in range(3):
            delta=np.zeros((3,3));delta[i,j]=step
            coarse=(potential(f=F+delta)-potential(f=F-delta))/(2*step)
            fine=(potential(f=F+delta/2)-potential(f=F-delta/2))/step
            # At zero strain the tension/compression split is C1. Cancel
            # the O(step) asymmetric central-difference error there.
            result[f'fracture_P{i}{j}']=2*fine-coarse
    result['fracture_damage_force']=(potential(damage=d+step)-potential(damage=d-step))/(2*step)
    g=-float(data.shape[0])*np.expm1(np.log((data.shape[0]-1)/data.shape[0])*(1-d)**2)
    result.update(fracture_drag_weight=float(g),fracture_shear_weight=float(1-g))
    pgrad=np.zeros(3) if pw_gradient is None else np.asarray(pw_gradient)
    sgrad=np.zeros(3) if saturation_gradient is None else np.asarray(saturation_gradient)
    for i in range(3):
        delta=np.eye(3)[i]*step
        result[f'microstress_{i}']=(potential(gradient=q+delta)-potential(gradient=q-delta))/(2*step)
        grad=np.zeros(2)
        for arg,coefficient in enumerate([q[i],pgrad[i],sgrad[i]]):
            if coefficient==0:continue
            plus=[d,pw,S];minus=plus.copy();plus[arg]+=step;minus[arg]-=step
            a=evaluate(F,plus[0],q,plus[1],plus[2],data,beta_s)['fractions']
            b=evaluate(F,minus[0],q,minus[1],minus[2],data,beta_s)['fractions']
            grad+=coefficient*(a-b)/(2*step)
        result[f'gas_gradient_{i}']=grad[0];result[f'water_gradient_{i}']=grad[1]
    return result
