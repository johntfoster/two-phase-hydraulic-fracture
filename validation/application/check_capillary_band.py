"""Capillary equilibrium across a crack band (eq:crack-capillary-quadratic).

Reads build/application/<case>.{e,csv} from gas_water_fracture.py run with no
injection, a seed crack that cannot grow, matrix curvature c_R and crack
curvature c_F. At equilibrium the gas and water pressures are uniform, so
the capillary pressure c(alpha) S_g is uniform and the saturation follows
S_g = P/c(alpha). Reports, per saved state, the spread of c(alpha) S_g over
the elements, the gas-mass change and the stored energy, and writes a figure
of the final saturation across the crack centre against P/c(alpha), typeset by
the paper's LaTeX through matplotlib's PGF backend (texfig): <out>.{pgf,pdf}.
"""
import argparse
import json
from pathlib import Path
import sys
import numpy as np
import plot_gas_water as P

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / '.agent/shared/tools/figures'))
import texfig  # noqa: E402


def main():
    a = argparse.ArgumentParser()
    a.add_argument('--case', default='CAP-band-rigid-r3')
    a.add_argument('--out', default='build/application/capillary-band')
    args = a.parse_args()
    r = P.load(args.case); prm = r['params']
    cR = prm['pc_curv']; cF = prm['crack_pc_curv'] if prm.get('crack_pc_curv') is not None else cR
    c = lambda d: cR + (cF - cR) * d * d * (3 - 2 * d)
    conn = r['conn'][:, :4]
    rows = []
    for k in range(len(r['t'])):
        d = r['nod']['d'][k][conn].mean(1)
        S = r['nod']['sg'][k][conn].mean(1) + r['el']['saturation_cell'][k]
        pc = c(d) * S
        rows.append(dict(t=float(r['t'][k]), pc_mean=float(pc.mean()), pc_spread=float((pc.max() - pc.min()) / pc.mean()),
                         S_min=float(S.min()), S_max=float(S.max())))
    csv = r['csv']
    mass_g = csv['lumped_mass_g'] if 'lumped_mass_g' in csv.dtype.names else csv['mass_g']
    out = dict(case=args.case, c_R=cR, c_F=cF, states=rows,
               gas_mass_change=float(abs(mass_g - mass_g[0]).max() / mass_g[0]),
               gauge_max=float(max(abs(csv['pressure_gauge']).max(), abs(csv['saturation_gauge']).max())),
               energy=[float(e) for e in csv['energy']],
               energy_monotone=bool(np.all(np.diff(csv['energy'][1:]) <= 1e-12 * abs(csv['energy']).max())))
    # Profile across the crack at its centre, x = 3 (mesh coordinates).
    k = len(r['t']) - 1
    X, Y = r['X'], r['Y']
    col = np.where(abs(X - 3) < 1e-9)[0]; col = col[np.argsort(Y[col])]
    Sn = r['nod']['sg'][k][col]; dn = r['nod']['d'][k][col]
    Pf = rows[-1]['pc_mean']
    out['profile_max_rel_error'] = float(np.max(abs(Sn - Pf / c(dn)) / (Pf / c(dn))))
    Path(str(ROOT / args.out) + '.json').write_text(json.dumps(out, indent=1))
    texfig.setup()
    fig, ax = texfig.figure(width=1.0, aspect=0.40, ncols=2)
    yy = Y[col] - 3
    ax[0].plot(yy, r['nod']['sg'][0][col], 'k:', label='initial')
    ax[0].plot(yy, Sn, 'C0o', label=f'computed, $t={r["t"][k]:.0f}$')
    ax[0].plot(yy, Pf / c(dn), 'C1-', lw=1, label=r'$P/c(\alpha)$')
    ax[0].set(xlabel='distance from crack', ylabel=r'$S_g$', title='(a) saturation across the crack', xlim=(-1.5, 1.5))
    fig.legend(*ax[0].get_legend_handles_labels(), loc='outside upper center', ncols=3)
    ax[1].semilogy([q['t'] for q in rows[1:]], [q['pc_spread'] for q in rows[1:]], 'C0-o')
    ax[1].set(xlabel='time', ylabel=r'spread of $c(\alpha)S_g$', title='(b) approach to equilibrium')
    texfig.save(fig, ROOT / args.out)
    print(json.dumps({k_: v for k_, v in out.items() if k_ not in ('states', 'energy')}, indent=1))
    print('final', rows[-1])


if __name__ == '__main__':
    main()
