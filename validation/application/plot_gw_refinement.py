"""Mesh refinement of the gas--water fracture (water into S_g0 = 0.6).

Compares the h = 0.2 calculation of Figs. gw-history/gw-maps with the same
problem on a band of h = 0.1 elements. Reads build/application/<case>.e/.csv
through plot_gas_water.load. Panels: inlet pressure, half-length and centre
opening against injected volume; damage on the crack line, gas saturation and
water pressure of the element row above the crack line (nodal mean plus EG
cell value) at two times.
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import plot_gas_water as G  # noqa: E402
from plot_gas_water import MPA, ROOT, texfig  # noqa: E402


def row_profiles(r, k):
    X, Y, conn = r['X'], r['Y'], r['conn'][:, :4]
    y0 = Y[conn].min(1); x0 = X[conn].min(1)
    row = np.where(abs(y0 - 3) < 1e-9)[0]; row = row[np.argsort(x0[row])]
    xc = X[conn[row]].mean(1) - 3
    sg = r['nod']['sg'][k][conn[row]].mean(1) + r['el']['saturation_cell'][k][row]
    pw = (r['nod']['pw'][k][conn[row]].mean(1) + r['el']['pressure_cell'][k][row]) * MPA
    axis = np.where(abs(Y - 3) < 1e-9)[0]; axis = axis[np.argsort(X[axis])]
    return X[axis] - 3, r['nod']['d'][k][axis], xc, sg, pw


def main():
    a = argparse.ArgumentParser()
    a.add_argument('--cases', nargs=2, default=['GW-water-sg0p6-r15', 'GW-water-sg0p6-h0p1-r2'])
    a.add_argument('--labels', nargs=2, default=[r'$h=0.2$~m', r'$h=0.1$~m'])
    a.add_argument('--times', nargs=2, type=float, default=[2.5, 4.0])
    a.add_argument('--out', default='build/application/gas-water-refinement')
    args = a.parse_args()
    texfig.setup(font_size=8)
    fig, ax = texfig.figure(width=1.0, aspect=0.62, nrows=2, ncols=3)
    summary = {}
    for c, lab, col in zip(args.cases, args.labels, ('C0', 'C3')):
        r = G.load(c); o = G.observables(r)
        ax[0, 0].plot(o['V'], o['p'] * MPA, color=col, label=lab)
        ax[0, 1].plot(o['V'], o['l'], color=col)
        ax[0, 2].plot(o['V'], o['w'] * 1e3, color=col)
        grow = o['l'] > o['l'][0] + .02
        i0 = int(np.argmax(grow))
        summary[c] = dict(p_peak=float(o['p'].max() * MPA), t_peak=float(o['t'][np.argmax(o['p'])]),
                          t_growth=float(o['t'][i0]), V_growth=float(o['V'][i0]),
                          p_end=float(o['p'][-1] * MPA), l_end=float(o['l'][-1]), w_end_mm=float(o['w'][-1] * 1e3),
                          t_end=float(o['t'][-1]))
        for t, st in zip(args.times, (':', '-')):
            k = int(np.argmin(abs(r['t'] - t)))
            xd, d, xc, sg, pw = row_profiles(r, k)
            ax[1, 0].plot(xd, d, st, color=col)
            ax[1, 1].plot(xc, sg, st, color=col)
            ax[1, 2].plot(xc, pw, st, color=col)
            summary[c][f'sg_well_t{t:g}'] = float(sg[np.argmin(np.where(xc > 0, xc, np.inf))])
    for t, st in zip(args.times, (':', '-')):
        ax[1, 0].plot([], [], 'k' + st, label=f'$t={t:g}$~s')
    vlab = r'injected volume (m$^3$/m)'
    ax[0, 0].set(xlabel=vlab, ylabel='inlet pressure (MPa)', title='(a) pressure')
    ax[0, 1].set(xlabel=vlab, ylabel='half-length (m)', title='(b) crack length')
    ax[0, 2].set(xlabel=vlab, ylabel='opening at centre (mm)', title='(c) opening')
    ax[1, 0].set(ylabel=r'$\alpha$ on crack line', title='(d) damage')
    ax[1, 1].set(ylabel=r'$S_g$', title='(e) gas saturation')
    ax[1, 2].set(ylabel=r'$\bar p_w$ (MPa)', title='(f) water pressure')
    for x in ax[1]: x.set(xlabel='distance from source (m)', xlim=(0, 3.5))
    ax[0, 0].legend(); ax[1, 0].legend()
    for x in ax.flat: x.grid(alpha=.3)
    out = ROOT / args.out
    fig.savefig(str(out) + '.png', dpi=130)
    texfig.save(fig, out)
    Path(str(out) + '.json').write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary, indent=1))


if __name__ == '__main__':
    main()
