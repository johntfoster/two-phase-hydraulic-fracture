"""Figure: crack relative permeabilities from layered slit flow (eq:slit-relperm).

Reads build/application/slit-layers-mug{1,0.02}.json written by
slit_aperture_check.py --slit-layers and compares the computed phase flows,
normalized by w^3/(12 mu_f), with the two-layer Poiseuille result; for equal
viscosities this is Eq. (24) of Lee and Wheeler (2021).
"""
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
S = np.linspace(0, 1, 201)
fig, ax = plt.subplots(1, 2, figsize=(9, 3.4))
for k, (mu, title) in enumerate((('1', r'(a) $\mu_g=\mu_w$'), ('0.02', r'(b) $\mu_g/\mu_w=0.02$'))):
    r = float(mu)
    kw = (1 - S) ** 2 * (2 + S) / 2
    kg = S ** 3 + 1.5 * r * S * (1 - S ** 2)
    a = ax[k]
    a.plot(S, kw, 'C0-', lw=1.2, label=r'$k_w$, two-layer slit')
    a.plot(S, kg, 'C1-', lw=1.2, label=r'$k_g$, two-layer slit')
    a.plot(S, 1 - S, 'k:', lw=.8, label=r'$S_f$ (fraction-weighted)')
    a.plot(S, S, 'k:', lw=.8)
    d = json.load(open(ROOT / f'build/application/slit-layers-mug{mu}.json'))['cases']
    for c in d:
        if c['corrected'] and c['exit'] == 0 and c['a'] == 1.0:
            a.plot(c['sg'], c['k_w'] * (1 + c['err_w']), 'C0o', ms=5)
            a.plot(c['sg'], c['k_g'] * (1 + c['err_g']), 'C1s', ms=5)
    a.plot([], [], 'ko', ms=4, label='computed')
    a.set(xlabel=r'$S_g$', ylabel=r'$Q_f\,/\,(w^3/12\mu_f)$', title=title, xlim=(0, 1), ylim=(0, 1))
    a.legend(fontsize=7)
fig.tight_layout()
out = ROOT / 'build/application/slit-layers'
fig.savefig(str(out) + '.pdf'); fig.savefig(str(out) + '.png', dpi=130)
