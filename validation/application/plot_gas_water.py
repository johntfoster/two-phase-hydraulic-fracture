"""Figures and summary numbers for the gas--water fracture calculations.

Reads build/application/<case>.e and .csv written by gas_water_fracture.py.
Observables at every saved state:
  injected volume  V = (reference volume rate) * (t - t_on),
  inlet pressure   p_w at the source centre, (3,3) in mesh coordinates,
  crack half-length l = largest |x-3| on y = 3 with d >= 1/2,
  centre opening   2 u_y(3, 3 + 0.4),
  phase masses     total mass of each phase (postprocessors mass_g, mass_w),
and maps of damage and cell gas saturation (continuous + EG cell value) at
the last saved state.
"""
import argparse
import json
from pathlib import Path

import numpy as np
from netCDF4 import Dataset, chartostring
import sys
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection

ROOT = Path(__file__).resolve().parents[2]
# Scaled variables are read with G = 10 GPa, lengths in metres, times in seconds
# (Section 8): stress unit = 1e4 MPa.
MPA = 1e4
# The CSV postprocessor output keeps 14 significant digits.
CSV_DIGITS = 14
sys.path.insert(0, str(ROOT / '.agent/shared/tools/figures'))
import texfig  # noqa: E402


def load(case):
    base = ROOT / 'build/application' / case
    with Dataset(str(base) + '.e') as f:
        X = np.asarray(f['coordx'][:]); Y = np.asarray(f['coordy'][:])
        nn = list(chartostring(f['name_nod_var'][:])); en = list(chartostring(f['name_elem_var'][:]))
        nod = {n: np.asarray(f[f'vals_nod_var{nn.index(n) + 1}'][:]) for n in ('d', 'pw', 'sg', 'ux', 'uy')}
        el = {n: np.asarray(f[f'vals_elem_var{en.index(n) + 1}eb1'][:]) for n in ('saturation_cell', 'pressure_cell')}
        conn = np.asarray(f['connect1'][:], dtype=int) - 1
        t = np.asarray(f['time_whole'][:])
    csv = np.genfromtxt(str(base) + '.csv', delimiter=',', names=True)
    params = json.loads((ROOT / '.agent-runtime/application' / case / 'parameters.json').read_text())
    flow = (ROOT / '.agent-runtime/application' / case / 'flow.i').read_text()
    lobatto = 'GAUSS_LOBATTO' in flow
    return dict(X=X, Y=Y, nod=nod, el=el, conn=conn, t=t, csv=csv, params=params, lobatto=lobatto)


def source_integral(r):
    """Integral of the unit source bump with the solver's FIFTH-order rule: 3-point Gauss,
    or 4-point Gauss-Lobatto when the input selects GAUSS_LOBATTO (lumped-storage runs)."""
    rad = r['params']['source_radius']; ry = r['params'].get('source_ry') or rad
    c = 225 / (256 * rad * ry)
    if r.get('lobatto'):
        g = np.array([-1., -1 / np.sqrt(5), 1 / np.sqrt(5), 1.]); wt = np.array([1., 5., 5., 1.]) / 6
    else:
        g, wt = np.polynomial.legendre.leggauss(3)
    total = 0.
    for e in r['conn'][:, :4]:
        x0, x1 = r['X'][e].min(), r['X'][e].max(); y0, y1 = r['Y'][e].min(), r['Y'][e].max()
        if x1 < 3 - rad or x0 > 3 + rad or y1 < 3 - ry or y0 > 3 + ry:
            continue
        xq = (x0 + x1) / 2 + (x1 - x0) / 2 * g; yq = (y0 + y1) / 2 + (y1 - y0) / 2 * g
        bx = np.where(abs(xq - 3) < rad, (1 - ((xq - 3) / rad) ** 2) ** 2, 0.)
        by = np.where(abs(yq - 3) < ry, (1 - ((yq - 3) / ry) ** 2) ** 2, 0.)
        total += c * (wt * bx).sum() * (wt * by).sum() * (x1 - x0) * (y1 - y0) / 4
    return total


def observables(r):
    X, Y, nod = r['X'], r['Y'], r['nod']
    axis = np.where(abs(Y - 3) < 1e-9)[0]; axis = axis[np.argsort(X[axis])]
    right = axis[X[axis] >= 3]
    src = int(np.argmin((X - 3) ** 2 + (Y - 3) ** 2))
    probe_up = int(np.argmin((X - 3) ** 2 + (Y - 3.4) ** 2)); probe_dn = int(np.argmin((X - 3) ** 2 + (Y - 2.6) ** 2))
    p = r['params']; ton = p['dt_prepare']
    rho = p['rho_g'] if p['gas_fraction'] == 1 else p['rho_w']
    out = dict(t=r['t'], V=np.maximum(r['t'] - ton, 0) * p['rate'] / rho, p=[], l=[], w=[])
    for k in range(len(r['t'])):
        out['p'].append(nod['pw'][k, src])
        d = nod['d'][k, right]; x = X[right] - 3
        above = np.where(d >= .5)[0]
        if len(above) == 0:
            out['l'].append(0.)
        else:
            i = above[-1]
            out['l'].append(x[i] + ((d[i] - .5) / (d[i] - d[i + 1]) * (x[i + 1] - x[i]) if i + 1 < len(x) else 0.))
        out['w'].append(nod['uy'][k, probe_up] - nod['uy'][k, probe_dn])
    return {k: np.asarray(v) for k, v in out.items()}


def cell_map(ax, r, k, field, scale=1., **kw):
    X, Y, conn = r['X'], r['Y'], r['conn']
    corners = conn[:, :4]
    verts = np.stack([X[corners] - 3, Y[corners] - 3], axis=-1)
    if field == 'sg':
        vals = r['nod']['sg'][k, corners].mean(axis=1) + r['el']['saturation_cell'][k]
    elif field == 'pw':
        vals = (r['nod']['pw'][k, corners].mean(axis=1) + r['el']['pressure_cell'][k]) * scale
    else:
        vals = r['nod'][field][k, conn].mean(axis=1)
    pc = PolyCollection(verts, array=vals, edgecolors='face', linewidths=.1, rasterized=True, **kw)
    ax.add_collection(pc); ax.set_xlim(-3.5, 3.5); ax.set_ylim(-1.2, 1.2); ax.set_aspect('equal')
    return pc


def main():
    a = argparse.ArgumentParser()
    a.add_argument('--cases', nargs='+', default=['GW-water-sg0p6-r8', 'GW-water-sg0p3-r8', 'GW-gas-sg0p1-r8'])
    a.add_argument('--labels', nargs='+', default=[r'water into $S_{g0}=0.6$', r'water into $S_{g0}=0.3$',
                                                     r'gas into $S_{g0}=0.1$'])
    a.add_argument('--map-cases', nargs='*', default=['GW-water-sg0p6-h0p1-r2'],
                   help='extra calculations shown only in the maps figure (e.g. a refined mesh)')
    a.add_argument('--map-labels', nargs='*', default=[r'water into $S_{g0}=0.6$, $h=0.1$'])
    a.add_argument('--out', default='build/application/gas-water-fracture')
    args = a.parse_args()
    texfig.setup(font_size=8)
    runs = {c: load(c) for c in args.cases}
    obs = {c: observables(r) for c, r in runs.items()}
    summary = {}
    fig, ax = texfig.figure(width=1.0, aspect=0.72, nrows=2, ncols=2)
    ax = ax.ravel()
    for (c, o), lab in zip(obs.items(), args.labels):
        csv = runs[c]['csv']
        ax[0].plot(o['V'], o['p'] * MPA, label=lab)
        ax[1].plot(o['V'], o['l'], label=lab)
        ax[2].plot(o['V'], o['w'] * 1e3, label=lab)
        p = runs[c]['params']
        S = source_integral(runs[c])
        injected_w = S * np.maximum(csv['time'] - p['dt_prepare'], 0) * p['rate'] * (1 - p['gas_fraction'])
        injected_g = S * np.maximum(csv['time'] - p['dt_prepare'], 0) * p['rate'] * p['gas_fraction']
        # Lumped-storage runs conserve the nodally integrated mass (lumped_mass_*).
        mw = csv['lumped_mass_w'] if 'lumped_mass_w' in csv.dtype.names else csv['mass_w']
        mg = csv['lumped_mass_g'] if 'lumped_mass_g' in csv.dtype.names else csv['mass_g']
        dw = mw - mw[0] - injected_w
        dg = mg - mg[0] - injected_g
        # Error relative to the total injected mass, bounded below by the CSV resolution
        # (one unit in the last printed digit of the phase mass), below which the
        # difference is not recorded.
        inj = float((injected_w + injected_g)[-1])
        col = ax[0].lines[-1].get_color()
        for d, m, st in ((dw, mw, '-'), (dg, mg, ':')):
            floor = 10.0 ** (np.floor(np.log10(abs(m[0]))) - (CSV_DIGITS - 1)) / inj
            ax[3].semilogy(csv['time'], np.maximum(abs(d) / inj, floor), st, color=col)
        i_init = int(np.argmax(o['l'] > o['l'][0] + .1)) if (o['l'] > o['l'][0] + .1).any() else None
        summary[c] = dict(label=lab, source_quadrature=S, t_end=float(o['t'][-1]), V_end=float(o['V'][-1]), p_peak=float(o['p'].max()),
                          V_at_peak=float(o['V'][np.argmax(o['p'])]), l_end=float(o['l'][-1]), w_end=float(o['w'][-1]),
                          V_initiation=float(o['V'][i_init]) if i_init else None,
                          max_mass_defect_w=float(abs(dw).max()), max_mass_defect_g=float(abs(dg).max()),
                          injected_mass=float((injected_w + injected_g)[-1]),
                          states=int(len(o['t'])))
    vlab = r'injected volume (m$^3$/m)'
    ax[0].set(xlabel=vlab, ylabel=r'inlet pressure $\bar p_w$ (MPa)', title='(a) pressure')
    ax[1].set(xlabel=vlab, ylabel=r'half-length at $\alpha=1/2$ (m)', title='(b) crack length')
    ax[2].set(xlabel=vlab, ylabel='opening at centre (mm)', title='(c) opening')
    ax[3].set(xlabel='time (s)', ylabel=r'$|\Delta m-m_{\mathrm{inj}}|/m_{\mathrm{inj}}$', title='(d) phase mass balance')
    ax[3].plot([], [], 'k-', label='water'); ax[3].plot([], [], 'k:', label='gas'); ax[3].legend()
    ax[0].legend()
    for x in ax: x.grid(alpha=.3)
    out = ROOT / args.out
    fig.savefig(str(out) + '-history.png', dpi=130)
    texfig.save(fig, str(out) + '-history')

    map_runs = dict(runs); map_runs.update({c: load(c) for c in args.map_cases})
    map_labels = list(args.labels) + list(args.map_labels)
    pmax = max(float(r['nod']['pw'][-1].max()) for r in map_runs.values())
    fig, ax = texfig.figure(width=1.0, aspect=0.16 * len(map_runs) + .1, nrows=len(map_runs), ncols=3, squeeze=False)
    for i, ((c, r), lab) in enumerate(zip(map_runs.items(), map_labels)):
        k = len(r['t']) - 1
        m0 = cell_map(ax[i, 0], r, k, 'd', cmap='Greys', clim=(0, 1))
        m1 = cell_map(ax[i, 1], r, k, 'sg', cmap='viridis', clim=(0, 1))
        m2 = cell_map(ax[i, 2], r, k, 'pw', scale=MPA, cmap='magma', clim=(0, pmax * MPA))
        ax[i, 0].set_ylabel(lab.replace(' into ', ', '), fontsize=7)
    ax[0, 0].set_title(r'damage $\alpha$'); ax[0, 1].set_title(r'gas saturation $S_g$'); ax[0, 2].set_title(r'water pressure $\bar p_w$ (MPa)')
    for x in ax[-1]: x.set_xlabel(r'$x$ (m)')
    for j, m in enumerate((m0, m1, m2)):
        fig.colorbar(m, ax=ax[:, j], shrink=.6, location='bottom')
    fig.savefig(str(out) + '-maps.png', dpi=130)
    texfig.save(fig, str(out) + '-maps')
    Path(str(out) + '.json').write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary, indent=1))


if __name__ == '__main__':
    main()
