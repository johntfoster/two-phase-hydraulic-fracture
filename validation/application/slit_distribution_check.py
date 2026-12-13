"""Opening distributed inside the crack elements (eq:apparent-viscosity, element-mean fractions).

The strip of slit_aperture_check.py, with the opening w split over two elements of width h
on either side of the crack plane, as in the quarter-domain KGD mesh. Inside each element the
prescribed displacement is either linear (uniform opening density) or quadratic, with 81% of
the element's opening in the half next to the crack plane, as measured in the viscosity-dominated
KGD calculation. The element stretch lambda = 1 + (w/2)/h is element-constant, as the Q1 corner
estimate is. Matrix permeability 1e-20, so only the opening conducts. Each case is run with the
pointwise fractions and with element-mean fractions (element_mean_fraction), in both the
relative-volume-flux and the fluid-velocity forms, and the flow is compared with w^3/12.
"""
import argparse
import csv
import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'validation/reference_model/wilson_landis'))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import fixed_strip  # noqa: E402
import slit_aperture_check as S  # noqa: E402

BASE = fixed_strip.generate


def deck(path, h, a, shape, mean, velocity_form, cutoff):
    def gen(p, H, opening, scaled, permeability=1e-14, critical_stretch=1.0001):
        BASE(p, 2 * H, opening, scaled, 1e-20, critical_stretch)
        t = p.read_text()
        t = re.sub(r"ix = '20 \d+ 1 \d+ 20'", f"ix = '20 {round(8 / H)} 2 {round(8 / H)} 20'", t, count=1)
        s = f"min(1,abs(x-100)/{H})"
        sign = "(x-100)/max(abs(x-100),1e-30)"
        prof = f"(2.24*{s}-1.24*{s}^2)" if shape == 'quadratic' else s
        t = re.sub(r"expression = '[0-9.e+-]+\*min\(1,max\(0,\(x-[0-9.e+-]+\)/[0-9.e+-]+\)\)'",
                   f"expression = '{opening / 2}*(1+{sign}*{prof})'", t, count=1)
        t = t.replace('  [flow]\n', '  [element_stretch]\n    type = ADGenericFunctionMaterial\n'
                      '    prop_names = element_stretch\n    prop_values = element_stretch\n  []\n  [flow]\n', 1)
        t = t.replace('[Functions]\n', "[Functions]\n  [element_stretch]\n    type = ParsedFunction\n"
                      f"    expression = '1+{opening / (2 * H)}*(abs(x-100)<{H})'\n  []\n", 1)
        i = t.index('  [flow]\n'); j = t.index('  []\n', i)
        t = t[:j] + '    apparent_viscosity_stretch = element_stretch\n' + \
            ('    element_mean_fraction = true\n' if mean else '') + t[j:]
        if velocity_form:
            assert t.count('relative_volume_flux_form = true') == 1
            t = t.replace('relative_volume_flux_form = true', 'relative_volume_flux_form = false')
        p.write_text(t)
    fixed_strip.generate = gen
    try:
        S.generate(path, h, a, True, .999, cutoff)
    finally:
        fixed_strip.generate = BASE


def run(args):
    app, h, a, shape, mean, vel, cutoff = args
    name = f'h{h:g}-a{a:g}-{shape}-' + ('mean' if mean else 'pointwise') + ('-velocity' if vel else '-flux')
    rt = ROOT / '.agent-runtime/application/slit-distribution'; rt.mkdir(parents=True, exist_ok=True)
    out = ROOT / 'build/application/slit-distribution'; out.mkdir(parents=True, exist_ok=True)
    path = rt / (name + '.i'); deck(path, h, a, shape, mean, vel, cutoff)
    with (rt / (name + '.log')).open('w') as log:
        res = subprocess.run([app, '--n-threads=1', '-i', str(path), 'Outputs/file_base=' + str(out / name)],
                             stdout=log, stderr=subprocess.STDOUT)
    row = dict(h=h, w=a, profile=shape, element_mean_fraction=mean,
               form='fluid velocity' if vel else 'relative volume flux', exit=res.returncode)
    if res.returncode == 0:
        flow = float(list(csv.DictReader((out / (name + '.csv')).open()))[-1]['flow'])
        row.update(flow=flow, ratio=flow / (a ** 3 / 12))
    print(json.dumps(row), flush=True)
    return row


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--app', required=True)
    p.add_argument('--hs', type=float, nargs='+', default=[.5, .25])
    p.add_argument('--apertures', type=float, nargs='+', default=[1e-4, 3e-4, 1e-3, 1e-2])
    p.add_argument('--cutoff', type=float, default=1.00002)
    p.add_argument('--workers', type=int, default=2)
    p.add_argument('--out', default='build/application/slit-distribution-check.json')
    a = p.parse_args()
    cases = [(a.app, h, w, shape, mean, vel, a.cutoff) for vel in (False, True) for mean in (False, True)
             for shape in ('linear', 'quadratic') for h in a.hs for w in a.apertures]
    with ThreadPoolExecutor(a.workers) as pool:
        rows = list(pool.map(run, cases))
    (ROOT / a.out).write_text(json.dumps(dict(scope=__doc__, app=a.app, cases=rows), indent=1))


if __name__ == '__main__':
    main()
