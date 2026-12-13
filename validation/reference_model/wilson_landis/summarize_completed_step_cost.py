"""Read reported timers from the final completed increment of qualified runs.

Timer sums describe shared-hardware observations. The remainder includes
unseparated costs; it is not a measurement of direct factorization alone.
"""
from pathlib import Path
import argparse
import json
import re

from audit_kgd_with_constraint_work_r3 import checked, sha


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cases', nargs='+')
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    evidence = Path('validation/evidence/reference-model')
    output = evidence / (args.name + '.json')
    assert not output.exists()
    paths = [Path(__file__)]
    records = []
    for case in args.cases:
        application = evidence / (case + '.json')
        audits = evidence / (case + '-constraint-audits-r3-execution.json')
        app = checked(application)
        assert app['exit_code'] == 0 and app['all_ranks_library_verified']
        assert checked(audits)['passed']
        log = Path('.agent-runtime/reference-model/wilson-landis') / case / (case + '.log')
        text = re.sub(r'\x1b\[[0-9;]*m', '', log.read_text())
        starts = list(re.finditer(r'^Time Step .+', text, re.MULTILINE))
        assert starts
        block = text[starts[-1].start():]
        assert 'Solve Converged!' in block

        def timers(label):
            pattern = re.escape(label) + r'[^\n]*?\[\s*([0-9.]+) s\]'
            return [float(t) for t in re.findall(pattern, block)]

        jacobian = timers('Computing Jacobian')
        residual = timers('Computing Residual')
        solve = timers('Finished Solving')
        norms = re.findall(r'^\s*(\d+) Nonlinear \|R\| = (\S+)', block, re.MULTILINE)
        assert len(solve) == 1 and norms
        updates = int(norms[-1][0])
        assert len(jacobian) == updates and len(residual) >= updates + 1
        remainder = solve[0] - sum(jacobian) - sum(residual)
        assert solve[0] > 0 and remainder >= 0
        records.append(dict(case=case, step=starts[-1].group(),
            nonlinear_updates=updates, final_printed_residual=float(norms[-1][1]),
            jacobian_call_seconds=jacobian, residual_call_seconds=residual,
            solve_seconds=solve[0], jacobian_seconds=sum(jacobian),
            residual_seconds=sum(residual), unattributed_seconds=remainder,
            jacobian_fraction=sum(jacobian)/solve[0],
            residual_fraction=sum(residual)/solve[0],
            cold_first_jacobian_included=True,
            observed_linear_iteration_indices=sorted(set(int(i) for i in
                re.findall(r'^\s*(\d+) Linear \|R\|', block, re.MULTILINE)))))
        paths += [application, audits, log]
    result = dict(scope=__doc__, diagnostic_completed=True, records=records,
        physical_equations_changed=False, new_solver_experiment=False,
        factorization_cost_separately_measured=False,
        general_speedup_established=False,
        bindings={str(p): sha(p) for p in paths})
    with output.open('x') as stream:
        stream.write(json.dumps(result, indent=2) + '\n')
    print(output)


if __name__ == '__main__':
    main()
