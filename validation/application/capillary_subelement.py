"""Capillary equilibrium in a crack opening narrower than an element.

Like capillary_band_rigid.py (rigid closed block, damage held fixed, two-phase flow with
the damage-dependent capillary energy eq:crack-capillary-quadratic), but the frozen
displacement now opens the seed crack by w(x) = w0 sqrt(1 - (x-3)^2), |x-3| < 1. The
opening is split between the two element rows of width h on either side of the crack
plane y = 3, with a linear (default) or quadratic displacement inside each.

At equilibrium c(alpha) S_g = P is uniform. A slit of width w held at the crack energy
stores the gas volume (P/c_F) * integral(w) = (P/c_F) w0 pi/2. check_capillary_subelement.py
compares the extra gas held in the two crack rows (relative to the same run with w0 = 0)
with that slit value, as a function of w0/h, h/ell0 and c_F/c_R.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from capillary_band_rigid import freeze  # noqa: E402


def opening_ic(text, w0, h, profile):
    env = f"{w0!r}*sqrt(max(0,1-(x-3)^2))"
    s = f"max(-1,min(1,(y-3)/{h!r}))"
    shape = s if profile == 'linear' else f"({s})*(2-abs({s}))"  # quadratic: 3/4 of the half-opening in the inner half-row
    fn = f"  [opening]\n    type = ParsedFunction\n    expression = '0.5*{env}*{shape}'\n  []\n"
    text = text.replace('[Functions]\n', '[Functions]\n' + fn, 1)
    ic = "  [uy]\n    type = FunctionIC\n    variable = uy\n    function = opening\n  []\n"
    return text.replace('[ICs]\n', '[ICs]\n' + ic, 1)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--name', required=True)
    p.add_argument('--app', required=True)
    p.add_argument('--np', type=int, default=1)
    p.add_argument('--w0', type=float, default=0.0)
    p.add_argument('--h', type=float, default=0.1)
    p.add_argument('--profile', choices=('linear', 'quadratic'), default='linear')
    p.add_argument('--L', type=float, default=4.0)
    p.add_argument('--end', type=float, default=200.)
    p.add_argument('--dt', type=float, default=10.)
    p.add_argument('--sg0', type=float, default=0.3)
    p.add_argument('--pc-curv', type=float, default=0.1)
    p.add_argument('--crack-pc-curv', type=float, default=0.05)
    p.add_argument('--kappa', type=float, default=10.)
    p.add_argument('--phi-s0', type=float, default=0.8)
    p.add_argument('--write-only', action='store_true')
    a = p.parse_args()
    gen = [sys.executable, str(ROOT / 'validation/application/gas_water_fracture.py'), '--name', a.name,
           '--L', str(a.L), '--h', str(a.h), '--h-far', '0.5', '--band-x', '1.5', '--band-y', '0.5',
           '--sg0', str(a.sg0), '--gas-fraction', '0', '--rate', '0', '--dt', str(a.dt), '--end', str(a.end),
           '--G', '1', '--K', '2.5', '--Ks', '25', '--phi-s0', str(a.phi_s0), '--Kg', '10', '--Kw', '10',
           '--mu-g', '1', '--mu-w', '1', '--kappa', str(a.kappa), '--pc-curv', str(a.pc_curv),
           '--crack-pc-curv', str(a.crack_pc_curv), '--Gcs', '1', '--damage-viscosity', '1e-4',
           '--np', str(a.np), '--app', a.app, '--write-only', '--lumped', '--lumped-cells']
    deck = Path(subprocess.run(gen, check=True, capture_output=True, text=True).stdout.strip().splitlines()[-1])
    text = opening_ic(freeze(deck.read_text()), a.w0, a.h, a.profile)
    deck.write_text(text)
    prm = json.loads((deck.parent / 'parameters.json').read_text())
    prm.update(rigid_fixed_damage=True, w0=a.w0, profile=a.profile, driver=str(Path(__file__).resolve()))
    (deck.parent / 'parameters.json').write_text(json.dumps(prm, indent=1))
    if a.write_only:
        print(deck); return
    out = ROOT / 'build/application' / a.name
    cmd = ([] if a.np == 1 else ['mpiexec', '-n', str(a.np)]) + [a.app, '--n-threads=1', '-i', str(deck),
                                                               'Outputs/file_base=' + str(out)]
    with (deck.parent / 'run.log').open('w') as log:
        rc = subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT).returncode
    prm['exit_code'] = rc
    (deck.parent / 'parameters.json').write_text(json.dumps(prm, indent=1))
    sys.exit(rc)


if __name__ == '__main__':
    main()
