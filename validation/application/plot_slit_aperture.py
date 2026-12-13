"""Figure: slit-flow ratio with and without the element-opening correction."""
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
d = json.load(open(ROOT / 'build/application/slit-aperture-check-n8.json'))
fig, ax = plt.subplots(1, 2, figsize=(9, 3.4))
for k, h in enumerate((.5, .25, .125)):
    for corr, a_ in ((False, ax[0]), (True, ax[1])):
        r = sorted([(c['a'], c['ratio']) for c in d['cases'] if c['h'] == h and c['corrected'] == corr])
        x = np.array([v[0] for v in r]) / h; y = np.array([v[1] for v in r])
        a_.plot(x, y if corr else y, 'o-', color=f'C{k}', ms=4, label=rf'$h/\ell_0={h:g}$')
ax[0].set_yscale('log'); ax[0].set_ylabel(r'$Q/Q_{\rm slit}$')
ax[0].set_title('(a) intrinsic closure, no correction', fontsize=10)
ax[1].set_title('(b) with apparent viscosity', fontsize=10)
ax[1].set_ylim(.98, 1.4); ax[1].axhline(1, color='k', lw=.6)
for a_ in ax:
    a_.set_xscale('log'); a_.set_xlabel(r'$w/h$'); a_.legend(fontsize=8)
fig.tight_layout()
out = ROOT / 'build/application/slit-aperture-check'
fig.savefig(str(out) + '.pdf')
fig.savefig(str(out) + '.png', dpi=120)
