"""Evaluate capillary_subelement.py runs: how much gas a sub-element opening holds.

For each case with opening w0 > 0 and its w0 = 0 companion (same h, c_F, S_g0):
  P        equilibrium capillary pressure, median of c(alpha) S_g over matrix elements
  dPhi     pore volume added by the opening: increase of the integrated fluid fraction
  dG       gas volume added in the crack region: increase of the integrated gas fraction,
           with the companion's value scaled by P/P_0 (S_g = P/c(alpha) is linear in P)
  S_eff    dG/dPhi, the saturation of the opening
  ratio    S_eff / min(1, P/c_F): gas held by the opening relative to a slit held at the
           crack capillary pressure. One means the opening behaves as a slit at alpha = 1.
Also: pc_spread (relative spread of c(alpha) S_g over all elements), crack-line nodal
error |S - P/c(alpha)|/(P/c(alpha)), gas-mass drift and gauges.
"""
import argparse
import json
import sys
from pathlib import Path
import numpy as np
from netCDF4 import Dataset, chartostring

ROOT = Path(__file__).resolve().parents[2]


def load(case):
    base = ROOT / 'build/application' / case
    with Dataset(str(base) + '.e') as f:
        X = np.asarray(f['coordx'][:]); Y = np.asarray(f['coordy'][:])
        nn = list(chartostring(f['name_nod_var'][:])); en = list(chartostring(f['name_elem_var'][:]))
        nod = {n: np.asarray(f[f'vals_nod_var{nn.index(n) + 1}'][-1]) for n in ('d', 'sg')}
        el = {n: np.asarray(f[f'vals_elem_var{en.index(n) + 1}eb1'][-1])
              for n in ('saturation_cell', 'gas_fraction_cell', 'water_fraction_cell')}
        conn = np.asarray(f['connect1'][:], dtype=int)[:, :4] - 1
        t = float(f['time_whole'][-1])
    csv = np.genfromtxt(str(base) + '.csv', delimiter=',', names=True)
    prm = json.loads((ROOT / '.agent-runtime/application' / case / 'parameters.json').read_text())
    return dict(X=X, Y=Y, nod=nod, el=el, conn=conn, t=t, csv=csv, prm=prm)


def evaluate(r):
    prm = r['prm']; cR = prm['pc_curv']; cF = prm['crack_pc_curv']; h = prm['h']
    c = lambda d: cR + (cF - cR) * d * d * (3 - 2 * d)
    X, Y, conn = r['X'], r['Y'], r['conn']
    xc = X[conn].mean(1); yc = Y[conn].mean(1)
    area = (X[conn].max(1) - X[conn].min(1)) * (Y[conn].max(1) - Y[conn].min(1))
    d = r['nod']['d'][conn].mean(1)
    S = r['nod']['sg'][conn].mean(1) + r['el']['saturation_cell']
    pc = c(d) * S
    P = float(np.median(pc[d < 1e-3])) if np.any(d < 1e-3) else float(np.median(pc))
    rows = (abs(yc - 3) < h) & (abs(xc - 3) < 1 + h)
    gas = float((r['el']['gas_fraction_cell'] * area)[rows].sum())
    fluid = float(((r['el']['gas_fraction_cell'] + r['el']['water_fraction_cell']) * area)[rows].sum())
    line = np.where((abs(Y - 3) < 1e-9) & (abs(X - 3) < 0.9))[0]
    Sn, dn = r['nod']['sg'][line], r['nod']['d'][line]
    csv = r['csv']; mg = csv['lumped_mass_g']
    return dict(t=r['t'], P=P, gas_rows=gas, fluid_rows=fluid,
                pc_spread=float((pc.max() - pc.min()) / pc.mean()),
                line_err=float(np.max(abs(Sn - P / c(dn)) / (P / c(dn)))),
                mass_drift=float(abs(mg - mg[0]).max() / mg[0]),
                gauge=float(max(abs(csv['pressure_gauge']).max(), abs(csv['saturation_gauge']).max())),
                c_R=cR, c_F=cF, h=h, w0=prm['w0'], profile=prm.get('profile', 'linear'))


def main():
    a = argparse.ArgumentParser()
    a.add_argument('cases', nargs='+', help='run names; each w0>0 case needs its w0=0 companion')
    a.add_argument('--out', default='build/application/capillary-subelement.json')
    args = a.parse_args()
    res = {k: evaluate(load(k)) for k in args.cases}
    key = lambda v: (v['h'], v['c_F'], v['c_R'])
    base = {key(v): v for v in res.values() if v['w0'] == 0}
    for k, v in res.items():
        if v['w0'] == 0 or key(v) not in base:
            continue
        b = base[key(v)]
        dPhi = v['fluid_rows'] - b['fluid_rows']
        dG = v['gas_rows'] - b['gas_rows'] * v['P'] / b['P']
        v.update(dPhi=dPhi, open_volume=v['w0'] * np.pi / 2, S_eff=dG / dPhi,
                 ratio=dG / dPhi / min(1.0, v['P'] / v['c_F']))
    (ROOT / args.out).write_text(json.dumps(res, indent=1))
    hdr = f"{'case':30s} {'t':>5s} {'P':>9s} {'w0/h':>6s} {'dPhi':>9s} {'S_eff':>7s} {'P/cF':>7s} {'ratio':>6s} {'spread':>8s} {'lineerr':>8s} {'drift':>8s}"
    print(hdr)
    for k, v in res.items():
        print(f"{k:30s} {v['t']:5.0f} {v['P']:9.3e} {v['w0']/v['h']:6.2f} {v.get('dPhi', 0):9.2e} "
              f"{v.get('S_eff', float('nan')):7.4f} {v['P']/v['c_F']:7.4f} {v.get('ratio', float('nan')):6.3f} "
              f"{v['pc_spread']:8.1e} {v['line_err']:8.1e} {v['mass_drift']:8.1e}")


if __name__ == '__main__':
    main()
