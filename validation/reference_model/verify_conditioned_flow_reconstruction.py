"""Retain analytic compliance controls and check thin-cell derivatives at90 digits.

The thin-cell oracle differentiates the saved Q2 polynomial in arbitrary
precision, including the actual rounded reference nodes and velocity values.
It checks the current gradients, phase fluxes and Newtonian heating against
an independent Lambert-W mineral root. The original2e-12 relative gate stays.
"""
from pathlib import Path
import argparse
import hashlib
import json
import sys
import mpmath as mp
import numpy as np

import verify_compliant_flow_reconstruction as analytic
from conditioned_compliant_flow_profiles import reconstruct
from model import Data
from wilson_landis.verify_opening_geometry import SQUARE


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    out = E/(args.name+'.json')
    assert not out.exists()
    analytic_name = args.name+'-analytic'
    analytic.reconstruct = reconstruct
    sys.argv = [sys.argv[0], '--name', analytic_name]
    analytic.main()
    mp.mp.dps = 90
    M = lambda x: mp.matrix(np.asarray(x).tolist())
    local = [.17, .31]
    xi, eta = map(mp.mpf, local)
    def one(z):
        return [z*(z-1)/2, z*(z+1)/2, 1-z*z], [z-mp.mpf('.5'), z+mp.mpf('.5'), -2*z]
    a, da = one(xi)
    b, db = one(eta)
    ids = [(0,0),(1,0),(1,1),(0,1),(2,0),(1,2),(2,1),(0,2),(2,2)]
    N = mp.matrix([[a[i]*b[j] for i,j in ids]])
    G = mp.matrix([[da[i]*b[j], a[i]*db[j]] for i,j in ids])
    P = mp.matrix([[(1-xi)*(1-eta), (1+xi)*(1-eta), (1+xi)*(1+eta), (1-xi)*(1+eta)]])/4
    B = mp.matrix([[-(1-eta),-(1-xi)], [1-eta,-(1+xi)], [1+eta,1+xi], [-(1+eta),1-xi]])/4
    data = Data(G=np.array([.3,0.]), K=np.array([.6,0.]), Ks=np.array([3.,1.]),
                phi0=np.array([.8,0.]), rho0=np.array([1.,1.,2.,3.]),
                fluid_bulk=np.array([1.,10.]), Gc=np.array([.0025,0.]),
                ell=np.array([.5,1.]), shape=np.array([1.01,1.01]),
                capillary_offset=0., capillary_curvature=.2)
    material = dict(degradation_shape=1.01, gas_viscosity=1.5e-12, water_viscosity=8.333333333333333e-11)
    records = []
    for height in [.1, 1e-5, 1e-8, 1e-10]:
        X = np.array([3.5,3.]) + SQUARE*np.array([.0625,height])
        u = (X-X[8])@np.array([[.1,.02],[-.03,.2]]).T + [.003,-.002]
        dt = .07
        previous = u-dt*((X-X[8])@np.array([[.01,.02],[.03,.01]]).T+[.07,-.03])
        vs_nodes = (u-previous)/dt
        velocities = {f:(X-X[8])@np.array([[.04,-scale],[.02,.03]]).T+[scale,.11]
                      for f,scale in [('g',.4),('w',.8)]}
        pw = .05+.1*(X[:,0]-X[8,0])+.06*(X[:,1]-X[8,1])
        saturation = np.full(9,.2)
        matrix = M(X).T*G
        reference_G, reference_B = G*matrix**-1, B*matrix**-1
        F = mp.eye(3)
        dF = M(u).T*reference_G
        for i in range(2):
            for j in range(2): F[i,j] += dF[i,j]
        invF = F**-1
        solid = N*M(vs_nodes)
        gradsolid = mp.zeros(3)
        raw = M(vs_nodes).T*reference_G
        for i in range(2):
            for j in range(2): gradsolid[i,j] = raw[i,j]
        gradsolid *= invF
        pressure = (P*M(pw[:4]))[0]+mp.mpf(.13)
        S = (P*M(saturation[:4]))[0]+mp.mpf(.1)
        h = mp.mpf(.0025)/(2*mp.mpf(.5))
        for beta in [0.,1/3]:
            r = mp.exp(-mp.lambertw(mp.mpf(beta)*(pressure+mp.mpf(.2)*S*S/2+h)))
            pore = 1-mp.mpf(.8)*r/mp.det(F)
            actual = reconstruct(X,u,previous,np.ones(9),pw,saturation,velocities,.13,.1,local,dt,material,data,['g','w'],beta_s=beta)
            errors = {}
            for i,phase in enumerate(['g','w']):
                fraction = pore*(S if phase=='g' else 1-S)
                v = N*M(velocities[phase])
                grad = mp.zeros(3)
                raw = M(velocities[phase]).T*reference_G
                for k in range(2):
                    for j in range(2): grad[k,j] = raw[k,j]
                grad *= invF
                sym = (grad+grad.T)/2
                dev = sym-mp.eye(3)*sum(sym[k,k] for k in range(3))/3
                dp = reference_B.T*M(pw[:4])
                dp = (mp.matrix([[dp[0],dp[1],0]])*invF)[0]
                expected = dict(phi=fraction, q=[fraction*(v[j]-solid[j]) for j in range(2)],
                                physical_shear_heating=2*fraction*mp.mpf(material['gas_viscosity' if phase=='g' else 'water_viscosity'])*sum(value*value for value in dev),
                                intrinsic_velocity_normal_gradient=grad[0,1],
                                relative_velocity_normal_gradient=(grad-gradsolid)[0,1],
                                pressure_gradient=dp)
                for key,value in expected.items():
                    oracle = np.array([float(t) for t in value]) if isinstance(value,list) else float(value)
                    errors[phase+'_'+key] = float(np.max(abs(np.asarray(actual[key][i])-oracle)/abs(oracle)))
            maximum = max(errors.values())
            records.append(dict(reference_half_height=height,beta_s=beta,maximum_relative_defect=maximum,errors=errors))
    paths = [Path(__file__), Path(__file__).with_name('conditioned_compliant_flow_profiles.py'),
             E/(analytic_name+'.json'), Path(analytic.__file__)]
    passed = max(r['maximum_relative_defect'] for r in records)<2e-12
    out.write_text(json.dumps(dict(scope=__doc__,passed=passed,relative_gate=2e-12,precision_digits=90,
                                  thin_cell_records=records,physical_propagation_verified=False,
                                  bindings={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),indent=2)+'\n')
    print(out,passed,max(r['maximum_relative_defect'] for r in records),flush=True)
    assert passed


if __name__ == '__main__':
    main()
