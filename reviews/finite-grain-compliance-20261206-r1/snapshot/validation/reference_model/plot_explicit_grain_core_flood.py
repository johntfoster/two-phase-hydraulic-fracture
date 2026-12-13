"""Plot the current explicit-compliance EG flood against its entropy solution."""
from pathlib import Path
import argparse,hashlib
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
import numpy as np
from buckley_leverett import CoreFlood
from verify_core_flood import read


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--name',required=True);args=parser.parse_args()
    source=Path('validation/evidence/reference-model')/(args.name+'.json');receipt=json.loads(source.read_text())
    assert receipt['passed'] and receipt['explicit_beta_s']==1/receipt['K_s']
    assert receipt['fixed_damage']==0
    sha=lambda path:hashlib.sha256(Path(path).read_bytes()).hexdigest()
    for bindings in [receipt['bindings'],*[r['bindings'] for r in receipt['records']]]:
        for path,digest in bindings.items():assert sha(path)==digest,path
    artifact=Path('build/reference-model')/(args.name+'-cell-traces.pdf')
    evidence=source.with_name(args.name+'-cell-traces-figure.json')
    assert not artifact.exists() and not evidence.exists()
    paths=[source,Path(__file__),Path('validation/reference_model/buckley_leverett.py'),Path('validation/reference_model/verify_core_flood.py')]
    plt.rcParams.update({'font.size':8,'axes.titlesize':9,'legend.fontsize':6})
    reference=CoreFlood();x=np.linspace(0,1,601)
    fig,axes=plt.subplots(2,2,figsize=(6.5,5.8),layout='constrained')
    colors = plt.rcParams['axes.prop_cycle'].by_key()['color']
    for index, case in enumerate(receipt['records']):
        n=case['cells'];base=Path('build/reference-model')/(args.name+f'-{n}')
        paths += [base.with_suffix('.e'),base.with_suffix('.csv')]
        t,edges,state,rows=read(base);k=np.argmin(abs(t-.5))
        np.testing.assert_allclose(t[k], .5, rtol=0, atol=1e-10)
        for ax,key in zip(axes[0],('S','P')):
            # The CG1 + P0 sum is affine in each cell and has two traces at a face.
            endpoints = state[key][k][:, [0, -1]]
            segments = np.stack((edges, endpoints), axis=-1)
            ax.add_collection(LineCollection(segments, colors=colors[index % len(colors)],
                                             label=f'EG/EV, {n} cells', linewidths=1.2))
            ax.autoscale_view()
        axes[1,0].plot(t,rows['outlet_g'],label=f'{n} cells',lw=1.2)
    axes[0,0].plot(x,[reference.saturation(z,.5) for z in x],'k--',label='Entropy solution')
    axes[0,1].plot(x,[reference.pressure(z,.5) for z in x],'k--',label='Entropy solution')
    times=np.linspace(0,1,501)
    axes[1,0].plot(times,[reference.observations(z)['outlet_injected_phase_flux'] for z in times],'k--',label='Entropy solution')
    cases=receipt['records'];n=np.array([r['cells'] for r in cases])
    error=np.array([r['saturation_L1_at_half_time'] for r in cases])
    axes[1,1].loglog(n,error,'o-',label=r'Saturation $L^1$ error')
    axes[1,1].loglog(n,error[0]*n[0]/n,'k--',label=r'$O(h)$ guide')
    labels=[('(a) Saturation, t = 0.5','Reference position',r'$S_g$'),
            ('(b) Pressure, t = 0.5','Reference position','Water pressure'),
            ('(c) Gas breakthrough','Time','Outlet numerical gas mass flux'),
            ('(d) Mesh/time refinement','Number of cells','Error')]
    for ax,(title,xlabel,ylabel) in zip(axes.ravel(),labels):
        ax.set(title=title,xlabel=xlabel,ylabel=ylabel);ax.grid(alpha=.2);ax.legend(fontsize=6)
    fig.savefig(artifact,bbox_inches='tight');plt.close(fig)
    sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    evidence.write_text(json.dumps(dict(scope='explicit physical grain compliance, intact one-solid centered EG core flood versus independent entropy solution', passed=True, beta_s=receipt['explicit_beta_s'], fixed_damage=receipt['fixed_damage'], library_sha256=receipt['library_sha256'],artifact=str(artifact),artifact_sha256=sha(artifact),bindings={str(p):sha(p) for p in paths}),indent=2)+'\n')
    print(artifact)



if __name__=='__main__':main()
