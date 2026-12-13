"""Read explicitly qualified known-step replays without relabeling their stage.

Extended-precision material evaluation is inherited unchanged. This adapter
changes only the metadata eligibility check for a real solved replay.
"""
from pathlib import Path

from circular_kgd_fields import Fields
from verify_circular_control_mass_precision import ExtendedFields
from verify_kgd_bracket_prefix import checked, sha


class ReplayExtendedFields(ExtendedFields):
    def __init__(self, case):
        evidence = Path('validation/evidence/reference-model')
        run = checked(evidence / (case + '.json'))
        assert run['exit_code'] == 0 and run['all_ranks_library_verified']
        p = run['parameters']
        assert p['stage'] == 'known_accepted_step_replay'
        assert p['beta_s'] == 0 and p['grain_compliance_choice'] == 'explicit_zero'
        assert p['known_target_guess_only'] and not p['new_physical_prediction']
        assessment = checked(evidence / (case + '-independent-field-assessment-r1.json'))
        assert assessment['passed'] and assessment['actual_nonzero_step_replayed']
        assert assessment['all_independent_initial_field_DOFs_and_solution_scalars_exact']
        assert assessment['all_target_field_arrays_and_solution_scalars_exact']
        assert not assessment['physical_tolerances_changed']
        Fields.__init__(self, case)
        assert len(self.times) == 2 and self.times[1] > self.times[0]
        assert abs(self.times[-1] - p['end']) < 1e-10
        assert sha(self.exodus) == run['bindings'][str(self.exodus)]
        reference = checked(evidence / (case + '-selected-initial-state-r1.json'))
        assert reference['passed'] and reference['source_is_qualified']
        assert reference['selected_time'] == self.times[0]
        # Select the original loaded-initial-field comparison rows in the auditor.
        # This audit-only source selector does not change the actual receipt.
        self.p = dict(self.p, restart_from=reference['selected_state_case'])
