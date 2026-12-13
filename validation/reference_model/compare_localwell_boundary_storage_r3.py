"""Compare qualified clamped and moving-wall water states at equal injection."""
from pathlib import Path
import csv
import json
import sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from accepted_history_snapshot import require_closed_history_data, sha
from closed_history_input import input_deck
from verify_prepared_intrinsic_transfer import read
sys.path.insert(0,str(Path(__file__).resolve().parent/'wilson_landis'))
from circular_kgd_fields import basis


def source_pressure(case, time):
    E=Path('validation/evidence/reference-model')
    receipt=E/(case+'.json');run=json.loads(receipt.read_text())
    assert require_closed_history_data(run)
    p=run['parameters'];assert p['well_half_width']==.125 and p['quadrature_order']=='SEVENTH'
    field=Path('build/reference-model')/(case+'.e');f=read(field)
    selected=np.flatnonzero(abs(f['times']-time)<1e-12);assert len(selected)==1
    k=int(selected[0]);c=f['conn'];X=f['points'][c]
    q,w=np.polynomial.legendre.leggauss(4);normalization=integral=0.
    for i,xi in enumerate(q):
        for j,eta in enumerate(q):
            N,G,P,B=[v[0] for v in basis(xi,eta)]
            position=np.einsum('eni,n->ei',X,N)
            z=(position-3)/p['well_half_width'];inside=np.all(abs(z)<1,axis=1)
            source=np.where(inside,56.25*np.prod((1-z*z)**2,axis=1),0.)
            det=np.linalg.det(np.einsum('eni,nj->eij',X,G));assert np.all(det>0)
            pressure=f['nod']['pw'][k,c[:,:4]]@P+f['cell']['pressure_cell'][k]
            weight=source*det*w[i]*w[j]
            normalization+=float(weight.sum());integral+=float(weight@pressure)
    assert abs(normalization-1)<2e-14
    return integral/normalization*p['unit_scales_SI']['pressure'],normalization,[receipt,field,input_deck(run)]


def main():
    E=Path('validation/evidence/reference-model');out=E/'localwell-clamped-vs-moving-through0p1-r3.json'
    assert not out.exists()
    paths=[Path(__file__),Path('validation/reference_model/closed_history_input.py'),
           Path('validation/reference_model/wilson_landis/circular_kgd_fields.py')]
    cases=[('Clamped','pressure-work-compliant-skeleton-low-permeability-localwell-n48-t1-r1',
            'localwell-n48-water-t1-closed-storage-partition-r1','localwell-n48-stationary-ledger-audits-r2-execution'),
           ('Moving wall','localwell-n48-moving-boundary-water-through0p1-r1',
            'localwell-n48-moving-boundary-water-through0p1-r1-storage-r1',
            'localwell-n48-moving-boundary-water-through0p1-r1-audits-r1')]
    rows=[]
    for label,case,storage_name,qualification_name in cases:
        storage_path=E/(storage_name+'.json');qualification_path=E/(qualification_name+'.json')
        storage=json.loads(storage_path.read_text());qualification=json.loads(qualification_path.read_text())
        assert qualification['passed'] and qualification['case']==storage['case']==case
        for r in [storage,qualification]:
            for p,h in r['bindings'].items():assert sha(p)==h,p
        selected=[r for r in storage['records'] if abs(r['time_s']-.1)<1e-12];assert len(selected)==1
        row=dict(selected[0],boundary=label,case=case)
        pressure,norm,source_paths=source_pressure(case,.1)
        row.update(source_weighted_pressure_Pa=pressure,source_integral=norm)
        rows.append(row);paths.extend([storage_path,qualification_path,*source_paths])
    assert abs(rows[0]['reference_water_volume_increase_m2']/rows[1]['reference_water_volume_increase_m2']-1)<1e-10
    artifact=Path('build/reference-model/localwell-clamped-vs-moving-through0p1-r3')
    with artifact.with_suffix('.csv').open('x',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    fig,axes=plt.subplots(1,2,figsize=(11,4.8))
    colors=['#497b45','#d5a43a','#3879b6'];x=np.arange(2);positive=np.zeros(2);negative=np.zeros(2)
    for key,label,color in zip(['domain_volume_fraction','mineral_compression_fraction','water_compression_fraction'],
                             ['Domain expansion','Mineral compression','Water compression'],colors):
        values=100*np.array([r[key] for r in rows]);bottom=np.where(values>=0,positive,negative)
        axes[0].bar(x,values,bottom=bottom,width=.55,label=label,color=color)
        positive+=np.maximum(values,0);negative+=np.minimum(values,0)
    axes[0].set(xticks=x,xticklabels=[r['boundary'] for r in rows],ylabel='Share of added reference water volume (%)',
                ylim=(-1,140),title='(a) Net storage allocation')
    axes[0].legend(loc='upper center',bbox_to_anchor=(.5,1.02),ncol=1,fontsize=8,frameon=False)
    axes[0].text(1,101.5,'99.994% expansion',ha='center',fontsize=9)
    for offset,row,color in zip([-.18,.18],rows,['#777777','#bd6040']):
        values=np.array([row['source_weighted_pressure_Pa'],row['mean_pressure_Pa']])/1000
        axes[1].bar(x+offset,values,width=.34,label=row['boundary'],color=color)
        for xx,value in zip(x+offset,values):axes[1].text(xx,value*1.18,f'{value:.4g}',ha='center',fontsize=9)
    axes[1].set(xticks=x,xticklabels=['Finite-source average','Domain mean'],ylabel='Water pressure (kPa; log scale)',
                yscale='log',ylim=(.002,500),title='(b) Independently reconstructed pressure')
    axes[1].legend(frameon=False,fontsize=9)
    fig.suptitle('Exterior-boundary diagnostic at 0.1 s and equal injected volume',fontsize=13)
    fig.text(.5,.025,'Coarse mesh; not KGD or slit-conductance validation. Moving state: audited accepted prefix; full 1 s test incomplete.',ha='center',fontsize=8)
    fig.tight_layout(rect=(0,.075,1,.94))
    for suffix in ['.pdf','.png']:fig.savefig(artifact.with_suffix(suffix),dpi=180)
    plt.close(fig)
    paths.extend([artifact.with_suffix(s) for s in ['.csv','.pdf','.png']])
    result=dict(comparison_completed=True,scope=__doc__,records=rows,
        same_reference_water_volume_verified=True,
        source_pressure_ratio_clamped_over_moving=rows[0]['source_weighted_pressure_Pa']/rows[1]['source_weighted_pressure_Pa'],
        mean_pressure_ratio_clamped_over_moving=rows[0]['mean_pressure_Pa']/rows[1]['mean_pressure_Pa'],
        source_pressure_definition='Reference-volume average of CG1 plus cell pressure weighted by the identical normalized finite well source',
        mean_pressure_definition='Unweighted reference-volume mean; not inlet pressure',
        signed_storage_contributions_preserved=True,full_moving_T1_history_qualified=False,
        crack_propagation_or_opening_resolution_verified=False,manuscript_figure_added=False,
        artifacts=[str(artifact.with_suffix(s)) for s in ['.pdf','.png','.csv']],
        bindings={str(p):sha(p) for p in paths})
    out.write_text(json.dumps(result,indent=2)+'\n');print(out,result['source_pressure_ratio_clamped_over_moving'])


if __name__=='__main__':
    main()
