"""Show the measured pore-volume violations in the Figure 5 fields."""
from pathlib import Path
import hashlib
import json
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from netCDF4 import Dataset, chartostring
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from model import Data
from verify_fracture_transport import shapes
from diagnose_pressurized_admissibility import reconstruct


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    root = Path('validation/evidence/reference-model')
    comparison = root/'figure-05-additional-length-comparison-labeled.json'
    runs = json.loads(comparison.read_text())
    bindings = {str(comparison): digest(comparison)}
    fig, axes = plt.subplots(1, 2, figsize=(11, 5), layout='constrained')
    records = []
    for record in runs['cases']:
        frames = {}
        for source in record['trajectory_receipt_sha256']:
            checkfile = root/(Path(source).stem+'-mechanical-admissibility-all-states.json')
            check = json.loads(checkfile.read_text())
            assert check['all_saved_accepted_states_included']
            bindings[str(checkfile)] = digest(checkfile)
            for frame in check['history']:
                frames[round(frame['time'], 12)] = frame
        history = [frames[t] for t in sorted(frames)]
        t = np.array([h['time'] for h in history])
        corner = np.array([h['minimum_pore_by_entity']['corner']['pore_fraction'] for h in history])
        volume = np.array([h['minimum_pore_by_entity']['volume']['pore_fraction'] for h in history])
        p = record['parameters']
        label = f'$a/\\ell_0={p["half_length"]:g}$, $h/\\ell_0={p["spacing"]:g}$'
        line, = axes[0].plot(t, corner, label=label+': corners')
        axes[0].plot(t, volume, '--', color=line.get_color(), label=label+': volume Gauss')
        peak = record['peak_sample_time']
        axes[0].plot(peak, np.interp(peak, t, corner), 'x', ms=7, color=line.get_color())
        records.append(dict(case=record['case'], minimum_corner_pore=float(corner.min()),
                            minimum_volume_Gauss_pore=float(volume.min()),
                            first_negative_corner_time=float(t[np.flatnonzero(corner<=0)[0]]),
                            reported_peak_time=peak))
    axes[0].axhline(0, color='k', lw=.8)
    axes[0].set(xlabel='Normalized opening-control loading time', ylabel='Minimum water volume fraction',
                title='Figure 5 diagnostic: saved-state pore volumes')
    axes[0].plot([], [], 'kx', label='Reported pressure peaks')
    axes[0].legend(fontsize=7)

    case = 'figure5-caption-corrected-a10-h0p1-line-basic-postpeak'
    receipt = root/(case+'.json')
    checkfile = root/(case+'-mechanical-admissibility-all-states.json')
    run, check = json.loads(receipt.read_text()), json.loads(checkfile.read_text())
    frame = min(check['history'], key=lambda h: h['minimum_pore_by_entity']['corner']['pore_fraction'])
    worst = frame['minimum_pore_by_entity']['corner']
    exodus = Path('build/reference-model/wilson-landis')/(case+'.e')
    with Dataset(exodus) as mesh:
        names = list(chartostring(mesh['name_nod_var'][:]))
        element = int(np.flatnonzero(np.asarray(mesh['elem_num_map'][:])-1 == worst['element_global_id'])[0])
        conn = np.asarray(mesh['connect1'][element])-1
        xy = np.stack([np.asarray(mesh['coordx'][:]), np.asarray(mesh['coordy'][:])], axis=-1)[conn]
        nod = {n: np.asarray(mesh[f'vals_nod_var{names.index(n)+1}'][frame['frame']])[conn]
               for n in ('ux', 'uy', 'd', 'p')}
    p = run['parameters']
    phi0 = p['calibration_solid_fraction']
    data = Data(G=np.array([p['G'], 0.]), K=np.array([p['K'], 0.]), Ks=np.array([p['K_s'], 1.]),
        phi0=np.array([phi0, 0.]), rho0=np.ones(4), fluid_bulk=np.zeros(2),
        Gc=np.array([p['Gc_reference']/phi0, 0.]), ell=np.repeat(p['ell_s'], 2),
        shape=np.repeat(1.01, 2), capillary_offset=0, capillary_curvature=0)
    widths = np.ptp(xy[:4], axis=0)
    u = np.stack([nod['ux'], nod['uy']], axis=-1)

    def fraction(x, normalized_y):
        _, g2, q1, g1 = shapes(x, 2*normalized_y-1, 2.)
        F = np.eye(2)+u.T@(g2*2/widths)
        gradient = nod['d'][:4]@(g1*2/widths)
        _, pore, _ = reconstruct(F[None], np.array([q1@nod['d'][:4]]), gradient[None], np.array([q1@nod['p'][:4]]), data)
        return float(pore[0])

    y = np.linspace(.7, 1, 601)
    x_gauss = np.polynomial.legendre.leggauss(3)[0][0]
    for x, label in [(-1., 'Symmetry edge, including upper corner'),
                     (x_gauss, 'Nearest volume Gauss column')]:
        axes[1].plot(y, [fraction(x, s) for s in y], label=label)
    top_gauss = (1+np.polynomial.legendre.leggauss(3)[0][-1])/2
    axes[1].plot(top_gauss, fraction(x_gauss, top_gauss), 'ko', label='Highest volume Gauss sample')
    axes[1].plot(1, fraction(x_gauss, 1), 'ks', label='Face Gauss sample')
    axes[1].axhline(0, color='k', lw=.8)
    axes[1].set(xlabel='Normalized height within the worst seed-adjacent cell',
                ylabel='Water volume fraction', title='Figure 5 diagnostic: Q2 compression near an edge')
    axes[1].legend(fontsize=7)
    for ax in axes:
        ax.grid(alpha=.2)
    fig.suptitle('Figure 5 pressure peaks occur after sampled pore admissibility has failed')
    fig.supxlabel('Same saved finite-model fields; no phase-fraction floor or corrected solution. Left: every saved accepted time, including the restart chain.\nRight: a=10, h=0.1, loading time0.6; scalar mineral roots agree with independent Brent roots. Boundary-inclusive quadrature control is running.', fontsize=8)
    artifact = Path('build/reference-model/wilson-landis/figure-05-admissibility-diagnostic-labeled.pdf')
    fig.savefig(artifact)
    plt.close(fig)
    for path in (receipt, checkfile, exodus, Path(__file__), Path(__file__).with_name('diagnose_pressurized_admissibility.py')):
        bindings[str(path)] = digest(path)
    result = dict(scope='Measured failure of sampled physical pore admissibility in historical Figure5 trajectories; no corrected peak or source reproduction claim',
                  cases=records, source_sha256=bindings, artifact=str(artifact), artifact_sha256=digest(artifact),
                  driver_sha256=digest(__file__))
    (root/'figure-05-admissibility-diagnostic-labeled.json').write_text(json.dumps(result, indent=2)+'\n')


if __name__ == '__main__':
    main()
