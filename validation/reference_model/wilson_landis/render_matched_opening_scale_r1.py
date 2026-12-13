"""Render the qualified joint small-opening path on matched accepted times.

The two scales share the reference mesh and normalized time history. The
material path also changes porosity, storage and mineral coefficients. This
is not an isolated strain test, a convergence rate, or complete KGD agreement.
"""
from pathlib import Path
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from circular_kgd_fields import Fields
from extract_graded_circular_kgd_profiles import tips
from verify_kgd_bracket_prefix import checked,sha


def main():
    E=Path('validation/evidence/reference-model')
    source=E/'KGD-eta0p01-vs0p005-growth-through0p51002-r1.json';comparison=checked(source)
    assert comparison['report_completed'] and comparison['identical_mesh_and_matched_saved_times']
    assert comparison['every_shorter_saved_state_compared'] and not comparison['states_or_fields_interpolated']
    records=[];paths=[Path(__file__),source,Path(__file__).with_name('circular_kgd_fields.py'),Path(__file__).with_name('extract_graded_circular_kgd_profiles.py')]
    for case in [comparison['coarse_case'],comparison['fine_case']]:
        f=Fields(case);suite=E/(case+'-constraint-audits-r3-execution.json');audit=checked(suite);assert audit['passed'] and len(audit['stages'])==6
        for row in audit['stages']:assert checked(row['receipt'])['passed']
        pressure=(f.global_values['pressure_continuous']+f.global_values['pressure_enrichment'])/f.p['sigma0']
        length=tips(f,.5);assert all(v is not None for v in length)
        records.append(dict(case=case,opening_scale=f.p['opening_scale'],normalized_volume=(f.times/f.p['time_scale']).tolist(),inlet_pressure_over_sigma0=pressure.tolist(),half_damage_reference_tip_over_ell0=(np.array(length)/f.p['ell0']).tolist(),all_six_physical_audits_passed=True))
        paths += [suite,f.receipt_path,f.exodus]
    np.testing.assert_allclose(records[0]['normalized_volume'],records[1]['normalized_volume'],rtol=1e-12,atol=1e-16)
    volume=np.array(records[0]['normalized_volume']);assert len(volume)==len(comparison['records'])==43
    signed_pressure=np.array(records[1]['inlet_pressure_over_sigma0'])-np.array(records[0]['inlet_pressure_over_sigma0'])
    signed_tip=np.array(records[1]['half_damage_reference_tip_over_ell0'])-np.array(records[0]['half_damage_reference_tip_over_ell0'])
    base=Path('build/reference-model/wilson-landis/KGD-joint-opening-scale-through0p51002-r1')
    assert not base.with_suffix('.pdf').exists() and not base.with_suffix('.png').exists()
    fig,axes=plt.subplots(1,3,figsize=(12.2,3.7),layout='constrained')
    for row,color,style in zip(records,['#0072B2','#D55E00'],['-','--']):
        label=rf"$\eta={row['opening_scale']:g}$"
        axes[0].plot(volume,row['inlet_pressure_over_sigma0'],color=color,linestyle=style,label=label)
        axes[1].plot(volume,row['half_damage_reference_tip_over_ell0'],color=color,linestyle=style,label=label)
    for key,label,color in [('EG_pressure','EG pressure','#0072B2'),('displacement_increment','Displacement increment','#D55E00'),('damage','Damage','#009E73'),('relative_volume_flux','Relative volume flux','#CC79A7')]:
        values=np.array([np.nan if r['metrics'][key]['relative_L2_difference'] is None else r['metrics'][key]['relative_L2_difference']*100 for r in comparison['records']])
        values[values<=0]=np.nan
        axes[2].semilogy(volume,values,color=color,label=label)
    axes[0].set_ylabel(r'Inlet pressure $p/\sigma_0$');axes[1].set_ylabel(r'Half-damage indicator $a/\ell_0$');axes[2].set_ylabel(r'Relative $L^2$ field difference (%)')
    titles=['(a) Pressure history','(b) Reference damage-tip history','(c) Nonzero field differences']
    for ax,title in zip(axes,titles):
        ax.set_title(title,fontsize=10);ax.set_xlabel('Normalized injected volume');ax.grid(alpha=.2);ax.legend(frameon=False,fontsize=8)
    fig.suptitle('Joint small-opening path: matched early history',fontsize=12)
    for extension in ['pdf','png']:fig.savefig(base.with_suffix('.'+extension),dpi=180)
    plt.close(fig)
    paths += [base.with_suffix('.pdf'),base.with_suffix('.png')]
    result=dict(scope=__doc__,report_completed=True,rendered=True,records=records,all_43_accepted_states_used=True,signed_pressure_difference_fine_minus_coarse=signed_pressure.tolist(),signed_tip_difference_fine_minus_coarse=signed_tip.tolist(),final_relative_field_differences=comparison['records'][-1]['metrics'],field_error_zero_or_undefined_not_drawn_on_log_axis=True,physical_crack_surface_opening_identified=False,late_KGD_pressure_gap_explained=False,convergence_rate_established=False,full_KGD_agreement_verified=False,canonical_manuscript_changed=False,bindings={str(p):sha(p) for p in paths})
    out=E/'KGD-eta0p01-vs0p005-observables-through0p51002-r1.json';assert not out.exists();out.write_text(json.dumps(result,indent=2)+'\n')
    print(out,'final normalized pressures',[r['inlet_pressure_over_sigma0'][-1] for r in records],'final tips',[r['half_damage_reference_tip_over_ell0'][-1] for r in records])


if __name__=='__main__':main()
