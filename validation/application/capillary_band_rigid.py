"""Capillary equilibrium across a fixed crack band (eq:crack-capillary-quadratic).

Generates a gas_water_fracture.py deck with no injection, then freezes the solid and the
damage: ux, uy and d become auxiliary fields (zero displacement, the seeded damage band), their
kernels, boundary conditions and bounds are removed, and the solve is plain Newton. What
remains is two-phase flow with crack-dependent capillary energy in a rigid medium, which must
relax to uniform phase pressures, so that c(alpha) S_g is uniform and S_g = P / c(alpha).
check_capillary_band.py evaluates the result.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def blocks(section_text):
    """Split the body of a top-level section into its two-space-indented sub-blocks."""
    out, cur = [], []
    for line in section_text.splitlines(True):
        cur.append(line)
        if line == '  []\n':
            out.append(''.join(cur)); cur = []
    return out, ''.join(cur)


def edit_section(text, name, keep):
    head = f'[{name}]\n'
    i = text.index(head) + len(head); j = text.index('\n[]\n', i - 1) + 1
    subs, rest = blocks(text[i:j])
    kept = [b for b in subs if keep(b)]
    removed = [b for b in subs if not keep(b)]
    return text[:i] + ''.join(kept) + rest + text[j:], removed


def name_of(block):
    return block.splitlines()[0].strip()[1:-1]


def freeze(text):
    frozen = ('ux', 'uy', 'd')
    text, moved = edit_section(text, 'Variables', lambda b: name_of(b) not in frozen)
    assert sorted(name_of(b) for b in moved) == sorted(frozen), moved
    text = text.replace('[AuxVariables]\n', '[AuxVariables]\n' + ''.join(moved), 1)
    text, gone = edit_section(text, 'Kernels', lambda b: 'variable = ux\n' not in b and
                              'variable = uy\n' not in b and 'variable = d\n' not in b)
    assert len(gone) == 3, [name_of(b) for b in gone]
    text, gone = edit_section(text, 'BCs', lambda b: not any(f'variable = {v}\n' in b for v in frozen))
    i = text.index('[Bounds]\n'); j = text.index('\n[]\n', i) + 4
    text = text[:i] + text[j:]
    text, _ = edit_section(text, 'AuxVariables', lambda b: name_of(b) != 'bounds_dummy')
    assert text.count("'vinewtonrsls preonly lu mumps'") == 1
    text = text.replace("'vinewtonrsls preonly lu mumps'", "'newtonls preonly lu mumps'")
    return text


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--name', default='CAP-band-rigid-r1')
    p.add_argument('--app', required=True)
    p.add_argument('--np', type=int, default=2)
    p.add_argument('--end', type=float, default=40.)
    p.add_argument('--sg0', type=float, default=0.3)
    p.add_argument('--pc-curv', type=float, default=0.1)
    p.add_argument('--crack-pc-curv', type=float, default=0.05)
    p.add_argument('--kappa', type=float, default=10.)
    p.add_argument('--dt', type=float, default=1.0, help='time-step cap; the first step is 0.05')
    p.add_argument('--consistent', action='store_true', help='consistent instead of lumped storage')
    p.add_argument('--lumped-cells', action='store_true', help='lump the enrichment rows too (r11)')
    p.add_argument('--gauss-lobatto', action='store_true', help='with --consistent: keep the Gauss-Lobatto rule')
    a = p.parse_args()
    gen = [sys.executable, str(ROOT / 'validation/application/gas_water_fracture.py'), '--name', a.name,
           '--L', '6', '--band-x', '2.5', '--band-y', '0.75', '--sg0', str(a.sg0), '--gas-fraction', '0',
           '--rate', '0', '--dt', str(a.dt), '--end', str(a.end), '--G', '1', '--K', '2.5', '--Ks', '25',
           '--phi-s0', '0.8', '--Kg', '10', '--Kw', '10', '--mu-g', '1', '--mu-w', '1',
           '--kappa', str(a.kappa), '--pc-curv', str(a.pc_curv), '--crack-pc-curv', str(a.crack_pc_curv),
           '--Gcs', '1', '--damage-viscosity', '1e-4', '--np', str(a.np), '--app', a.app,
           '--write-only'] + ([] if a.consistent else ['--lumped']) + (['--lumped-cells'] if a.lumped_cells else [])
    deck = Path(subprocess.run(gen, check=True, capture_output=True, text=True).stdout.strip().splitlines()[-1])
    text = freeze(deck.read_text())
    if a.consistent and a.gauss_lobatto:
        old = '  [Quadrature]\n    order = FIFTH\n'
        assert text.count(old) == 1
        text = text.replace(old, '  [Quadrature]\n    type = GAUSS_LOBATTO\n    order = FIFTH\n')
    deck.write_text(text)
    prm = json.loads((deck.parent / 'parameters.json').read_text())
    prm.update(rigid_fixed_damage=True, driver=str(Path(__file__).resolve()))
    (deck.parent / 'parameters.json').write_text(json.dumps(prm, indent=1))
    out = ROOT / 'build/application' / a.name
    with (deck.parent / 'run.log').open('w') as log:
        rc = subprocess.run(['mpiexec', '-n', str(a.np), a.app, '--n-threads=1', '-i', str(deck),
                             'Outputs/file_base=' + str(out)], stdout=log, stderr=subprocess.STDOUT).returncode
    prm['exit_code'] = rc
    (deck.parent / 'parameters.json').write_text(json.dumps(prm, indent=1))
    sys.exit(rc)


if __name__ == '__main__':
    main()
