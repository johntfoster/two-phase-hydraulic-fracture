"""Plot equilibrated line-seed damage separately from the initial solver guess."""
from pathlib import Path
import argparse
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from circular_fixed_crack import sha
from rectangular_circular_mesh import quarter_disk
from verify_prepared_pressure_history import fields


def main():
    p = argparse.ArgumentParser(description=__doc__);p.add_argument('--name',required=True)
    args=p.parse_args();E=Path('validation/evidence/reference-model')
    out=E/(args.name+'.json');artifact=Path('build/reference-model/wilson-landis')/(args.name+'.pdf')
    runtime=Path('.agent-runtime/reference-model/wilson-landis')/args.name
    assert not out.exists() and not artifact.exists() and not runtime.exists();runtime.mkdir(parents=True)
    fig,axes=plt.subplots(1,2,figsize=(10.5,5.2));fig.subplots_adjust(left=.09,right=.98,bottom=.27,wspace=.3)
    bindings={};records=[]
    for a in [5,10]:
        case=f'circular-crack-preparation-a{a}-h0p2-R30-m8-r1'
        source=E/(case+'.json');run=json.loads(source.read_text());assert run['exit_code']==0
        for suffix in ['phase-r1','work-r2' if a==5 else 'work-r1']:
            audit=E/(f'circular-crack-preparation-a{a}-h0p2-R30-m8-'+suffix+'.json')
            d=json.loads(audit.read_text());assert d['passed'];bindings[str(audit)]=sha(audit)
        assert all(sha(path)==h for path,h in run['bindings'].items())
        mesh=runtime/f'a{a}.msh';points,cells,_=quarter_disk(mesh,a+4.,4.,30.,round((a+4.)/.2),20,24)
        assert sha(mesh)==next(v for k,v in run['bindings'].items() if k.endswith('/disk.msh'))
        field=Path('build/reference-model/wilson-landis')/(case+'.e');times,nod=fields(field,points)
        corners=np.unique(cells[:,:4]);selected=corners[(abs(points[corners,1])<1e-10)&(points[corners,0]>=a-2)&(points[corners,0]<=a+6)]
        selected=selected[np.argsort(points[selected,0])];s=points[selected,0]-a
        current=nod['d'][-1,selected];initial=nod['d'][0,selected]
        axes[0].plot(s,current,'o-',ms=3,label=f'Prepared a = {a}')
        axes[1].plot(s,current-initial,'o-',ms=3,label=f'a = {a}')
        records.append(dict(half_length=a,minimum_change=float(np.min(current-initial)),maximum_change=float(np.max(current-initial))))
        for path in [source,mesh,field]:bindings[str(path)]=sha(path)
    s=np.linspace(-2,6,200);axes[0].plot(s,np.exp(-np.maximum(s,0)/2),'k--',label='Exponential solver guess')
    for ax in axes:ax.axvline(0,color='gray',lw=.8);ax.grid(alpha=.25);ax.legend(fontsize=8);ax.set_xlabel('Distance from prescribed tip, x - a')
    axes[0].set(title='(a) Initial equilibrated damage',ylabel='Damage d',ylim=(-.02,1.05))
    axes[1].set(title='(b) Adjustment before physical loading',ylabel='Prepared damage - solver guess')
    fig.suptitle('Finite-model zero-pressure crack preparation')
    fig.text(.5,.035,'Same material, h = 0.2, R = 30 and eight exterior modes; damage one on the prescribed line.\n'
        'The exponential field is a numerical guess. Irreversible physical history begins after preparation.\n'
        'Both initial states pass independent damage and mechanical-work checks.\n'
        'These profiles do not establish a propagation pressure or reproduce a source figure.',ha='center',fontsize=8)
    fig.savefig(artifact);plt.close(fig)
    for path in [Path(__file__),Path(__file__).with_name('verify_prepared_pressure_history.py'),Path(__file__).with_name('rectangular_circular_mesh.py')]:bindings[str(path)]=sha(path)
    out.write_text(json.dumps(dict(scope=__doc__,records=records,bindings=bindings,artifact=str(artifact),artifact_sha256=sha(artifact),source_figure_adoption=False),indent=2)+'\n')
    print(out,records,flush=True)


if __name__=='__main__':main()
