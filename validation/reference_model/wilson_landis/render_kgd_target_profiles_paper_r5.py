"""Render coarse KGD profiles and the qualified fine target25 at a shared reference height.

Keep displacement traces at declared reference heights. The source does not
specify that height, so these plotted discrepancies cannot certify physical
surface-opening agreement. No missing target state is synthesized.
"""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from kgd_reference import toughness_solution
from kgd_elastic_trace_reference import fields as elastic_fields


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def checked(p):
    d = json.loads(Path(p).read_text())
    for file, digest in d.get('bindings', {}).items():
        assert sha(file) == digest, file
    return d


def discrepancy(x, u, source):
    selected = (x >= source['x'][0]) & (x <= source['x'][-1])
    assert np.count_nonzero(selected) >= 2
    xx = x[selected]
    yy = np.interp(xx, source['x'], source['upper_face_displacement'])
    width = np.interp(xx, source['x'], source['half_stroke_width'])
    delta = u[selected]-yy
    norm = float(np.trapezoid(yy*yy, xx))
    error = float(np.trapezoid(delta*delta, xx))
    return dict(source_overlap=[float(xx[0]),float(xx[-1])],
        maximum_absolute_plotted_difference=float(np.max(abs(delta))),
        relative_plotted_L2_difference=None if norm == 0 else float(np.sqrt(error/norm)),
        maximum_excess_outside_plotted_stroke=float(np.max(np.maximum(abs(delta)-width,0))),
        source_curve_interpolated_within_range=True, saved_states_interpolated=False,
        source_sampling_height_known=False, physical_opening_agreement_verified=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--profiles', required=True)
    parser.add_argument('--audit-summary', required=True)
    parser.add_argument('--name', required=True)
    parser.add_argument('--fine-profiles', required=True)
    parser.add_argument('--fine-audit-summary', required=True)
    parser.add_argument('--eligibility-only', action='store_true')
    a = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    out = E/(a.name+'.json')
    assert not out.exists()
    profile_path, audit_path = [E/(n+'.json') for n in [a.profiles,a.audit_summary]]
    profile, audit = checked(profile_path), checked(audit_path)
    assert audit['passed'] and profile['case'] == audit['case']
    rows = {r['label']:r for r in audit['stages']}
    assert set(rows) == {'common-damage','damage-history','mass','admissibility','work','matrix-storage'}
    paths = [Path(__file__), profile_path, audit_path]
    for row in rows.values():
        g = checked(row['receipt'])
        assert g['passed'] and g['case'] == audit['case'] and row['exit_code'] == 0
        paths.append(Path(row['receipt']))
    run_path = E/(audit['case']+'.json')
    run = checked(run_path)
    p = run['parameters']
    assert run['exit_code'] == 0 and run['all_ranks_library_verified']
    assert p['beta_s'] == 0 and p['ell0'] == 1 and p['darcy_exponent'] == 8
    assert p['regime'] in ['toughness','viscosity'] and p['printed_trace']
    paths.append(run_path)
    fine_profile_path = E/(a.fine_profiles+'.json')
    fine_audit_path = E/(a.fine_audit_summary+'.json')
    fine_profile, fine_audit = checked(fine_profile_path), checked(fine_audit_path)
    assert fine_audit['passed'] and fine_profile['case'] == fine_audit['case']
    assert {r['label'] for r in fine_audit['stages']} == set(rows)
    paths += [fine_profile_path, fine_audit_path]
    for fine_stage in fine_audit['stages']:
        assert fine_stage['exit_code'] == 0 and checked(fine_stage['receipt'])['passed']
        paths.append(Path(fine_stage['receipt']))
    fine_run_path = E/(fine_profile['case']+'.json')
    fine_run = checked(fine_run_path)
    assert fine_run['exit_code'] == 0 and fine_run['all_ranks_library_verified']
    for key in ['G','K','K_s','Gc','ell_s','reference_solid_fraction','beta_s','water_bulk','opening_scale','time_scale','printed_trace','apparent_viscosity_geometry']:
        assert fine_run['parameters'][key] == p[key], key
    assert p['spacing'] == .5 and fine_run['parameters']['spacing'] == .2
    fine_owner_path = E/'KGD-fine-first-target25-prefix-qualification-r1-owner-execution.json'
    fine_owner = checked(fine_owner_path)
    assert fine_owner['passed'] and fine_owner['qualified_case'] == fine_profile['case']
    paths += [fine_run_path, fine_owner_path]
    from kgd_single_water_input_reduction import reduction
    paths.append(Path(__file__).with_name('kgd_single_water_input_reduction.py'))
    reductions = []
    for case_name in [audit['case'], fine_audit['case']]:
        reduced, extra = reduction(case_name)
        reductions.append(reduced)
        paths += extra
    fine_targets = {r['target_half_length']: r for r in fine_profile['target_profiles']}
    assert fine_targets[25.]['available'] and not fine_targets[50.]['available'] and not fine_targets[75.]['available']
    fine_measurements = []
    targets = profile['target_profiles']
    assert [r['target_half_length'] for r in targets] == [25.,50.,75.]
    available = [r['target_half_length'] for r in targets if r['available']]
    result = dict(scope=__doc__, case=audit['case'], available_target_lengths=available,
        unavailable_target_lengths=[r['target_half_length'] for r in targets if not r['available']],
        render_eligible=bool(available), render_completed=False,
        physical_crack_surfaces_identified=False, source_sampling_height_explicit=False,
        full_KGD_agreement_verified=False, canonical_manuscript_figure_replaced=False)
    if a.eligibility_only:
        result.update(eligibility_check_completed=True, bindings={str(p):sha(p) for p in paths})
        out.write_text(json.dumps(result,indent=2)+'\n')
        print(out, result['render_eligible'], flush=True)
        return
    assert available, 'No requested stage has been attained; do not render an empty model comparison.'
    root = Path('references/data/wilson-landis-published-curves')
    metadata = root/'published-curves.json'
    source = json.loads(metadata.read_text())
    pdf = Path('references/pdfs/wilson-landis-2016-phase-field-modeling-hydraulic-fracture-journal.pdf')
    assert sha(pdf) == source['source_pdf_sha256']
    paths += [metadata,pdf,Path(__file__).with_name('kgd_reference.py'),
        Path(__file__).with_name('kgd_elastic_trace_reference.py')]
    if p['regime'] == 'toughness':
        certificate = E/'KGD-elastic-height-trace-reference-r1.json'
        assert checked(certificate)['passed']
        paths.append(certificate)
    plt.rcParams.update({'font.size':7.5,'axes.titlesize':7.5,'axes.labelsize':7.5,'xtick.labelsize':7,'ytick.labelsize':7})
    fig, axes = plt.subplots(1,3,figsize=(7.2,3.5))
    fig.subplots_adjust(left=.08,right=.965,bottom=.25,top=.83,wspace=.34)
    measurements = []
    for index, (ax,row) in enumerate(zip(axes,targets)):
        target = row['target_half_length']
        path = root/f"fig7-{p['regime']}-{target:g}.csv"
        data = np.genfromtxt(path,delimiter=',',names=True)
        assert np.all(np.diff(data['x']) > 0) and np.all(data['half_stroke_width'] >= 0)
        paths.append(path)
        ax.plot(data['x'],data['upper_face_displacement'],'k--',lw=1.4,label='Published phase field')
        ax.fill_between(data['x'],data['upper_face_displacement']-data['half_stroke_width'],
            data['upper_face_displacement']+data['half_stroke_width'],color='k',alpha=.1)
        title = f'({chr(97+index)}) Target half-length {target:g}'
        if not row['available']:
            ax.text(.5,.55,'Computed stage unavailable',ha='center',transform=ax.transAxes)
            ax.set_title(title)
        else:
            heights = sorted(set([p['spacing'],1.,2.]))
            entries = []
            for height in heights:
                traces = [t for t in row['traces'] if t['reference_y'] == height]
                assert len(traces) == 1
                trace = traces[0]
                x = np.asarray(trace['reference_x'])
                u = np.asarray(trace['comparison_uy_increment'])
                ax.plot(x,u,label=rf'Coarse, $Y={height:g}$')
                entries.append(dict(reference_height=height,
                    total_minus_increment_maximum=float(np.max(abs(np.asarray(trace['comparison_uy'])-u))),
                    **discrepancy(x,u,data)))
            if p['regime'] == 'toughness':
                # The analytical state uses the same injected volume, without
                # fitting either pressure or length to the computed profile.
                physical_volume=row['comparison_injected_volume']*p['opening_scale']
                ref=toughness_solution(np.array([physical_volume]),p)
                length=float(ref['length'][0]);pressure=float(ref['pressure'][0])*p['sigma0']
                height=1.
                exact=elastic_fields(x,height,length,pressure,p['Eprime'],p['nu'])['uy']/p['opening_scale']
                ax.plot(x,exact,':',color='0.45',label='Elastic (coarse volume)')
            if index == 0:
                fine_row = fine_targets[25.]
                fine_entries = []
                for height in [fine_run['parameters']['spacing'], 1., 2.]:
                    fine_trace = next(t for t in fine_row['traces'] if t['reference_y'] == height)
                    xx = np.asarray(fine_trace['reference_x'])
                    yy = np.asarray(fine_trace['comparison_uy_increment'])
                    fine_entries.append(dict(reference_height=height, **discrepancy(xx, yy, data)))
                    if height == 1.:
                        ax.plot(xx, yy, '-.', color='#984ea3', lw=1.5, label=r'Fine, $Y=1$')
                fine_measurements.append(dict(target_half_length=25., actual_half_length=fine_row['actual_half_length'],
                    selected_accepted_state=fine_row['selected_accepted_state'], comparison_time=fine_row['comparison_time'],
                    comparison_injected_volume=fine_row['comparison_injected_volume'],
                    length_mismatch=fine_row['length_mismatch'], height_comparisons=fine_entries))
                ax.set_title(title+f"\nCoarse {row['actual_half_length']:.3f}; fine {fine_row['actual_half_length']:.3f}")
            else:
                ax.set_title(title+f"\nCoarse $d=0.5$ length {row['actual_half_length']:.4f}")
            measurements.append(dict(target_half_length=target,
                selected_accepted_state=row['selected_accepted_state'],
                actual_half_length=row['actual_half_length'],length_mismatch=row['length_mismatch'],
                comparison_time=row['comparison_time'],height_comparisons=entries))
        ax.set(xlim=(0,100),xlabel=r'$X/\ell_0$',ylabel='Normalized displacement' if index==0 else '')
        ax.grid(alpha=.2)

    handles,labels=axes[0].get_legend_handles_labels()
    fig.legend(handles,labels,loc='lower center',bbox_to_anchor=(.5,.01),ncol=3,fontsize=7,frameon=False)
    base = Path('build/reference-model/wilson-landis')/a.name
    assert not base.with_suffix('.pdf').exists() and not base.with_suffix('.png').exists()
    fig.savefig(base.with_suffix('.pdf'))
    fig.savefig(base.with_suffix('.png'),dpi=160)
    plt.close(fig)
    paths += [base.with_suffix('.pdf'),base.with_suffix('.png')]
    result.update(render_completed=True,artifacts=[str(base.with_suffix(s)) for s in ['.pdf','.png']],
        all_requested_profiles_available=len(available)==3,measurements=measurements,
        fine_measurements=fine_measurements,fine_available_target_lengths=[25.],fine_unavailable_target_lengths=[50.,75.],
        common_reference_height_mesh_comparison=1.,exact_stage_matched=False,
        single_water_input_reductions=reductions,
        source_figure=7,source_physical_pdf_page=21,
        source_filled_stroke_is_not_a_statistical_confidence_interval=True,
        bindings={str(p):sha(p) for p in paths})
    out.write_text(json.dumps(result,indent=2)+'\n')
    print(out, flush=True)


if __name__ == '__main__':
    main()
