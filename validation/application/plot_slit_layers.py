"""Figure: crack relative permeabilities from layered slit flow (eq:slit-relperm).

Reads build/application/slit-layers-mug{1,0.02}.json written by
slit_aperture_check.py --slit-layers and compares the computed phase flows,
normalized by w^3/(12 mu_f), with the two-layer Poiseuille result; for equal
viscosities this is Eq. (24) of Lee and Wheeler (2021).

Typeset by the paper's LaTeX through matplotlib's PGF backend (texfig): writes
build/application/slit-layers.{pgf,pdf}; the manuscript \\imports the .pgf.
"""
import json
import sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / '.agent/shared/tools/figures'))
import texfig  # noqa: E402

texfig.setup()
S = np.linspace(0, 1, 201)
fig, ax = texfig.figure(width=1.0, aspect=0.42, ncols=2)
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
            a.plot(c['sg'], c['k_w'] * (1 + c['err_w']), 'C0o')
            a.plot(c['sg'], c['k_g'] * (1 + c['err_g']), 'C1s')
    a.plot([], [], 'ko', label='computed')
    a.set(xlabel=r'$S_g$', ylabel=r'$Q_f\,/\,(w^3/12\mu_f)$', title=title, xlim=(0, 1), ylim=(0, 1))
fig.legend(*ax[0].get_legend_handles_labels(), loc='outside upper center', ncols=4)
texfig.save(fig, ROOT / 'build/application/slit-layers')
