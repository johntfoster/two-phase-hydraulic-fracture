"""Compare trace conventions with identical fixed-opening geometry and inputs."""
from pathlib import Path
import hashlib
import json
import re

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    evidence=Path('validation/evidence/reference-model')
    runtime=Path('.agent-runtime/reference-model/wilson-landis/orientation')
    published_path=Path('references/data/wilson-landis-published-curves/fig11-orientation-errors.csv')
    published=np.genfromtxt(published_path,delimiter=',',names=True)
    records=[]
    for p,q,repeat in [(1,0,96),(2,1,48),(1,1,68)]:
        suffix=f'p{p}q{q}-a0p01024-repeat{repeat}-width4'
        names=['orientation-'+suffix,'orientation-printed-'+suffix]
        runs=[];bindings=[];inputs=[]
        for name in names:
            rp=evidence/(name+'.json');ap=evidence/(name+'-mass-work.json')
            run=json.loads(rp.read_text());audit=json.loads(ap.read_text())
            assert run['exit_code']==0 and run['library_unchanged_during_run']
            assert audit['receipt_sha256']==digest(rp)
            assert audit['relative_energy_balance_defect']<1e-5
            ip=runtime/(name+'.i');assert digest(ip)==run['input_sha256']
            text=ip.read_text()
            text=re.sub(r'^    file = .*$', '    file = SAME_GEOMETRY',text,flags=re.M)
            text=text.replace('    wilson_landis_trace_form = printed_one_third\n','')
            text=text.replace('    bulk_coefficient = fracture_flow_bulk_coefficient_w\n','')
            inputs.append(text);runs.append(run)
            bindings.append({'receipt':str(rp),'receipt_sha256':digest(rp),
                             'audit':str(ap),'audit_sha256':digest(ap)})
        assert inputs[0]==inputs[1],suffix
        assert runs[0]['mesh_sha256']==runs[1]['mesh_sha256']
        assert not runs[0]['parameters'].get('printed_trace',False)
        assert runs[1]['parameters']['printed_trace']
        old,new=[r['mean_reference_flow'] for r in runs]
        records.append({'angle':runs[1]['parameters']['angle_degrees'],
                        'legacy_flow':old,'printed_flow':new,
                        'relative_flow_change':new/old-1,'bindings':bindings,
                        'identical_mesh_and_other_input':True})
    for row in records:
        row['legacy_orientation_error_percent']=100*(row['legacy_flow']/records[0]['legacy_flow']-1)
        row['printed_orientation_error_percent']=100*(row['printed_flow']/records[0]['printed_flow']-1)
        if row['angle']:
            source=published[np.isclose(published['angle'],row['angle'],atol=.01)&
                             np.isclose(published['aperture'],.01024,rtol=0,atol=1e-12)]
            assert len(source)==1
            row['published_orientation_error_percent']=float(source[0]['error_percent'])
    fig,axes=plt.subplots(1,2,figsize=(10,4.5),layout='constrained')
    angles=[r['angle'] for r in records]
    axes[0].plot(angles,[100*r['relative_flow_change'] for r in records],'o-')
    axes[0].set(xlabel='Channel angle (degrees)',ylabel='Flow change (%)',title='Printed stress relative to retained legacy stress')
    for key,label,marker in [('legacy_orientation_error_percent','Retained deviatoric benchmark','o-'),
                             ('printed_orientation_error_percent','Printed one-third trace','s-')]:
        axes[1].plot(angles,[r[key] for r in records],marker,label=label)
    axes[1].plot(angles,[r.get('published_orientation_error_percent',0) for r in records],'x--',label='Published markers')
    axes[1].set(xlabel='Channel angle (degrees)',ylabel='Flow difference from aligned case (%)',title='Figure 11: opening a / ℓ₀ = 0.01024')
    for ax in axes:ax.axhline(0,color='k',lw=.7);ax.grid(alpha=.2)
    axes[1].legend(fontsize=8)
    fig.suptitle('Same finite solid, EG pressure, Q2 displacement and mesh; only benchmark trace convention changes')
    fig.supxlabel('Finite reservoirs, h / ℓ₀ = 0.25, half-width 4. Neither trace resolves the full published comparison; mesh convergence remains open.',fontsize=8)
    artifact=Path('build/reference-model/wilson-landis/figure-11-printed-trace-comparison-labeled.pdf')
    fig.savefig(artifact);plt.close(fig)
    result={'scope':'Audited same-geometry trace comparison at one exact published opening; no complete Figure11 or active intrinsic closure verification claim',
            'records':records,'published_marker_sha256':digest(published_path),
            'artifact':str(artifact),'artifact_sha256':digest(artifact),'driver_sha256':digest(__file__)}
    (evidence/'figure-11-printed-trace-comparison-labeled.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps([{k:v for k,v in r.items() if k!='bindings'} for r in records],indent=2))


if __name__=='__main__':
    main()
