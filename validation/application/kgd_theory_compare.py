"""Compare theory-closure KGD runs with the self-similar KGD solution.

Reads the quarter-domain Exodus output of kgd_theory_closure.py runs and
extracts, at every saved state:
  V      injected volume Q t (hat units, Q = 1),
  p      inlet pressure (continuous + cell enrichment at the source), / eta,
  l      crack half-length: largest x on y = 0 with damage >= threshold,
  w0     centre full opening 2 u_y(0, y*) / eta at the probe height y*.
The reference is kgd_similarity.solve at the run's K_m, with the
closed-form K-vertex and the zero-toughness M-vertex for orientation.
"""
import argparse
import json
from pathlib import Path

import numpy as np
from netCDF4 import Dataset, chartostring
import sys
import matplotlib.pyplot as plt

import kgd_similarity as ks

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / '.agent/shared/tools/figures'))
import texfig  # noqa: E402


def load(case):
    path = ROOT / 'build/reference-model/wilson-landis' / (case + '.e')
    with Dataset(path) as f:
        X = np.asarray(f['coordx'][:]); Y = np.asarray(f['coordy'][:])
        names = list(chartostring(f['name_nod_var'][:]))
        nod = {n: np.asarray(f[f'vals_nod_var{names.index(n) + 1}'][:]) for n in ('ux', 'uy', 'd', 'pw') if n in names}
        en = list(chartostring(f['name_elem_var'][:]))
        conn = np.asarray(f['connect1'][:], dtype=int) - 1
        pc = np.asarray(f[f'vals_elem_var{en.index("pressure_cell") + 1}eb1'][:]) if 'pressure_cell' in en else None
        t = np.asarray(f['time_whole'][:])
    # A recovered run rewrites the Exodus frames in place, so frames left by an
    # abandoned longer attempt can survive past the current end.  The CSV is
    # rewritten on recovery; keep only frames up to its final time.
    csv = path.with_suffix('.csv')
    if csv.exists():
        t_end = np.genfromtxt(csv, delimiter=',', names=True)['time'][-1]
        n = int(np.searchsorted(t, t_end * (1 + 1e-12), side='right'))
        t = t[:n]; nod = {k: v[:n] for k, v in nod.items()}
        pc = pc[:n] if pc is not None else None
    return dict(X=X, Y=Y, nod=nod, conn=conn, pc=pc, t=t)


def observables(r, eta, threshold=0.5, probes=(2.0, 4.0)):
    X, Y, nod = r['X'], r['Y'], r['nod']
    axis = np.where(abs(Y) < 1e-9)[0]; axis = axis[np.argsort(X[axis])]
    src = int(np.argmin(X ** 2 + Y ** 2))
    # Element containing the source corner, for the enrichment.
    e_src = int(np.where((r['conn'] == src).any(axis=1))[0][0])
    out = dict(V=[], p=[], l=[], w0={y: [] for y in probes})
    for k, t in enumerate(r['t']):
        out['V'].append(t * eta ** 3)
        pe = r['pc'][k, e_src] if r['pc'] is not None else 0.
        out['p'].append((nod['pw'][k, src] + pe) / eta)
        d = nod['d'][k, axis]; x = X[axis]
        above = np.where(d >= threshold)[0]
        if len(above) == 0:
            out['l'].append(0.)
        else:
            i = above[-1]
            if i + 1 < len(x):
                out['l'].append(x[i] + (d[i] - threshold) / (d[i] - d[i + 1]) * (x[i + 1] - x[i]))
            else:
                out['l'].append(x[i])
        for y in probes:
            j = int(np.argmin(X ** 2 + (Y - y) ** 2))
            out['w0'][y].append(2 * nod['uy'][k, j] / eta)
    return {k: (np.asarray(v) if not isinstance(v, dict) else {y: np.asarray(w) for y, w in v.items()})
            for k, v in out.items()}


def profile(r, k, eta, y):
    X, Y = r['X'], r['Y']
    row = np.where(abs(Y - y) < 1e-6)[0]
    row = row[np.argsort(X[row])]
    return X[row], 2 * r['nod']['uy'][k, row] / eta


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--toughness', default='KGD-theory-toughness-lowstore-r2')
    p.add_argument('--viscosity', default='KGD-theory-viscosity-lowstore-aperture-r2')
    p.add_argument('--eta', type=float, default=.01)
    p.add_argument('--M', type=int, default=24)
    p.add_argument('--out', default='build/application/KGD-theory-comparison')
    a = p.parse_args()
    G, K, Gc = .375, .625, 9.375e-7
    E = 9 * K * G / (3 * K + G); nu = (3 * K - 2 * G) / (2 * (3 * K + G)); Ep = E / (1 - nu ** 2)
    KIc = np.sqrt(Gc * Ep); Kp = 4 * np.sqrt(2 / np.pi) * KIc; sigma0 = np.sqrt(Ep * Gc)
    mus = dict(toughness=7.745966692414834e-19, viscosity=7.745966692414834e-12)
    wl = ROOT / 'references/data/wilson-landis-published-curves'
    texfig.setup(font_size=8)
    fig, ax = texfig.figure(width=1.0, aspect=0.66, nrows=2, ncols=3)
    record = dict(sigma0=sigma0, Eprime=Ep, KIc=KIc, cases={})
    for row, (regime, case) in enumerate((('toughness', a.toughness), ('viscosity', a.viscosity))):
        mup = 12 * mus[regime]; Km = Kp / (Ep ** 3 * mup) ** .25
        s = ks.solve(Kp, mup, Eprime=Ep, M=a.M)
        kv = ks.kvertex(KIc, Eprime=Ep); mv = ks.solve(0., mup, Eprime=Ep, M=12)
        Vr = np.geomspace(1e-2, 4, 200)
        ref = ks.history(s, Vr)
        rec = dict(case=case, Km=Km, similarity=dict(c=s['c'], W0=float(s['W'](0.)[0]), P0=float(s['P'](0.)[0])))
        try:
            r = load(case)
            o = observables(r, a.eta)
        except Exception as exc:  # run not started
            print(regime, 'no output yet:', exc); o = None
        lab = dict(toughness='toughness', viscosity='viscosity')[regime]
        ax[row, 0].plot(Vr, ref['pressure'] / sigma0, 'k-', lw=1.2, label=rf'self-similar, $K_m={Km:.3g}$')
        ax[row, 1].plot(Vr, ref['length'], 'k-', lw=1.2)
        ax[row, 2].plot(Vr, ref['opening'], 'k-', lw=1.2)
        if regime == 'viscosity':
            ax[row, 1].plot(Vr, mv['c'] * Vr ** (2 / 3), 'k:', lw=1, label='M-vertex')
            ax[row, 1].plot(Vr, kv['c'] * Vr ** (2 / 3), 'k-.', lw=.8, label='K-vertex')
        for key, col in (('pressure', 0), ('length', 1), ('opening', 2)):
            f = wl / f'fig6-{regime}-{key}-8.csv'
            if f.exists():
                d = np.loadtxt(f, delimiter=',', skiprows=1)
                ax[row, col].fill_between(d[:, 0], d[:, 1] - d[:, 2], d[:, 1] + d[:, 2], color='0.85', lw=0,
                                          label='Wilson–Landis (2016)' if col == 0 else None)
        if o is not None:
            m = o['V'] > 0
            ax[row, 0].plot(o['V'][m], o['p'][m] / sigma0, 'C0-', label='present (our closure)')
            ax[row, 1].plot(o['V'][m], o['l'][m], 'C0-', label=r'present, $d=0.5$')
            for y, st in zip(sorted(o['w0']), ('-', '--')):
                ax[row, 2].plot(o['V'][m], o['w0'][y][m], 'C0' + st, label=rf'present, $y^*={y:g}\ell_0$')
            # Relative differences over the developed range (crack > 3 x seed).
            refi = ks.history(s, o['V'][m])
            dev = o['l'][m] > 15.
            diffs = dict(final=dict(V=float(o['V'][m][-1]), p=float(o['p'][m][-1] / refi['pressure'][-1] - 1),
                                    l=float(o['l'][m][-1] / refi['length'][-1] - 1),
                                    w0={str(y): float(o['w0'][y][m][-1] / refi['opening'][-1] - 1) for y in o['w0']}),
                         peak=dict(p=float(o['p'][m].max() / sigma0), V=float(o['V'][m][np.argmax(o['p'][m])])))
            if dev.any():
                diffs.update(V_range=[float(o['V'][m][dev].min()), float(o['V'][m][dev].max())],
                             pressure=float(np.max(abs(o['p'][m][dev] / refi['pressure'][dev] - 1))),
                             length=float(np.max(abs(o['l'][m][dev] / refi['length'][dev] - 1))),
                             opening={str(y): float(np.max(abs(o['w0'][y][m][dev] / refi['opening'][dev] - 1))) for y in o['w0']},
                             final=dict(V=float(o['V'][m][-1]), p=float(o['p'][m][-1] / refi['pressure'][-1] - 1),
                                        l=float(o['l'][m][-1] / refi['length'][-1] - 1),
                                        w0={str(y): float(o['w0'][y][m][-1] / refi['opening'][-1] - 1) for y in o['w0']}))
            late = o['V'][m] >= .5
            if late.any():
                diffs['late'] = dict(V_min=.5, pressure=float(np.max(abs(o['p'][m][late] / refi['pressure'][late] - 1))),
                                     length=float(np.max(abs(o['l'][m][late] / refi['length'][late] - 1))),
                                     opening={str(y): float(np.max(abs(o['w0'][y][m][late] / refi['opening'][late] - 1))) for y in o['w0']})
            rec.update(saved_states=int(m.sum()), V_end=float(o['V'][-1]), max_rel_diff_developed=diffs)
            print(regime, json.dumps(diffs))
        ax[row, 0].set_ylabel(rf'{lab}: $p/\sigma_0$'); ax[row, 1].set_ylabel(r'$\ell/\ell_0$'); ax[row, 2].set_ylabel(r'$w_0/\ell_0$')
        for c in range(3):
            ax[row, c].set_xscale('log'); ax[row, c].set_xlim(1e-2, 4); ax[row, c].set_xlabel(r'$Qt/\ell_0^2$')
        ax[row, 1].set_yscale('log'); ax[row, 2].set_yscale('log'); ax[row, 0].set_yscale('log')
        ax[row, 0].legend(fontsize=6); ax[row, 1].legend(fontsize=6); ax[row, 2].legend(fontsize=6)
        record['cases'][regime] = rec
    out = ROOT / a.out
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(str(out) + '.png', dpi=130)
    texfig.save(fig, out)
    Path(str(out) + '.json').write_text(json.dumps(record, indent=1, default=float))


if __name__ == '__main__':
    main()
