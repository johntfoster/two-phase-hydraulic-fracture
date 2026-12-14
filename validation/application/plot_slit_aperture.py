"""Figure: slit-flow ratio with and without the element-opening correction.

Typeset by the paper's LaTeX through matplotlib's PGF backend (texfig): writes
build/application/slit-aperture-check.{pgf,pdf}; the manuscript \\imports the .pgf.
"""
import json
import sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / '.agent/shared/tools/figures'))
import texfig  # noqa: E402

texfig.setup()
d = json.load(open(ROOT / 'build/application/slit-aperture-check-n8.json'))
fig, ax = texfig.figure(width=1.0, aspect=0.38, ncols=2)
for k, h in enumerate((.5, .25, .125)):
    for corr, a_ in ((False, ax[0]), (True, ax[1])):
        r = sorted([(c['a'], c['ratio']) for c in d['cases'] if c['h'] == h and c['corrected'] == corr])
        x = np.array([v[0] for v in r]) / h; y = np.array([v[1] for v in r])
        a_.plot(x, y, 'o-', color=f'C{k}', label=rf'$h/\ell_0={h:g}$')
ax[0].set_yscale('log'); ax[0].set_ylabel(r'$Q/Q_{\mathrm{slit}}$')
ax[0].set_title('(a) intrinsic closure, no correction')
ax[1].set_title('(b) with apparent viscosity')
ax[1].set_ylim(.98, 1.4); ax[1].axhline(1, color='k', lw=.6)
for a_ in ax:
    a_.set_xscale('log'); a_.set_xlabel(r'$w/h$'); a_.legend()
texfig.save(fig, ROOT / 'build/application/slit-aperture-check')
