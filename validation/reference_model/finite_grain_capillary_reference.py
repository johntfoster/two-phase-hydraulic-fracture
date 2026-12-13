"""Independent conservative 1D capillary diffusion with finite grain compliance.

Trace: ct-mineral-pressure-residual, ct-current-mass and ct-capillary-chain.
At F=I and zero damage, C=(phi_s0-K/K_s)/K_s and z=log(r) satisfy
z=-W(C*p_E/phi_s0). Write phi=1-phi_s0*r and m=phi*S. The grain
energy is phi_s0**2*z**2/(2*C), and gamma(S)=curvature*S**2/2.
Chemical derivatives with respect to (m_g,m_w) give p_g and p_w.
Both Darcy mobilities are one; no-flow ends close both phase ledgers.
This is an independent spatial/temporal reference, not a MOOSE replacement.
"""
from pathlib import Path
import argparse
import hashlib
import json
import os
os.environ['OPENBLAS_NUM_THREADS'] = '1'
os.environ['OMP_NUM_THREADS'] = '1'
import numpy as np
from scipy.integrate import solve_ivp
from scipy.sparse import diags, bmat
from scipy.special import lambertw

PHI_S0 = .75
K = 1.5
KS = 25.
CURVATURE = .2
C = (PHI_S0-K/KS)/KS


def state(phi, gas_volume):
    S = gas_volume/phi
    assert np.all((phi > 0) & (phi < 1)) and np.all((S > 0) & (S < 1))
    z = np.log((1-phi)/PHI_S0)
    pE = -PHI_S0*z/(C*np.exp(z))
    pw = pE-CURVATURE*S*S/2
    pg = pw+CURVATURE*S
    energy = PHI_S0**2*z*z/(2*C)+CURVATURE*gas_volume*gas_volume/(2*phi)
    return dict(S=S, pw=pw, pg=pg, energy=energy)


def initial(cells):
    x = (np.arange(cells)+.5)/cells
    S = .5+.1*np.cos(np.pi*x)
    pw = -.01*np.cos(np.pi*x)
    pE = pw+CURVATURE*S*S/2
    z = -lambertw(C*pE/PHI_S0).real
    phi = 1-PHI_S0*np.exp(z)
    return np.r_[phi, phi*S]


def solve(cells, times):
    h = 1/cells
    diagonal = np.full(cells, -2.); diagonal[[0, -1]] = -1
    laplace = diags([np.ones(cells-1), diagonal, np.ones(cells-1)], [-1, 0, 1], format='csr')/h**2
    def rhs(t, y):
        v = state(*y.reshape(2, cells))
        return np.r_[laplace@(v['pw']+v['pg']), laplace@v['pg']]
    pattern = laplace.astype(bool)
    result = solve_ivp(rhs, (float(times[0]), float(times[-1])), initial(cells),
                       method='BDF', t_eval=times, rtol=1e-10, atol=1e-12,
                       jac_sparsity=bmat([[pattern, pattern], [pattern, pattern]], format='csr'))
    assert result.success and np.array_equal(result.t, times), result.message
    phi, gas = result.y.reshape(2, cells, len(times))
    v = state(phi, gas)
    qg = np.zeros((cells+1, len(times))); qw = np.zeros_like(qg)
    qg[1:-1] = -np.diff(v['pg'], axis=0)/h
    qw[1:-1] = -np.diff(v['pw'], axis=0)/h
    work = []
    for k, time in enumerate(times):
        rates = rhs(time, result.y[:, k]).reshape(2, cells)
        chemical_power = h*np.sum(v['pw'][:, k]*rates[0]+CURVATURE*v['S'][:, k]*rates[1])
        dissipation = h*np.sum(qg[:, k]**2+qw[:, k]**2)
        work.append(float(abs(chemical_power+dissipation)/max(dissipation, 1e-20)))
    return dict(phi=phi, gas_volume=gas, **v, qg=qg, qw=qw,
                phase_mass_defect=float(max(np.max(abs(gas.mean(axis=0)-gas[:, 0].mean())),
                                           np.max(abs((phi-gas).mean(axis=0)-(phi[:, 0]-gas[:, 0]).mean())))),
                maximum_relative_semidiscrete_work_defect=max(work),
                function_evaluations=result.nfev, factorizations=result.nlu)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name', required=True)
    parser.add_argument('--cells', nargs=3, type=int, default=[128, 256, 512])
    args = parser.parse_args()
    assert args.cells[1] == 2*args.cells[0] and args.cells[2] == 2*args.cells[1]
    output = Path('validation/evidence/reference-model')/(args.name+'.json')
    artifact = Path('build/reference-model')/(args.name+'.npz')
    assert not output.exists() and not artifact.exists()
    times = np.linspace(0, .2, 21)
    solutions = [solve(n, times) for n in args.cells]
    differences = []
    for n, coarse, fine in zip(args.cells, solutions, solutions[1:]):
        restricted_phi = fine['phi'][:, -1].reshape(n, 2).mean(axis=1)
        restricted_gas = fine['gas_volume'][:, -1].reshape(n, 2).mean(axis=1)
        restricted = state(restricted_phi, restricted_gas)
        row = dict(coarse_cells=n,
                   saturation_L1=float(np.mean(abs(coarse['S'][:, -1]-restricted['S']))),
                   pressure_L2=float(np.sqrt(np.mean((coarse['pw'][:, -1]-restricted['pw'])**2))),
                   gas_flux_L2=float(np.sqrt(np.mean((coarse['qg'][:, -1]-fine['qg'][::2, -1])**2))),
                   water_flux_L2=float(np.sqrt(np.mean((coarse['qw'][:, -1]-fine['qw'][::2, -1])**2))))
        differences.append(row)
    finest = solutions[-1]
    np.savez_compressed(artifact, cells=args.cells[-1], times=times,
                        **{key: finest[key] for key in ['phi', 'gas_volume', 'S', 'pw', 'pg', 'qg', 'qw', 'energy']})
    checks = [dict(cells=n, phase_mass_defect=s['phase_mass_defect'],
                   maximum_relative_semidiscrete_work_defect=s['maximum_relative_semidiscrete_work_defect'],
                   saturation_bounds=[float(s['S'].min()), float(s['S'].max())],
                   pore_bounds=[float(s['phi'].min()), float(s['phi'].max())],
                   initial_final_mean_water_pressure=s['pw'].mean(axis=0)[[0, -1]].tolist(),
                   function_evaluations=s['function_evaluations'], factorizations=s['factorizations'])
              for n, s in zip(args.cells, solutions)]
    passed = (all(r['phase_mass_defect'] < 1e-11 and r['maximum_relative_semidiscrete_work_defect'] < 1e-8 for r in checks)
              and differences[-1]['saturation_L1'] < 1e-6 and differences[-1]['pressure_L2'] < 1e-7
              and max(differences[-1]['gas_flux_L2'], differences[-1]['water_flux_L2']) < 5e-6
              and all(differences[1][k] < differences[0][k] for k in ['saturation_L1', 'pressure_L2', 'gas_flux_L2', 'water_flux_L2']))
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    report = dict(scope=__doc__, passed=bool(passed), grain_compliance=1/KS, K_s=KS, C=C,
                  time_integrator='Independent sparse BDF; rtol1e-10, atol1e-12',
                  checks=checks, adjacent_spatial_differences=differences,
                  artifact=str(artifact), artifact_sha256=sha(artifact),
                  MOOSE_comparison_verified=False, fracture_or_opening_resolution_verified=False,
                  bindings={str(Path(__file__)): sha(__file__)})
    output.write_text(json.dumps(report, indent=2)+'\n'); print(output, passed, checks, differences, flush=True)
    assert passed, 'Preserve failed reference verification.'


if __name__ == '__main__':
    main()
