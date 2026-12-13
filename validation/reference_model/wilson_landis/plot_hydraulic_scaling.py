"""Plot paired sampled differences for the coupled hydraulic startup family."""
from pathlib import Path
import argparse
import json

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import NullLocator

from verify_circular_kgd_mass import sha


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('comparison');p.add_argument('--name',required=True);a=p.parse_args()
    data_path=Path('validation/evidence/reference-model')/(a.comparison+'.json')
    data=json.loads(data_path.read_text());assert all(sha(p)==h for p,h in data['bindings'].items())
    out=Path('validation/evidence/reference-model')/(a.name+'.json');pdf=Path('build/reference-model/wilson-landis')/(a.name+'.pdf')
    assert not out.exists() and not pdf.exists()
    selected=[r for r in data['adjacent_differences'] if abs(r['scales'][1]*2-r['scales'][0])<1e-14]
    x=np.array([r['scales'][0] for r in selected]);records=[]
    fig,axes=plt.subplots(1,3,figsize=(8,3.2),layout='constrained')
    for ax,key,label,panel in zip(axes,['u_increment','pressure_total','q'],
        ['Displacement increment','Total water pressure','Relative volume flux'],'abc'):
        y=np.array([r['quantities'][key]['maximum_absolute_difference'] for r in selected])
        ax.loglog(x,y,'o-',label='Computed')
        ax.loglog(x,y[-1]*x/x[-1],'--',color='.45',label=r'$\propto\eta$ guide')
        ax.set(xlabel=r'Opening scale $\eta$',ylabel='Maximum sampled difference')
        ax.set_title(f'({panel}) {label}',fontsize=10)
        ax.set_xticks(x)
        ax.set_xticklabels(['1',r'$1/2$',r'$1/4$',r'$1/8$'])
        ax.xaxis.set_minor_locator(NullLocator())
        ax.grid(alpha=.2);ax.legend(fontsize=8)
        records.append(dict(quantity=key,scales=x.tolist(),differences=y.tolist(),adjacent_ratios=(y[1:]/y[:-1]).tolist()))
    fig.suptitle('Coupled hydraulic limit: two accepted comparison advances',fontsize=11)
    fig.savefig(pdf);plt.close(fig)
    out.write_text(json.dumps(dict(scope=__doc__,comparison=a.comparison,records=records,
        artifact=str(pdf),propagation_convergence_or_source_figure_agreement=False,
        bindings={str(p):sha(p) for p in [Path(__file__),data_path,pdf]}),indent=2)+'\n')
    print(pdf)


if __name__=='__main__':main()
