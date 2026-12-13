"""Distinguish coupled KGD retries from a displacement/damage-only preparation."""
from pathlib import Path
import json
import re
from measure_live_solver_bottlenecks_r1 import sha

E = Path('validation/evidence/reference-model')
source = E/'KGD-and-physical-static-solver-observation-20261211-r1.json'
observation = json.loads(source.read_text())
for path,digest in observation['bindings'].items():
    assert sha(path) == digest, path
fine_config_path = E/'KGD-fine-second-recovery-to0p51002-r1-input.json'
coarse_config_path = E/'KGD-coarse-fine-history-through0p272743-r1.json'
fine_scale = json.loads(fine_config_path.read_text())['parameters']['time_scale']
coarse_scale = json.loads(coarse_config_path.read_text())['parameters']['time_scale']
assert fine_scale > 0 and fine_scale == coarse_scale
records = {row['owner']:row for row in observation['records']}
fine = records['KGD-fine-second-recovery-r1']
coarse = records['KGD-matched-mesh-through0p471434-r1']
static = records['moving-water-normal8-energy-globalized-r4']
log = re.sub(r'\x1b\[[0-9;]*m','',Path(fine['snapshots']['log']).read_text())
blocks = re.split(r'(?=^Time Step \d+,)',log,flags=re.M)
failed = [block for block in blocks if 'Solve failed, cutting timestep.' in block]
assert len(failed) == 1
assert 'DIVERGED_PC_FAILED' in failed[0] and 'FACTOR_OTHER' in failed[0]
assert 'DIVERGED_FUNCTION_DOMAIN iterations 24' in failed[0]
assert any(step['counter']==17 and not step['converged'] for step in fine['steps'])
assert static['solved_variables'] == ['ux','uy','d']
assert static['new_accepted_steps'] == 0 and static['saved_rows'] == 1
assert static['accepted_static_search_updates'] > 0
assert static['non_descent_accepted_static_updates'] == 0
assert static['non_decreasing_accepted_static_updates'] == 0
output = E/'KGD-and-static-splitting-scope-assessment-20261211-r2.json'
assert not output.exists()
result = dict(scope=__doc__, assessment_completed=True,
    original_observation=str(source),
    KGD_fine=dict(new_accepted_steps=fine['new_accepted_steps'],
        latest_saved_normalized_volume=fine['last_saved_time']/fine_scale,
        most_recent_physically_qualified_normalized_volume=.47143448974609375,
        accepted_new_steps_Newton_updates=[step['nonlinear_residuals'][-1][0] for step in fine['steps'] if step['converged']],
        failed_time_step_counter=17, actual_factorization_failure_preserved=True,
        subsequent_function_domain_failure_iterations=24, timestep_cutback_observed=True,
        retry_is_not_an_accepted_state=True, requested_window_completed=False),
    KGD_coarse=dict(new_accepted_steps=coarse['new_accepted_steps'],
        latest_saved_normalized_volume=coarse['last_saved_time']/coarse_scale,
        accepted_Newton_updates=[step['nonlinear_residuals'][-1][0] for step in coarse['steps'] if step['converged']],
        full_physical_native_audits_still_required=True),
    physical_static=dict(solved_variables=static['solved_variables'],
        pressure_and_saturation_prescribed=True, mobile_phase_mass_and_momentum_not_solved=True,
        flow_splitting_cannot_change_this_solved_problem=True,
        accepted_numerical_time_steps=0,
        accepted_energy_search_updates=static['accepted_static_search_updates'],
        observed_negative_pore_trial_messages=static['negative_pore_trial_messages'],
        observed_domain_rejection_messages=static['rejected_residual_domain_trials'],
        summed_search_cuts=static['summed_static_backtracking_cuts'],
        relative_merit_decrease=static['static_merit_relative_decrease'],
        original_equilibrium_qualified=False,
        negative_trial_states_not_accepted_physical_states=True),
    interpretation=dict(
        linear_preonly_one_update_does_not_measure_factorization_cost_or_conditioning=True,
        labeled_completed_timers_are_not_total_or_exclusive_wall_time=True,
        rejected_domain_trials_are_a_measured_static_search_cost=True,
        actual_KGD_factorization_failure_must_not_be_dismissed_as_a_linear_iteration_issue=True,
        Newton_projection_and_Hessian_indefiniteness_not_distinguished=True,
        operator_splitting_speedup_not_established=True,
        current_bounded_solve_must_reach_its_actual_terminal_or_acceptance_state=True),
    next_discriminating_check_if_static_attempt_fails=(
        'At a frozen existing static state, compare the unprojected Newton energy work, '
        'the bound-projected work and a verified positive-curvature direction. This '
        'distinguishes a Hessian direction problem from loss of descent on projection '
        'before choosing another numerical globalization. Preserve the original '
        'energy, pore domain, displacement and damage gates. Fluid splitting has no '
        'rows to act on in this static problem.'),
    full_goal_complete=False, physical_opening_gate9_verified=False,
    physical_or_nonlinear_acceptance_changed=False, new_solver_or_solve_started=False,
    bindings={str(path):sha(path) for path in [source,Path(__file__),fine_config_path,coarse_config_path]})
output.write_text(json.dumps(result,indent=2)+'\n')
print(output)
