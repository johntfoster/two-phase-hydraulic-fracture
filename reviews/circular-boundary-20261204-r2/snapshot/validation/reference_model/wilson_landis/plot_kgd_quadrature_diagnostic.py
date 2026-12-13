"""Label the measured seed-cell admissibility and integration discrepancy."""
from pathlib import Path
import hashlib
import json
import sys

import numpy as np
from netCDF4 import Dataset, chartostring
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from verify_fracture_transport import shapes


def main():
    name = 'kgd-viscosity-corner-R40-h0p2-mpi4-t0p1'
    root = Path('validation/evidence/reference-model')
    runfile, checkfile = root/(name+'.json'), root/(name+'-seed-quadrature.json')
    run, check = json.loads(runfile.read_text()), json.loads(checkfile.read_text())
    controls = []
    control_files = []
    for count in (3, 6):
        file = root/(f'kgd-printed-viscosity-corner-R40-h0p2-q{count}-mpi4-preflight-admissibility-all-states.json')
        data = json.loads(file.read_text())
        assert data['all_accepted_states_included']
        controls.append(dict(points_per_axis=count, final_time=data['final_time'],
                             execution_exit_code=data['execution_exit_code'],
                             minimum_pore_fraction=min(v['pore_fraction'] for h in data['history'] for v in h['minimum_pore_by_entity'].values())))
        control_files.append(file)
    lobatto_file = root/'kgd-printed-viscosity-corner-R40-h0p2-lobatto7-mpi4-preflight-admissibility-all-states.json'
    lobatto = json.loads(lobatto_file.read_text())
    assert lobatto['all_accepted_states_included'] and lobatto['execution_exit_code'] == 1
    bt_file = root/'kgd-printed-viscosity-corner-R40-h0p2-lobatto7-mpi4-bt-preflight-admissibility-all-states.json'
    bt = json.loads(bt_file.read_text())
    assert bt['all_accepted_states_included'] and bt['execution_exit_code'] == 1
    path = Path('build/reference-model/wilson-landis')/(name+'.e')
    assert check['sha256'][str(path)] == hashlib.sha256(path.read_bytes()).hexdigest()
    with Dataset(path) as mesh:
        names = list(chartostring(mesh['name_nod_var'][:]))
        ids = np.asarray(mesh['elem_num_map'][:])-1
        e = int(np.flatnonzero(ids == check['element_global_id'])[0])
        conn = np.asarray(mesh['connect1'][e])-1
        xy = np.array([mesh['coordx'][:], mesh['coordy'][:]]).T[conn]
        u = np.stack([np.asarray(mesh[f'vals_nod_var{names.index(v)+1}'][-1])[conn] for v in ('ux', 'uy')], axis=-1)
    widths = xy[:4].max(axis=0)-xy[:4].min(axis=0)
    fig, axes = plt.subplots(1, 2, figsize=(11, 5), layout='constrained')
    eta = np.linspace(.75, 1, 601)
    profiles = []
    def fraction(xi, value):
        _, g2, _, _ = shapes(xi, 2*value-1, 2.)
        F = np.eye(2)+u.T@(g2*2/widths)
        return 1-run['parameters']['reference_solid_fraction']/np.linalg.det(F)
    xi = np.polynomial.legendre.leggauss(3)[0][0]
    for position, label in [(xi, 'Slice through the nearest volume Gauss column'), (-1., 'Symmetry edge, including upper corner')]:
        pore = [fraction(position, value) for value in eta]
        axes[0].plot(eta, pore, label=label)
        profiles.append(dict(reference_xi=float(position), normalized_y=eta.tolist(), water_fraction=pore))
    top = (np.polynomial.legendre.leggauss(3)[0][-1]+1)/2
    axes[0].plot(top, fraction(xi, top), 'ko', label='Highest 3-point volume sample')
    axes[0].plot(1, fraction(xi, 1), 'ks', ms=5, label='Face Gauss sample')
    axes[0].axhline(0, color='.4', ls='--', lw=1)
    axes[0].set(xlabel='$X_2/b$ in the first seed cell', ylabel='Water phase volume fraction',
                title='Figure 6 diagnostic: upper seed layer', ylim=(-.001, .025), xlim=(.75, 1))
    axes[0].legend(fontsize=7)
    count = [r['points_per_axis'] for r in check['records']]
    energy = [r['mean_retained_compression_energy']/run['parameters']['Eprime'] for r in check['records']]
    axes[1].semilogy(count, energy, '.-', label='Same saved field, independent finite-energy integral')
    axes[1].plot(count[0], energy[0], 'ro', label='Rule used by the failed trajectory')
    axes[1].set(xlabel='Gauss points per direction', ylabel="Mean retained compression energy / $E'$",
                title='Figure 6 diagnostic: quadrature sensitivity', xticks=count)
    axes[1].legend(fontsize=7)
    for ax in axes:
        ax.grid(alpha=.2)
    fig.suptitle('KGD seed-cell diagnostic at $V/\\ell_0^2=0.05684375$: Q2 deformation')
    fig.supxlabel('Legacy h=0.2, seed half-width b=0.1; accepted prefix: cell mass audit passes, but sampled corner porosity is negative.\nThe elastic integral diagnoses the same partly inadmissible field; it is not a new valid solution.\nGauss controls have negative corners. Both Lobatto line searches stop early with positive accepted samples; no repaired solution is claimed.', fontsize=8)
    artifact = Path('build/reference-model/wilson-landis/figure-06-kgd-quadrature-diagnostic-labeled.pdf')
    fig.savefig(artifact)
    plt.close(fig)
    result = dict(scope='Measured local admissibility and quadrature discrepancy; no corrected trajectory or source agreement claim',
        case=name, profiles=profiles, quadrature=check['records'], all_state_gauss_controls=controls,
        lobatto_basic_control=dict(final_time=lobatto['final_time'], execution_exit_code=lobatto['execution_exit_code'],
                                  minimum_pore_fraction=min(v['pore_fraction'] for h in lobatto['history'] for v in h['minimum_pore_by_entity'].values())),
        lobatto_backtracking_control=dict(final_time=bt['final_time'], execution_exit_code=bt['execution_exit_code'],
                                  minimum_pore_fraction=min(v['pore_fraction'] for h in bt['history'] for v in h['minimum_pore_by_entity'].values())),
        source_sha256={str(f):hashlib.sha256(f.read_bytes()).hexdigest() for f in (runfile, checkfile, path, *control_files, lobatto_file, bt_file)},
        artifact=str(artifact), artifact_sha256=hashlib.sha256(artifact.read_bytes()).hexdigest(),
        driver_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (root/'figure-06-kgd-quadrature-diagnostic-labeled.json').write_text(json.dumps(result, indent=2)+'\n')


if __name__ == '__main__':
    main()
