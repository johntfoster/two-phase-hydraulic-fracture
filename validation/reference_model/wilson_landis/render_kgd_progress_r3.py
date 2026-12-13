"""Render qualified KGD histories with explicit profile and convergence limits.

The published filled-stroke footprint is retained without treating its
near-origin vertical midpoint as a resolved pressure sample.
This standalone diagnostic does not replace manuscript figure bindings or
establish agreement. Published digitization, analytical references and computed
damage contours retain separate labels.
"""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from kgd_elastic_trace_reference import fields as elastic_fields

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def checked(p):
    r=json.loads(Path(p).read_text())
    for source,h in r['bindings'].items():assert sha(source)==h,source
    return r

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--report',required=True);parser.add_argument('--profiles',required=True)
    parser.add_argument('--audit-summary',required=True);parser.add_argument('--name',required=True)
    a=parser.parse_args();E=Path('validation/evidence/reference-model')
    paths=[E/(name+'.json') for name in [a.report,a.profiles,a.audit_summary]]
    r,p,audit=map(checked,paths);assert r['report_completed'] and audit['passed']
    assert r['case']==p['case']==audit['case']
    assert {v['label'] for v in audit['stages']}=={'common-damage','damage-history','mass','admissibility','work','matrix-storage'}
    for row in audit['stages']:
        path=Path(row['receipt']);gate=checked(path);assert gate['passed'] and gate['case']==r['case'];paths.append(path)
    fig,axes=plt.subplots(1,3,figsize=(13.2,4.1),layout='constrained')
    volume=np.asarray(r['comparison_injected_volume']);reference=r['analytical_same_volume_reference']
    ax=axes[0];ax.plot(volume,r['inlet_pressure_over_sigma0'],'o-',label='Finite model')
    ax.plot(volume,reference['pressure_over_sigma0'],'--',label='Inviscid KGD reference')
    published=r['source_pressure']
    if published['available']:
        x=np.asarray(published['abscissa']);y=np.asarray(published['source_center']);width=np.asarray(published['source_half_stroke'])
        ax.fill_between(x,y-width,y+width,color='.7',alpha=.25,label='Published stroke footprint; not point data')
    ax.set(xlabel=r'Normalized injected volume',ylabel=r'Inlet pressure / $\sigma_0$',title='(a) Pressure history')
    ax.legend(fontsize=7,loc='upper left')
    ax=axes[1]
    for threshold,values in p['reference_coordinate_tip_threshold_histories'].items():
        ax.plot(volume,values,'o-',label=rf'Computed $d={threshold}$ crossing')
    ax.plot(volume,reference['half_length'],'k--',label='Inviscid KGD reference')
    ax.set(xlabel='Normalized injected volume',ylabel='Reference half-length',title='(b) Damage-contour growth')
    ax.legend(fontsize=7)
    ax=axes[2];parameters=r['parameters'];eta=parameters['opening_scale']
    length=reference['half_length'][-1];pressure=reference['pressure_over_sigma0'][-1]*parameters['sigma0']
    traces=p['endpoint_diagnostic']['traces']
    # Fixed-height traces are compared at the same height and injected volume.
    chosen=[min(traces,key=lambda row:abs(row['reference_y']-height)) for height in [1.,2.]]
    heights=set()
    for row in chosen:
        height=row['reference_y']
        if height in heights:continue
        heights.add(height);x=np.asarray(row['reference_x']);selected=x<=max(12.,2*length)
        line=ax.plot(x[selected],np.asarray(row['comparison_uy'])[selected],label=rf'Finite model, $Y={height:g}$')[0]
        exact=elastic_fields(x[selected],height,length,pressure,parameters['Eprime'],parameters['nu'])['uy']/eta
        ax.plot(x[selected],exact,'--',color=line.get_color(),label=rf'KGD elastic trace, $Y={height:g}$')
    ax.set(xlabel='Reference along-crack coordinate',ylabel=r'$u_y/\eta$',title='(c) Endpoint height traces')
    ax.legend(fontsize=7)
    for ax in axes:ax.grid(alpha=.2)
    available=[v['target_half_length'] for v in p['target_profiles'] if v['available']]
    missing=[v['target_half_length'] for v in p['target_profiles'] if not v['available']]
    status='Target profiles unavailable: '+', '.join(f'{v:g}' for v in missing) if missing else 'Target profiles attained; convergence requires separate checks'
    fig.suptitle('KGD progress diagnostic — '+status+'\nHeight traces are not physical crack-surface openings',fontsize=10)
    base=Path('build/reference-model/wilson-landis')/a.name
    out=E/(a.name+'.json');assert not out.exists() and not base.with_suffix('.pdf').exists()
    fig.savefig(base.with_suffix('.pdf'));fig.savefig(base.with_suffix('.png'),dpi=150);plt.close(fig)
    paths += [Path(__file__),Path(__file__).with_name('kgd_elastic_trace_reference.py'),base.with_suffix('.pdf'),base.with_suffix('.png')]
    record=dict(scope=__doc__,render_completed=True,case=r['case'],artifacts=[str(base.with_suffix(s)) for s in ['.pdf','.png']],
        all_six_physical_checks_passed=True,
        damage_constraint_work_accounted=audit.get('damage_constraint_work_accounted',False),
        original_short_run_work_passed=audit.get('original_short_run_work_passed',True),available_target_lengths=available,unavailable_target_lengths=missing,
        panel_labels=['(a) Pressure history','(b) Damage-contour growth','(c) Endpoint height traces'],
        physical_crack_surfaces_identified=False,temporal_convergence_established=False,
        KGD_agreement_verified=False,canonical_manuscript_figure_replaced=False,
        published_vector_midpoints_plotted_as_resolved_pressures=False,
        bindings={str(p):sha(p) for p in paths})
    out.write_text(json.dumps(record,indent=2)+'\n');print(out,flush=True)

if __name__=='__main__':main()
