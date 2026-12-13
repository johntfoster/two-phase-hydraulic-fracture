"""Locate the failed strict damage-field match without changing its gate."""
from pathlib import Path
import json
import re

import numpy as np
from verify_kgd_bracket_prefix import checked, sha
from verify_unused_gradient_coupled_parity import read
from circular_kgd_fields import Fields
from extract_graded_circular_kgd_profiles import tips


def main():
    E = Path('validation/evidence/reference-model')
    names = ['KGD-fine-four-rank-first-accepted-prefix-r1', 'KGD-fine-late-linear-backtracking-to0p292743-r2']
    parity_path = E / 'KGD-late-backtracking-qualified-step-comparison-r1.json'
    parity = checked(parity_path)
    assert not parity['passed'] and parity['all_six_physical_checks_and_exact_native_readbacks_passed']
    paths = [Path(__file__), parity_path]
    fields, runs, iterations = [], [], {}
    for name in names:
        path = E / (name + '.json')
        run = checked(path)
        assert run['exit_code'] == 0 and run['all_ranks_library_verified']
        f, field_path = read(name)
        fields.append(f)
        runs.append(run)
        if name == names[0]:
            log = E / 'KGD-first-four-rank-accepted-state-snapshot-r1.json'
            snapshot = checked(log)
            iterations[name] = dict(final_update=snapshot['actual_Newton_updates'], final_norm=snapshot['final_projected_residual'])
        else:
            log = Path('.agent-runtime/reference-model/wilson-landis') / name / (name + '.log')
            text = re.sub(r'\x1b\[[0-9;]*m', '', log.read_text())
            rows = re.findall(r'^\s*(\d+) Nonlinear \|R\| = ([0-9.eE+-]+)', text, re.M)
            assert rows
            iterations[name] = dict(final_update=int(rows[-1][0]), final_norm=float(rows[-1][1]))
        paths.extend([path, field_path, log])
    left, right = fields
    delta = right['nodal']['d'][-1] - left['nodal']['d'][-1]
    selected = abs(delta) > parity['absolute_solution_gate']
    worst = int(np.argmax(abs(delta)))
    full = Fields(names[0])
    tip = float(tips(full, .5)[-1])
    paths.extend([Path(__file__).with_name('circular_kgd_fields.py'),
                  Path(__file__).with_name('extract_graded_circular_kgd_profiles.py')])
    record = dict(scope=__doc__, diagnostic_completed=True,
        strict_solution_parity_passed=False, strict_absolute_field_gate=parity['absolute_solution_gate'],
        original_physical_audits_passed_for_both=True, newton_iterations=iterations,
        maximum_damage_difference=float(abs(delta[worst])), maximum_node=worst,
        maximum_node_reference_position=left['points'][worst].tolist(),
        maximum_node_baseline_damage=float(left['nodal']['d'][-1, worst]),
        maximum_node_candidate_damage=float(right['nodal']['d'][-1, worst]),
        maximum_node_preceding_accepted_damage=float(left['nodal']['d'][-2, worst]),
        nodes_above_strict_gate=int(selected.sum()),
        affected_reference_coordinate_minimum=left['points'][selected].min(axis=0).tolist(),
        affected_reference_coordinate_maximum=left['points'][selected].max(axis=0).tolist(),
        affected_baseline_damage_range=[float(left['nodal']['d'][-1, selected].min()),
                                       float(left['nodal']['d'][-1, selected].max())],
        baseline_reference_half_damage_tip=tip,
        maximum_damage_difference_for_reference_x_at_or_behind_tip=float(
            np.max(abs(delta[left['points'][:, 0] <= tip]))),
        pressure_difference=parity['solution_differences']['nodal/pw'],
        ux_difference=parity['solution_differences']['nodal/ux'],
        uy_difference=parity['solution_differences']['nodal/uy'],
        natural_residual_tolerance_cause_proven=False,
        production_solver_promoted=False, isolated_runtime_speedup_verified=False,
        full_KGD_validation=False, bindings={str(path): sha(path) for path in paths})
    output = E / 'KGD-late-backtracking-strict-field-tail-diagnostic-r1.json'
    assert not output.exists()
    output.write_text(json.dumps(record, indent=2) + '\n')
    print(output, 'tip', tip, 'wake difference', record['maximum_damage_difference_for_reference_x_at_or_behind_tip'])


if __name__ == '__main__':
    main()
