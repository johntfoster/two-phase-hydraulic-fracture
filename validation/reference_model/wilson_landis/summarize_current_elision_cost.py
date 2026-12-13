"""Report observed calculation costs after current-growth field parity passes.

Both runs share hardware with other solves. These single-run measurements
do not establish an isolated speedup, fine-mesh compatibility or permission
to change the production application.
"""
from pathlib import Path
import argparse
import json
import re
import statistics

from verify_kgd_bracket_prefix import checked, sha


def parse_log(path):
    text = re.sub(r'\x1b\[[0-9;]*m', '', Path(path).read_text())
    assert 'Solve Converged!' in text
    iterations = re.findall(r'^\s*(\d+) Nonlinear \|R\| = ([0-9.eE+-]+)', text, re.M)
    assert iterations and [int(n) for n, _ in iterations] == list(range(len(iterations)))
    jacobians = [float(v) for v in re.findall(
        r'Computing Jacobian[^\n]*?\[\s*([0-9.]+) s\]', text)]
    assert len(jacobians) == int(iterations[-1][0]) and len(jacobians) > 1
    solving = re.findall(r'Finished Solving[^\n]*?\[\s*([0-9.]+) s\]', text)
    executing = re.findall(r'Finished Executing[^\n]*?\[\s*([0-9.]+) s\]', text)
    assert len(solving) == len(executing) == 1
    return dict(nonlinear_iterations=int(iterations[-1][0]),
                printed_residual_sequence=iterations,
                printed_jacobian_seconds=jacobians,
                first_jacobian_seconds=jacobians[0],
                later_jacobian_median_seconds=statistics.median(jacobians[1:]),
                later_jacobian_minimum_seconds=min(jacobians[1:]),
                later_jacobian_maximum_seconds=max(jacobians[1:]),
                total_printed_jacobian_seconds=sum(jacobians),
                solve_seconds=float(solving[0]), execution_seconds=float(executing[0]),
                residual_timer_coverage_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--parity', default='KGD-current-growth-elision-overlap-verification-r1')
    parser.add_argument('--name', default='KGD-current-growth-elision-observed-cost-r1')
    args = parser.parse_args()
    evidence = Path('validation/evidence/reference-model')
    output = evidence / (args.name + '.json')
    assert not output.exists()
    parity_path = evidence / (args.parity + '.json')
    parity = checked(parity_path)
    assert parity['passed'] and parity['all_six_physical_audits_passed']
    assert parity['matched_new_states_without_interpolation']
    assert parity['all_inherited_variables_and_masks_exact']
    cases = ['KGD-current-growth-elision-' + v + '-r1' for v in ('default', 'disabled')]
    assert parity['cases'] == cases
    rows = []
    paths = [Path(__file__), Path(__file__).with_name('verify_kgd_bracket_prefix.py'), parity_path]
    for case in cases:
        receipt = evidence / (case + '.json')
        run = checked(receipt)
        assert run['exit_code'] == 0 and run['all_ranks_library_verified']
        assert run['library_unchanged'] and run['shared_hardware_timing']
        assert run['parameters']['mpi_ranks'] == 1 and run['resource_guard'] is None
        assert {v['cpu'] for v in run['observed_rank_processes'].values()} == {8}
        log = Path('.agent-runtime/reference-model/wilson-landis') / case / (case + '.log')
        row = parse_log(log)
        row.update(case=case, elapsed_seconds=run['elapsed_seconds'],
                   loaded_library_sha256=run['library_sha256'])
        rows.append(row)
        paths += [receipt, log]
    assert rows[0]['loaded_library_sha256'] == rows[1]['loaded_library_sha256']
    ratios = {key: rows[1][key] / rows[0][key] for key in
              ('execution_seconds', 'solve_seconds', 'total_printed_jacobian_seconds',
               'later_jacobian_median_seconds')}
    result = dict(scope=__doc__, passed=True, cost_report_completed=True,
                  rows=rows, disabled_over_default_observed_cost_ratios=ratios,
                  printed_residual_sequences_equal=(rows[0]['printed_residual_sequence'] ==
                                                    rows[1]['printed_residual_sequence']),
                  shared_hardware_timing=True, timing_runs_per_variant=1,
                  isolated_timing_verified=False,
                  physical_field_parity_verified=True, performance_speedup_verified=False,
                  production_adoption_verified=False, fine_mesh_compatibility_verified=False,
                  full_KGD_agreement_verified=False,
                  bindings={str(p): sha(p) for p in paths})
    output.write_text(json.dumps(result, indent=2) + '\n')
    print(output)


if __name__ == '__main__':
    main()
