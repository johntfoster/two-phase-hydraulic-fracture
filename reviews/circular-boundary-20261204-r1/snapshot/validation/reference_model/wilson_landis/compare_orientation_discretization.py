"""Compare independent Taylor–Hood and audited EG on fixed orientation fixtures."""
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
    published=np.genfromtxt(source,delimiter=',',names=True);bindings[str(source)]=digest(source)
    for printed in (False,True):
        cases=[]
        for p,q,repeat in ((1,0,96),(2,1,48),(1,1,68)):
            name=f'orientation-{"printed-" if printed else ""}p{p}q{q}-a0p01024-repeat{repeat}-width4'
            path=evidence/(name+'-taylor-hood-reference.json');r=json.loads(path.read_text());bindings[str(path)]=digest(path)
            assert r['parameters'].get('printed_trace',False)==printed
            assert r['relative_power_defect']<1e-6 and r['maximum_Q1_continuity_residual']<1e-12
            for key,value in r['bindings'].items():assert digest(Path(key))==value
            cases.append(r)
        for case in cases:
            case['reference_error_percent_vs_aligned']=100*(case['reference_mean_flow']/cases[0]['reference_mean_flow']-1)
            case['EG_error_percent_vs_aligned']=100*(case['moose_EG_mean_flow']/cases[0]['moose_EG_mean_flow']-1)
            angle=case['parameters']['angle_degrees']
            if angle:
                values=published[abs(published['angle']-angle)<.02];i=np.argmin(abs(values['aperture']-.01024))
                assert abs(values['aperture'][i]-.01024)<1e-12
                case['published_error_percent_vs_aligned']=float(values['error_percent'][i])
        records.append(dict(printed_trace=printed,cases=cases))
    fig,axes=plt.subplots(1,2,figsize=(11,4.8),layout='constrained');x=np.arange(2);printed=records[1]['cases'][1:]
    for shift,key,label in ((-.25,'published_error_percent_vs_aligned','Published markers'),(0,'EG_error_percent_vs_aligned','MOOSE EG, printed stress'),(.25,'reference_error_percent_vs_aligned','Independent Q2/Q1, printed stress')):
        axes[0].bar(x+shift,[c[key] for c in printed],width=.25,label=label)
    for record in records:
        values=record['cases'][1:]
        axes[1].plot(x,[100*c['EG_relative_reference_difference'] for c in values],'o-',
            label='Printed trace' if record['printed_trace'] else 'Retained deviatoric trace')
    for ax in axes:
        ax.set_xticks(x,['26.57°','45°']);ax.set_xlabel('Mesh orientation');ax.axhline(0,color='k',lw=.5);ax.grid(axis='y',alpha=.2);ax.legend(fontsize=8)
    axes[0].set(title='Figure 11: remaining source discrepancy',ylabel='Flow difference from aligned mesh (%)')
    axes[1].set(title='Same fixed geometry: EG versus Q2/Q1',ylabel='EG flow relative to independent Q2/Q1 (%)')
    fig.suptitle('Orientation diagnostic at opening / ell0 = 0.01024')
    fig.supxlabel('Finite pressure reservoirs and prescribed Q1 opening embedded in Q2. Independent reference uses natural mass balance; EG includes its pressure-reservoir penalty.\nProduction remains EG. These tests do not reproduce the complete published aperture sweep.',fontsize=8)
    target=Path('build/reference-model/wilson-landis/figure-11-discretization-reference-labeled.pdf');fig.savefig(target);plt.close(fig)
    result=dict(scope='Independent fixed-geometry flow discretization and reservoir-enforcement diagnostic; not a second active application discretization or full Figure11 reproduction',
        opening=.01024,cases=records,bindings=bindings,
        interpretation='Differences combine the pressure space and reservoir mass enforcement. They do not isolate the constant enrichment alone, and they do not identify the remaining geometry/closure mismatch with the published problem.',
        independent_reference_source_sha256=digest(Path('validation/reference_model/wilson_landis/orientation_taylor_hood_reference.py')),
        helper_sha256={str(p):digest(p) for p in [Path('validation/reference_model/verify_fracture_transport.py'),Path('validation/reference_model/wilson_landis/verify_orientation.py')]},
        artifact=str(target),artifact_sha256=digest(target),driver_sha256=digest(Path(__file__)))
    (evidence/'figure-11-discretization-reference-labeled.json').write_text(json.dumps(result,indent=2)+'\n')
    print(target)


if __name__=='__main__':main()
