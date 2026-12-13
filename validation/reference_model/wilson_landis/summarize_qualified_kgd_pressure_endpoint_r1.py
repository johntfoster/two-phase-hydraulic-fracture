"""Report an audited KGD endpoint and measured kinematics at the same state.

A published vector-stroke midpoint is a graphical comparison, not exact
reference data or a validation tolerance. Broad startup footprints remain
in the original report and do not define a resolved full-history error.
"""
from pathlib import Path
import argparse,json
import numpy as np
from verify_kgd_bracket_prefix import checked,sha

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ['observables','kinematics','native','name']:parser.add_argument('--'+key,required=True)
    args=parser.parse_args();E=Path('validation/evidence/reference-model')
    paths=[Path(__file__)]+[E/(getattr(args,key)+'.json') for key in ['observables','kinematics','native']]
    obs,kin,native=[checked(path) for path in paths[1:]]
    case=obs['case'];assert obs['report_completed'] and obs['parameters']['beta_s']==0
    assert obs['parameters']['regime']=='toughness' and obs['parameters']['darcy_exponent']==8
    assert native['case']==case and native['exact_native_replay_verified'] and native['all_ranks_library_verified']
    assert kin['diagnostic_completed'] and len(kin['records'])==1
    strain=kin['records'][0];assert strain['case']==case and strain['damaged_grain_compliance']==0
    suite_path=E/(case+'-constraint-audits-r3-execution.json');suite=checked(suite_path)
    assert suite['passed'] and suite['physical_tolerances_unchanged'] and len(suite['stages'])==6
    paths.append(suite_path)
    for row in suite['stages']:
        assert row['exit_code']==0 and checked(row['receipt'])['passed'];paths.append(Path(row['receipt']))
    source=obs['source_pressure'];assert source['available']
    volume=obs['comparison_injected_volume'][-1]
    assert abs(source['abscissa'][-1]-volume)<1e-12
    assert strain['state']==len(obs['comparison_injected_volume'])-1
    assert abs(strain['normalized_time']-volume)<1e-12
    actual=source['actual'][-1];midpoint=source['source_center'][-1];halfwidth=source['source_half_stroke'][-1]
    assert actual==obs['inlet_pressure_over_sigma0'][-1]
    output=E/(args.name+'.json');assert not output.exists()
    report=dict(scope=__doc__,evaluation_completed=True,case=case,saved_state=strain['state'],
        normalized_volume=volume,normalized_pressure=actual,published_midpoint=midpoint,
        published_half_stroke_width=halfwidth,signed_relative_midpoint_difference=(actual-midpoint)/midpoint,
        inside_extracted_stroke=abs(actual-midpoint)<=halfwidth,
        maximum_sampled_F_minus_I_frobenius=strain['maximum_sampled_F_minus_I_frobenius'],
        quadratic_correction_over_maximum_linear_strain=strain['quadratic_correction_over_maximum_linear_strain'],
        all_six_physical_checks_and_exact_native_readback_passed=True,
        zero_damaged_grain_compliance=True,published_flow_correction_retained=True,
        only_reference_values_interpolated=True,saved_fields_interpolated=False,
        raw_full_history_midpoint_summary_is_not_a_validation_metric=True,
        observed_kinematic_correction_is_not_a_bound_on_coupled_pressure_error=True,
        mesh_time_or_isolated_strain_convergence_verified=False,full_KGD_agreement_verified=False,
        physical_opening_range_verified=False,bindings={str(path):sha(path) for path in paths})
    output.write_text(json.dumps(report,indent=2)+'\n');print(output,json.dumps({key:value for key,value in report.items() if key!='bindings'}),flush=True)
if __name__=='__main__':main()
