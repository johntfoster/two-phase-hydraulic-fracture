"""Plot the verified parent EG/entropy-viscosity flood against its entropy solution."""
from pathlib import Path
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from buckley_leverett import CoreFlood
from verify_core_flood import read


def main():
    receipt=json.loads(Path('validation/evidence/reference-model/core-flood-eg-ev.json').read_text())
    reference=CoreFlood();x=np.linspace(0,1,601)
    fig,axes=plt.subplots(2,2,figsize=(10,7),layout='constrained')
    for case in receipt['cases']:
        n=case['cells'];base=Path(f'build/reference-model/core-flood-EV-reservoir-{n}')
        t,edges,state,rows=read(base);k=np.argmin(abs(t-.5))
        for ax,key in zip(axes[0],('S','P')):
            ax.plot(edges.ravel(),state[key][k][:,[0,-1]].ravel(),label=f'EG/EV, {n} cells',lw=1.2)
        axes[1,0].plot(t,rows['outlet_g'],label=f'{n} cells',lw=1.2)
    axes[0,0].plot(x,[reference.saturation(z,.5) for z in x],'k--',label='Entropy solution')
    axes[0,1].plot(x,[reference.pressure(z,.5) for z in x],'k--',label='Entropy solution')
    times=np.linspace(0,1,501)
    axes[1,0].plot(times,[reference.observations(z)['outlet_injected_phase_flux'] for z in times],'k--',label='Entropy solution')
    cases=receipt['cases'];n=np.array([r['cells'] for r in cases])
    error=np.array([r['saturation_L1_at_half_time'] for r in cases])
    axes[1,1].loglog(n,error,'o-',label=r'Saturation $L^1$ error')
    axes[1,1].loglog(n,error[0]*n[0]/n,'k--',label=r'$O(h)$ guide')
    labels=[('(a) Gas saturation at t = 0.5','Reference position',r'$S_g$'),
            ('(b) Pressure at t = 0.5','Reference position','Water pressure'),
            ('(c) Gas breakthrough','Time','Outlet numerical gas mass flux'),
            ('(d) Mesh/time refinement','Number of cells','Error')]
    for ax,(title,xlabel,ylabel) in zip(axes.ravel(),labels):
        ax.set(title=title,xlabel=xlabel,ylabel=ylabel);ax.grid(alpha=.2);ax.legend(fontsize=8)
    fig.suptitle('Gas–water core flood: centered EG with accepted-state entropy viscosity')
    fig.savefig('build/reference-model/core-flood-eg-ev.pdf')
    fig.savefig('build/reference-model/core-flood-eg-ev.png',dpi=160)


if __name__=='__main__':main()
