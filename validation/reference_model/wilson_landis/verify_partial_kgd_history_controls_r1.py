"""Verify continuation-input guards and truthful partial-history range reporting.

Use actual qualified histories. The checks create no nonlinear prediction
and do not qualify a future KGD continuation or its numerical agreement.
"""
from pathlib import Path
import json,math,re
import numpy as np
from compare_completed_kgd_observables_r2 import pressure_volume_range_covered
from compare_joint_startup_scales import section
from verify_kgd_bracket_prefix import checked,sha

def main():
    E=Path('validation/evidence/reference-model')
    full_path=E/'KGD-toughness-continued-profile-t3p51002-r1-qualified-observables-r1.json'
    full=checked(full_path);qualification_path=E/'KGD-full-toughness-range-qualified-r1.json';qualification=checked(qualification_path)
    assert qualification['original_six_physical_audits_and_fresh_native_readback_passed'] and qualification['case']==full['case']
    curve_path=Path('references/data/wilson-landis-published-curves/fig6-toughness-pressure-8.csv')
    curve=np.genfromtxt(curve_path,delimiter=',',names=True)['volume']
    volumes=np.asarray(full['comparison_injected_volume']);tail=volumes[volumes>.2127430834960937]
    assert len(tail)>1 and tail[-1]==volumes[-1]
    assert pressure_volume_range_covered(volumes,curve)
    assert not pressure_volume_range_covered(tail,curve)
    assert tail[-1]>=curve[-1], 'This is the end-only false-positive control.'
    partial_path=E/'KGD-partial-history-observable-control-r1.json';partial=checked(partial_path)
    original_path=E/'KGD-fine-qualified-through0p272743-observables-r1.json';original=checked(original_path)
    assert partial['report_completed'] and partial['native_history_may_begin_at_a_loaded_state']
    assert not partial['complete_published_pressure_volume_range_covered']
    assert partial['unloaded_displacement_reference']['time']==0
    assert partial['inlet_pressure_over_sigma0'][-1]==original['inlet_pressure_over_sigma0'][-1]
    assert partial['accepted_volume_interval'][0]>0
    config_path=E/'KGD-partial-native-late-window-input-control-r2-input.json';config=checked(config_path)
    assert config['source_all_six_audits_and_exact_native_decode_verified']
    assert config['unloaded_reference_verified'] and config['source_native_counter_is_explicit']
    assert config['inherited_output_records']==3 and config['native_output_history_is_partial']
    assert not config['application_executed']
    deck=Path(config['deck']);text=deck.read_text();p=config['parameters']
    clock=float(re.search(r'^  timestep_tolerance = (.*)$',text,re.M)[1])
    assert clock==p['timestep_tolerance'] and clock>=16*math.ulp(p['end']) and clock/p['time_scale']<1e-12
    assert '  num_steps =' not in section(text,'Executioner') and '    reset_dt = false' in text
    assert p['nl_abs_tol']==1e-12 and '  nl_abs_tol = 1e-12' in text
    assert '    type = SimplePredictor' in text and 'KGDSavedStatePredictor' not in text
    check_log=Path('.agent-runtime/KGD-partial-native-late-window-input-control-r2-check-input.log')
    clean=re.sub(r'\x1b\[[0-9;]*m','',check_log.read_text());assert clean.rstrip().endswith('Syntax OK')
    paths=[Path(__file__),Path(__file__).with_name('compare_completed_kgd_observables_r2.py'),Path(__file__).with_name('continue_partial_kgd_native_r2.py'),full_path,qualification_path,curve_path,partial_path,original_path,config_path,deck,check_log,E/'KGD-late-time-sync-floor-r1.json',E/'KGD-unloaded-profile-reference-controls-r1.json']
    output=E/'KGD-partial-history-and-native-window-controls-r1.json';assert not output.exists()
    output.write_text(json.dumps(dict(scope=__doc__,passed=True,
        full_qualified_history_source=full['case'],full_accepted_history_records=len(volumes),
        partial_analysis_history_records=len(tail),full_and_partial_share_last_accepted_volume=float(volumes[-1]),
        full_reference_interval_covered=True,partial_reference_interval_covered=False,
        old_end_only_test_would_falsely_label_partial_coverage=True,
        loaded_history_observable_endpoint_pressure_matches_full_history_exactly=True,
        loaded_history_uses_original_unloaded_displacement_reference=True,
        inherited_native_output_records=3,source_native_checkpoint=config['source_native_checkpoint'],
        late_window_target=p['end']/p['time_scale'],late_window_absolute_sync_tolerance=clock,
        endpoint_sync_rule='max(existing tolerance,16 ULP of target)',
        original_nonlinear_and_physical_acceptance_tolerances_unchanged=True,
        MOOSE_syntax_check_passed=True,new_nonlinear_solve_performed=False,
        later_window_physical_qualification=False,full_KGD_agreement_verified=False,
        physical_opening_range_verified=False,bindings={str(path):sha(path) for path in paths}),indent=2)+'\n')
    print(output,len(volumes),len(tail),clock,flush=True)
if __name__=='__main__':main()
