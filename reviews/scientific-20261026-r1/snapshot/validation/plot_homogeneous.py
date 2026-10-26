#!/usr/bin/env python3
"""Plot the recorded homogeneous time-refinement evidence, without rerunning it."""
import hashlib
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

root=Path(__file__).resolve().parents[1]
source=root/'validation/evidence/homogeneous-reference.json'
data=json.loads(source.read_text())
fig,ax=plt.subplots(figsize=(5.7,3.8),layout='constrained')
for record in data['results']:
    rows=record['backward_euler']
    ax.loglog([x['dt'] for x in rows],[x['error_l2_state'] for x in rows],
              'o-',label='Model '+record['model'])
rows=data['results'][0]['backward_euler']
x=[rows[-1]['dt'],rows[0]['dt']]
ax.loglog(x,[.008*t for t in x],'k--',label='First-order slope')
ax.set(xlabel='Time step (nondimensional)',ylabel='Endpoint state error',
       title='Homogeneous reaction–damage reference problem')
ax.grid(True,which='both',alpha=.2);ax.legend()
dest=root/'figures';dest.mkdir(exist_ok=True)
fig.savefig(dest/'homogeneous-convergence.pdf')
fig.savefig(dest/'homogeneous-convergence.png',dpi=170)
record={'command':'python3 validation/plot_homogeneous.py',
        'input_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
        'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'outputs':{str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest()
                   for p in [dest/'homogeneous-convergence.pdf',dest/'homogeneous-convergence.png']}}
(root/'validation/evidence/homogeneous-figure.json').write_text(json.dumps(record,indent=2)+'\n')
print('Created figures/homogeneous-convergence.pdf and .png from recorded evidence')
