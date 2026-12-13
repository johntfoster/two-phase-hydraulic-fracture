"""Affine-deformation, EG-enrichment and quadratic-shear reconstruction controls."""
from pathlib import Path
import argparse
import hashlib
import json

import numpy as np

from model import Data
from measure_intrinsic_flow_profiles import reconstruct
from wilson_landis.verify_opening_geometry import SQUARE


def main():
    parser = argparse.ArgumentParser(description=__doc__); parser.add_argument('--name', required=True); args = parser.parse_args()
    output = Path('validation/evidence/reference-model')/(args.name+'.json'); assert not output.exists()
    X = SQUARE.copy(); stretch = np.diag([1.1, 1.2]); u = X@(stretch-np.eye(2)).T
    dt = .07; solid_velocity = np.array([.07, -.03]); old = u-dt*solid_velocity
    local = np.array([.17, .31]); pw = .05+.1*X[:, 0]; pc = .13
    material = dict(degradation_shape=1.01, gas_viscosity=.05, water_viscosity=.2)
    data = Data(G=np.array([.3, 0.]), K=np.array([.6, 0.]), Ks=np.array([3., 1.]), phi0=np.array([.8, 0.]),
        rho0=np.array([1., 1., 2., 3.]), fluid_bulk=np.array([1., 10.]), Gc=np.array([.0025, 0.]),
        ell=np.array([.5, 1.]), shape=np.array([1.01, 1.01]), capillary_offset=0., capillary_curvature=.2)
    records = []
    for phases, sg, enrichment in [(['w'], 0., 0.), (['g', 'w'], .2, .1)]:
        amplitudes = dict(g=.4, w=.8)
        velocities = {phase: np.column_stack([amplitudes[phase]*(1-X[:, 1]**2), np.zeros(len(X))]) for phase in phases}
        result = reconstruct(X, u, old, np.ones(len(X)), pw, np.full(len(X), sg), velocities, pc, enrichment, local, dt, material, data, phases)
        pore = 1-.8/np.linalg.det(stretch); S = sg+enrichment; expected = {}
        for i, phase in enumerate(phases):
            f = 0 if phase == 'g' else 1; fraction = pore*(S if phase == 'g' else 1-S)
            velocity = np.array([amplitudes[phase]*(1-local[1]**2), 0.])
            gradient = -2*amplitudes[phase]*local[1]/stretch[1, 1]
            pressure = .05+.1*local[0]+pc+(data.capillary_curvature*S if phase == 'g' else 0.)
            expected[phase] = dict(phi=fraction, q=fraction*(velocity-solid_velocity),
                rho=data.rho0[f+2]*(1+pressure/data.fluid_bulk[f]),
                physical_shear_heating=fraction*material['gas_viscosity' if phase == 'g' else 'water_viscosity']*gradient**2,
                intrinsic_velocity_normal_gradient=gradient, relative_velocity_normal_gradient=gradient,
                pressure=pressure, pressure_gradient=.1/stretch[0, 0])
        errors = [float(np.max(abs(np.asarray(result['vs'])-solid_velocity)))]
        for i, phase in enumerate(phases):
            errors += [float(np.max(abs(np.asarray(result[key][i])-value))) for key, value in expected[phase].items()]
        maximum = max(errors); assert maximum < 1e-12
        records.append(dict(phases=phases, maximum_absolute_defect=maximum, pressure_enrichment=pc, saturation_enrichment=enrichment))
    paths = [Path(__file__), Path(__file__).with_name('measure_intrinsic_flow_profiles.py'), Path(__file__).with_name('model.py'),
        Path(__file__).with_name('transverse_mesh.py'), Path(__file__).parent/'wilson_landis/verify_opening_geometry.py', Path(__file__).parent/'wilson_landis/circular_mesh.py']
    output.write_text(json.dumps(dict(passed=True, scope=__doc__, gate=1e-12, controls=records,
        physical_viscosity_propagation_verified=False, bindings={str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}), indent=2)+'\n'); print(output)


if __name__ == '__main__':
    main()
