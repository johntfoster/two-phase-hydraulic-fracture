"""Finite-grain spatial reference, separate phase ledgers and closed-core work.

Use the same mass/work thresholds as the earlier capillary matrix checks.
Compare absolute water pressure, including its inventory-determined mean.
"""
from pathlib import Path
import argparse
import hashlib
import json
import os
os.environ['OPENBLAS_NUM_THREADS'] = '1'
os.environ['OMP_NUM_THREADS'] = '1'
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.special import lambertw
from verify_core_flood import read
from finite_grain_capillary_reference import CURVATURE, PHI_S0, K, KS, C


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case'); parser.add_argument('--reference', required=True)
    parser.add_argument('--name', required=True); args = parser.parse_args()
    E = Path('validation/evidence/reference-model'); output = E/(args.name+'.json')
    assert not output.exists()
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    receipt = E/(args.case+'.json'); run = json.loads(receipt.read_text())
    assert run['exit_code'] == 0 and run['all_ranks_library_verified']
    assert run['parameters']['finite_grain_closed_core']
    assert run['parameters']['K_s'] == KS and run['parameters']['beta_s'] == 1/KS
    reference_path = E/(args.reference+'.json'); reference = json.loads(reference_path.read_text())
    assert reference['passed'] and reference['K_s'] == KS
    for record in [run, reference]:
        for p, h in record['bindings'].items(): assert sha(p) == h, p
    reference_artifact = Path(reference['artifact']); assert sha(reference_artifact) == reference['artifact_sha256']
    base = Path('build/reference-model')/args.case; times, edges, state, rows = read(base)
    h = np.diff(edges, axis=1).ravel(); xi, w = np.polynomial.legendre.leggauss(8)
    weights = h[:, None]*w[None, :]/2
    x = edges[:, 0, None]+h[:, None]*(xi+1)/2
    L = np.column_stack(((1-xi)/2, (1+xi)/2))
    N = np.column_stack((xi*(xi-1)/2, 1-xi*xi, xi*(xi+1)/2))
    S = np.einsum('qj,tcj->tcq', L, state['S'][:, :, [0, -1]])
    P = np.einsum('qj,tcj->tcq', L, state['P'][:, :, [0, -1]])
    qg = np.einsum('qj,tcj->tcq', N, state['qg'])
    qw = np.einsum('qj,tcj->tcq', N, state['qw'])
    with np.load(reference_artifact) as f:
        assert abs(times[-1]-f['times'][-1]) < 1e-12
        cells = int(f['cells']); centers = (np.arange(cells)+.5)/cells
        expected = {key: CubicSpline(centers if key in ['S', 'pw'] else np.linspace(0, 1, cells+1), f[key][:, -1])(x)
                    for key in ['S', 'pw', 'qg', 'qw']}
    errors = dict(saturation_L1=float(np.sum(weights*abs(S[-1]-expected['S']))),
                  absolute_water_pressure_L2=float(np.sqrt(np.sum(weights*(P[-1]-expected['pw'])**2))),
                  gas_flux_L2=float(np.sqrt(np.sum(weights*(qg[-1]-expected['qg'])**2))),
                  water_flux_L2=float(np.sqrt(np.sum(weights*(qw[-1]-expected['qw'])**2))),
                  mean_water_pressure_error=float(abs(np.sum(weights*(P[-1]-expected['pw'])))))
    defects = {}
    for phase, kind in [('g', 'gas'), ('w', 'water')]:
        mass = state['mg' if phase == 'g' else 'mw']*h
        pressure = state['P']+CURVATURE*state['S'] if phase == 'g' else state['P']
        q = state['q'+phase][1:]
        jump = pressure[1:, :-1, -1]-pressure[1:, 1:, 0]
        numerical = .5*(q[:, :-1, -1]+q[:, 1:, 0])+4/np.minimum(h[:-1], h[1:])*jump
        assert np.max(abs(state['nu'])) < 1e-14, 'This constant-mobility control requires zero frozen EV.'
        face = np.column_stack((np.zeros(len(times)-1), numerical, np.zeros(len(times)-1)))
        local = np.diff(mass, axis=0)/np.diff(times)[:, None]+np.diff(face, axis=1)
        defects[kind] = dict(global_mass=float(np.max(abs(mass.sum(axis=1)-mass[0].sum()))),
                             elemental_rate=float(np.max(abs(local))),
                             constitutive_cell_to_global=float(np.max(abs(mass.sum(axis=1)-rows['mass_'+kind]))),
                             boundary_flux=float(max(np.max(abs(q[:, 0, 0])), np.max(abs(q[:, -1, -1])))))
    pE = P+CURVATURE*S*S/2; z = -lambertw(C*pE/PHI_S0).real; r = np.exp(z)
    phi = 1-PHI_S0*r
    delta_phi = -PHI_S0*r[:-1]*np.expm1(np.diff(z, axis=0))
    force = pE*r
    delta_grain = .5*C*np.diff(force, axis=0)*(force[1:]+force[:-1])
    grain = np.sum(weights[None, :, :]*(pE[1:]*delta_phi-delta_grain), axis=(1, 2))
    capillary = np.sum(weights[None, :, :]*(.5*CURVATURE*phi[:-1]*np.diff(S, axis=0)**2), axis=(1, 2))
    bulk = np.sum(weights[None, :, :]*(qg*qg+qw*qw), axis=(1, 2))[1:]
    pg = state['P']+CURVATURE*state['S']; p = state['P']
    facet = np.sum(4/np.minimum(h[:-1], h[1:])*((pg[:, :-1, -1]-pg[:, 1:, 0])**2+(p[:, :-1, -1]-p[:, 1:, 0])**2), axis=1)[1:]
    rate = np.diff(rows['stored_energy'])/np.diff(times)
    scale = np.maximum(np.maximum(abs(rate), bulk+facet), 1e-20)
    relative_work = float(np.max(abs(rate+(capillary+grain)/np.diff(times)+bulk+facet)/scale))
    bound = float(max(0., -np.min(state['S']), np.max(state['S'])-1))
    ledgers = all(d['global_mass'] < 1e-9 and d['elemental_rate'] < 5e-8 and
                  d['constitutive_cell_to_global'] < 1e-12 and d['boundary_flux'] < 1e-12 for d in defects.values())
    passed = bool(ledgers and bound == 0 and errors['saturation_L1'] < .01 and
                  errors['absolute_water_pressure_L2'] < .002 and errors['mean_water_pressure_error'] < 1e-4 and
                  max(errors['gas_flux_L2'], errors['water_flux_L2']) < .002 and relative_work < 2e-6)
    paths = [Path(__file__), receipt, reference_path, reference_artifact, base.with_suffix('.e'),
             base.with_suffix('.csv'), Path(__file__).with_name('finite_grain_capillary_reference.py'),
             Path(__file__).with_name('verify_core_flood.py')]
    report = dict(scope=__doc__, case=args.case, passed=passed, cells=len(h), steps=len(times)-1,
                  errors_at_final_time=errors, phase_mass_defects=defects,
                  raw_saturation_bounds=[float(state['S'].min()), float(state['S'].max())],
                  minimum_sampled_pore_fraction=float(phi.min()),
                  initial_final_mean_water_pressure=np.sum(weights[None, :, :]*P, axis=(1, 2))[[0, -1]].tolist(),
                  maximum_relative_full_work_defect=relative_work,
                  maximum_relative_grain_remainder_correction=float(np.max(abs(grain/np.diff(times))/scale)),
                  time_mesh_convergence_verified=False, fracture_or_opening_resolution_verified=False,
                  bindings={str(p): sha(p) for p in paths})
    output.write_text(json.dumps(report, indent=2)+'\n'); print(output, passed, errors, defects, relative_work, flush=True)
    assert passed, 'Preserve failed finite-grain capillary comparison or ledgers.'


if __name__ == '__main__':
    main()
