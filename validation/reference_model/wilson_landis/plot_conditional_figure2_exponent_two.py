"""Render the conditional reconstruction separately from manuscript figures."""
from pathlib import Path
import argparse
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from fixed_strip_explicit_grain import sha
from identify_fixed_strip_cutoff import profile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case')
    parser.add_argument('--name',required=True)
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    receipt = E/(args.case+'.json')
    run = json.loads(receipt.read_text())
    assert run['passed'] and run['open_profile_is_holdout']
    for path,digest in run['bindings'].items():
        assert sha(path) == digest,path
    base = Path('build/reference-model')/args.name
    output = E/(args.name+'.json')
    assert not output.exists() and not base.with_suffix('.pdf').exists()
    fig,axes = plt.subplots(1,2,figsize=(10,4.2))
    paths = [Path(__file__),receipt]
    for ax,row,letter in zip(axes,run['records'],['a','b']):
        panel = row['panel']
        samplepath = Path('build/reference-model/wilson-landis')/args.case/(panel+'_profile_0001.csv')
        samples = np.genfromtxt(samplepath,delimiter=',',names=True)
        x = samples['x']+samples['disp']-100-row['opening']/2
        ax.plot(x,samples['q'],color='#007c60',lw=1.7,label='MOOSE: conditional n=2')
        published_path = Path('references/data/wilson-landis-published-curves')/('fig2-'+panel+'-flux.csv')
        published = np.genfromtxt(published_path,delimiter=',',names=True)
        ax.plot(published['x'],published['value'],'k--',lw=1.2,label='Digitized published curve')
        grid = np.linspace(-10,10,2001)
        old = dict(h=.25,opening=row['opening'],permeability=.001,scaled=True,critical_stretch=1.002)
        ax.plot(grid,profile(old,grid),color='#777777',ls=':',lw=1.5,label='Existing n=4 reconstruction')
        ax.set(xlim=(-10,10),ylim=(0,None),xlabel=r'Current normal coordinate $x/\ell_0$',
               ylabel=r'Relative volume flux $q/q_*$',
               title=f'({letter}) '+('Nearly closed' if panel=='closed' else 'Open')+f"; a/ell0={row['opening']:g}")
        ax.grid(alpha=.2)
        paths += [samplepath,published_path]
    axes[0].legend(fontsize=8,loc='upper right')
    fig.suptitle('Wilson–Landis Figure 2: conditional parameter reconstruction',fontsize=12)
    fig.text(.5,.025,fr"n=2; cutoff $\lambda_c={run['closed_only_fitted_cutoff']:.6f}$ fitted to (a) only. Panel (b) is held out. Source inputs remain unidentified.",
             ha='center',fontsize=9)
    fig.tight_layout(rect=(0,.06,1,.95))
    fig.savefig(base.with_suffix('.pdf'))
    fig.savefig(base.with_suffix('.png'),dpi=160)
    plt.close(fig)
    paths += [base.with_suffix('.pdf'),base.with_suffix('.png')]
    output.write_text(json.dumps(dict(passed=True,scope=__doc__,case=args.case,
        artifact=str(base.with_suffix('.pdf')),conditional_reconstruction_only=True,
        open_profile_is_holdout=True,canonical_manuscript_figures_changed=False,
        exact_source_recovery_verified=False,bindings={str(p):sha(p) for p in paths}),indent=2)+'\n')
    print(output,flush=True)


if __name__ == '__main__':
    main()
