"""Measure finite-reservoir end effects with an independent periodic reference."""
from pathlib import Path
import hashlib,json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    evidence=Path('validation/evidence/reference-model');records=[];bindings={}
    source=Path('references/data/wilson-landis-published-curves/fig11-orientation-errors.csv')
    markers=np.genfromtxt(source,delimiter=',',names=True);bindings[str(source)]=digest(source)
    for p,q,repeat in ((1,0,96),(2,1,48),(1,1,68)):
        case=f'orientation-printed-p{p}q{q}-a0p01024-repeat{repeat}-width4'
        natural=evidence/(case+'-taylor-hood-reference.json');periodic=evidence/(case+'-taylor-hood-periodic-reference.json')
        a,b=[json.loads(path.read_text()) for path in (natural,periodic)]
        for path,r in ((natural,a),(periodic,b)):
            bindings[str(path)]=digest(path)
            assert r['relative_power_defect']<1e-6 and r['maximum_Q1_continuity_residual']<1e-12
            for file,value in r['bindings'].items():assert digest(Path(file))==value
        assert a['parameters']==b['parameters'] and b['periodic']
        records.append(dict(case=case,angle=a['parameters']['angle_degrees'],natural_flow=a['reference_mean_flow'],periodic_flow=b['reference_mean_flow'],EG_flow=a['moose_EG_mean_flow'],
            periodic_relative_natural_change_percent=100*(b['reference_mean_flow']/a['reference_mean_flow']-1)))
    for r in records:
        for method in ('natural','periodic','EG'):r[method+'_error_percent_vs_aligned']=100*(r[method+'_flow']/records[0][method+'_flow']-1)
        if r['angle']:
            points=markers[abs(markers['angle']-r['angle'])<.02];point=points[np.argmin(abs(points['aperture']-.01024))]
            assert abs(point['aperture']-.01024)<1e-12;r['published_error_percent_vs_aligned']=float(point['error_percent'])
    fig,axes=plt.subplots(1,2,figsize=(11,4.7),layout='constrained');x=np.arange(2)
    for shift,key,label in ((-.25,'published','Published markers'),(0,'EG','MOOSE EG, finite reservoirs'),(.25,'periodic','Independent periodic Q2/Q1')):
        axes[0].bar(x+shift,[r[key+'_error_percent_vs_aligned'] for r in records[1:]],width=.25,label=label)
    axes[1].bar(x,[r['periodic_relative_natural_change_percent'] for r in records[1:]],width=.5)
    for ax in axes:ax.set_xticks(x,['26.57°','45°']);ax.set_xlabel('Mesh orientation');ax.grid(axis='y',alpha=.2);ax.axhline(0,color='k',lw=.5)
    axes[0].set(title='Figure 11: discrepancy after removing reservoir ends',ylabel='Flow difference from aligned mesh (%)');axes[0].legend(fontsize=8)
    axes[1].set(title='Same Q2/Q1 reference: boundary sensitivity',ylabel='Periodic flow relative to finite-reservoir flow (%)')
    fig.suptitle('Printed-stress orientation reference at opening / ell0 = 0.01024')
    fig.supxlabel('Identical prescribed opening and physical coefficients. Periodic pressure fluctuation with mean gradient −1.\nIndependent diagnostic; production remains EG and the complete published geometry remains unmatched.',fontsize=8)
    target=Path('build/reference-model/wilson-landis/figure-11-periodic-reference-labeled.pdf');fig.savefig(target);plt.close(fig)
    output=dict(scope='Independent natural versus periodic boundary reference on the same prescribed geometry; no new active discretization or full source reproduction',cases=records,bindings=bindings,
        reference_source_archive=json.loads(Path('.agent-runtime/orientation-reference-source-archive.json').read_text()),
        periodic_reference_driver_sha256=digest(Path('validation/reference_model/wilson_landis/orientation_taylor_hood_reference.py')),
        artifact=str(target),artifact_sha256=digest(target),driver_sha256=digest(Path(__file__)))
    (evidence/'figure-11-periodic-reference-labeled.json').write_text(json.dumps(output,indent=2)+'\n');print(target)


if __name__=='__main__':main()
