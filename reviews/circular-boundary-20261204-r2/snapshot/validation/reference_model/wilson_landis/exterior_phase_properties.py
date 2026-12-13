"""Parent phase-volume aggregation for an intact exterior reference tangent.

Intrinsic phase tangents are per solid-phase volume. The active material's
G/K inputs are per calibration reference mixture volume and must first be
converted. The actual reference fractions may differ from calibration data.
"""
import numpy as np


def aggregate(phi, intrinsic_G, intrinsic_K_dr, intrinsic_B):
    phi=np.asarray(phi,dtype=float);G=np.asarray(intrinsic_G,dtype=float)
    K=np.asarray(intrinsic_K_dr,dtype=float);B=np.asarray(intrinsic_B,dtype=float)
    assert phi.shape==G.shape==K.shape==B.shape
    assert np.all(np.isfinite(np.r_[phi,G,K,B]))
    assert np.all(phi>=0) and 0<phi.sum()<1
    present=phi>0
    assert np.all(G[present]>0) and np.all(K[present]>=2*G[present]/3)
    assert np.all((B[present]>=0)&(B[present]<=1))
    fluid=1-float(phi.sum());coupling=fluid+float(phi@B)
    assert abs(coupling-(1-float(phi@(1-B))))<2e-15
    return dict(G=float(phi@G),K=float(phi@K),B=coupling,fluid_fraction=fluid,
        solid_fractions=phi.tolist(),intrinsic_G=G.tolist(),intrinsic_K_dr=K.tolist(),intrinsic_B=B.tolist())


def from_reference_data(data):
    calibration=np.asarray(data.phi0,dtype=float);active=calibration>0
    actual=calibration.copy() if data.mass is None else np.asarray(data.mass)/np.asarray(data.rho0[:2])
    assert not np.any((~active)&(actual!=0))
    G=np.zeros_like(calibration);K=G.copy();B=G.copy()
    G[active]=data.G[active]/calibration[active]
    K[active]=data.K[active]/calibration[active]
    B[active]=1-K[active]/data.Ks[active]
    result=aggregate(actual,G,K,B)
    result['calibration_solid_fractions']=calibration.tolist()
    result['normalization']='G/K input per calibration reference mixture volume; phase intrinsic tangents G/phi_s0 and K/phi_s0; actual phase-volume weights.'
    return result
