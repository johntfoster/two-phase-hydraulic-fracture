"""Plot audited accepted-prefix openings separately from mesh and flow widths.

Candidate sides remain unaccepted. Sampling-window flux is a diagnostic, not
the total section flux or a verified slit conductance. No propagation or
physical-opening resolution claim follows from this plot.
"""
import argparse
import hashlib
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--case',required=True)
    parser.add_argument('--gate-prefix',required=True)
    parser.add_argument('--opening',required=True)
    parser.add_argument('--flow',required=True)
    parser.add_argument('--name',required=True)
    args=parser.parse_args();E=Path('validation/evidence/reference-model')
    output=E/(args.name+'.json');assert not output.exists()
    paths=[Path(__file__)]
    def record(name):
        path=E/(name+'.json');data=json.loads(path.read_text())
        for name,digest in data['bindings'].items():assert sha(name)==digest,name
        paths.append(path);return data
    source=record(args.case)
    assert source['accepted_history_snapshot'] and source['snapshot_capture_passed']
    for suffix in ('domain-r1','mass-r1','constrained-work-r1','fluid-work-r1','fluid-constraint-work-r1'):
        gate=record(args.gate_prefix+suffix)
        assert gate['passed'] and gate['case']==args.case
    opening=record(args.opening);flow=record(args.flow)
    assert opening['case']==flow['case']==args.case and flow['phases']==['w']
    assert opening['grain_compliance_choice']==flow['grain_compliance_choice']=='physical'
    assert opening['beta_s']==flow['beta_s']==source['parameters']['material']['beta_s']
    scales=source['parameters']['unit_scales_SI'];L=scales['length'];T=scales['time']
    records=[];profiles=[]
    for r in opening['records']:
        assert not r['physical_side_identification_accepted'] and not r['advancing_tip_matched']
        distance=r['own_tip_distance']['requested_current_distance'];pair={}
        for kind in ('sampling_window','candidate_opening'):
            found=[v for v in flow['records'] if v['interval_kind']==kind and v['time']==r['time'] and
                   v['own_tip_distance']['requested_current_distance']==distance]
            assert len(found)==1;pair[kind]=found[0]
        broad=pair['sampling_window'];inside=pair['candidate_opening']
        geom=r['candidate_opening_current_geometry']
        assert abs(inside['profile']['geometry']['opening']-geom['opening'])<1e-14
        total=broad['profile']['integrated']['relative_volume_flux'][0]
        within=inside['profile']['integrated']['relative_volume_flux'][0]
        assert total>0 and 0<within<total
        diagnostics=broad['phase_diagnostics'][0]
        localization=r['excess_normal_strain_localization']
        records.append(dict(time_seconds=r['time']*T,current_distance_behind_tip_m=distance*L,
            primary_candidate_opening_m=geom['opening']*L,
            candidate_opening_range_m=[v*L for v in r['candidate_opening_range']],
            current_normal_spacing_m=geom['current_spacing_median']*L,
            effective_elements_across_candidate=geom['effective_current_elements'],
            opening_strain_90_percent_width_m=float(np.ptp(localization['span_5_95']))*L,
            water_flux_90_percent_width_m=float(np.ptp(diagnostics['volume_flux_localization']['span_5_95']))*L,
            velocity_gradient_90_percent_width_m=float(np.ptp(diagnostics['velocity_gradient_localization']['span_5_95']))*L,
            relative_water_flux_in_candidate_m2_per_s=within*L**2/T,
            relative_water_flux_in_sampling_window_m2_per_s=total*L**2/T,
            relative_flux_fraction_outside_candidate=1-within/total,
            physical_sides_accepted=False,slit_assumptions_verified=False))
        profiles.append((broad,inside))
    assert len(records)==5 and len({r['time_seconds'] for r in records})==1
    fig,axes=plt.subplots(2,2,figsize=(10,7.5),layout='constrained')
    x=np.array([r['current_distance_behind_tip_m'] for r in records])*1e6
    a=np.array([r['primary_candidate_opening_m'] for r in records])*1e6
    ranges=np.array([r['candidate_opening_range_m'] for r in records])*1e6
    ax=axes[0,0]
    ax.errorbar(x,a,yerr=np.stack([a-ranges[:,0],ranges[:,1]-a]),fmt='o-',capsize=3,label='Opening candidate and fit range')
    ax.plot(x,[r['current_normal_spacing_m']*1e6 for r in records],'s--',label='Deformed normal element spacing')
    ax.set_yscale('log');ax.set_ylabel('Length (µm)');ax.set_title('(a) Opening and element spacing')
    ax.legend(fontsize=8)
    ax=axes[0,1]
    ax.plot(x,[r['opening_strain_90_percent_width_m']*1e6 for r in records],'o-',label='Positive excess opening strain')
    ax.plot(x,[r['water_flux_90_percent_width_m']*1e6 for r in records],'s-',label='Relative water flux')
    ax.plot(x,[r['velocity_gradient_90_percent_width_m']*1e6 for r in records],'^-',label='Velocity gradient magnitude')
    ax.set_ylabel('Width carrying 90% (µm)');ax.set_title('(b) Localization in the sampling window');ax.legend(fontsize=8)
    ax=axes[1,0]
    for distance,(broad,inside) in zip(x,profiles):
        samples=broad['profile']['samples']
        ax.plot([s['coordinate']*L*1e6 for s in samples],
                [s['relative_velocity'][0]*L/T*1e3 for s in samples],label=f'{distance:g} µm behind tip')
    ax.set_xlabel('Current normal coordinate (µm)');ax.set_ylabel('Along-crack relative velocity (mm/s)')
    ax.set_title('(c) Water velocity across the sampling window');ax.legend(fontsize=7)
    ax=axes[1,1]
    ax.plot(x,[100*r['relative_flux_fraction_outside_candidate'] for r in records],'o-')
    ax.set_ylim(99,100.05);ax.set_ylabel('Relative window flux outside candidate (%)')
    ax.set_title('(d) Flow outside the opening candidate')
    for ax in (axes[0,0],axes[0,1],axes[1,1]):ax.set_xlabel('Current distance behind existing tip (µm)')
    for ax in axes.flat:ax.grid(alpha=.2)
    fig.suptitle(f'Physical water, {records[0]["time_seconds"]*1000:g} ms: unresolved opening diagnostics\n'
        'Physical sides unaccepted; no reference-tip advance; no slit-conductance validation',fontsize=12)
    base=Path('build/reference-model')/args.name
    pdf=base.with_suffix('.pdf');png=base.with_suffix('.png')
    assert not pdf.exists() and not png.exists()
    fig.savefig(pdf);fig.savefig(png,dpi=150);plt.close(fig)
    paths += [pdf,png]
    result=dict(passed=True,scope=__doc__,case=args.case,records=records,
        pdf=str(pdf),png=str(png),active_manuscript_figure_replaced=False,
        physical_opening_range_verified=False,reference_tip_growth_verified=False,
        snapshot_mass_and_work_gates_passed=True,SI_scales=scales,
        bindings={str(p):sha(p) for p in paths})
    with output.open('x') as f:f.write(json.dumps(result,indent=2)+'\n')
    print(output,flush=True)


if __name__=='__main__':main()
