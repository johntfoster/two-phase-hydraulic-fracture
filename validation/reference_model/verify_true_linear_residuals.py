"""Check completed outer solves using their monitored true residuals.

Use the declared relative and absolute tolerances without accepting the
recursive Krylov estimate as a substitute. A successful application exit
alone does not pass this gate. Optionally require the reduced-field partition
diagnostic from the application-local preconditioner.
"""
from pathlib import Path
import argparse
import hashlib
import json
import re


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case')
    parser.add_argument('--name', required=True)
    parser.add_argument('--require-reduced-split', action='store_true')
    args = parser.parse_args()
    evidence = Path('validation/evidence/reference-model')
    receipt = evidence/(args.case+'.json')
    run = json.loads(receipt.read_text())
    output = evidence/(args.name+'.json')
    assert not output.exists()
    assert run['exit_code'] == 0 and run['all_ranks_library_verified']
    sha = lambda path: hashlib.sha256(Path(path).read_bytes()).hexdigest()
    for path, digest in run['bindings'].items():
        assert sha(path) == digest, path
    params = run['parameters']
    relative, absolute = params['ksp_rtol'], params['ksp_atol']
    assert relative == 1e-11 and absolute == 1e-16
    log = Path('.agent-runtime/reference-model')/args.case/(args.case+'.log')
    text = re.sub(r'\x1b\[[0-9;]*m', '', log.read_text())
    pattern = re.compile(r'(\d+) KSP unpreconditioned resid norm ([\deE+.-]+) '
                         r'true resid norm ([\deE+.-]+) \|\|r\(i\)\|\|/\|\|b\|\| ([\deE+.-]+)')
    solves, rows = [], []
    for line in text.splitlines():
        match = pattern.search(line)
        if match:
            rows.append(match.groups())
        if 'Linear solve converged due to' in line:
            assert rows and int(rows[0][0]) == 0
            initial = float(rows[0][2])
            last = rows[-1]
            gate = max(absolute, relative*initial)
            true = float(last[2])
            solves.append(dict(iterations=int(last[0]), initial_true_residual=initial,
                               final_true_residual=true, applicable_gate=gate,
                               true_residual_over_gate=true/gate,
                               final_recursive_residual=float(last[1]),
                               reported_reason=line.strip(), passed=true <= gate))
            rows = []
    assert solves and not rows, 'Require complete monitored converged solves.'
    partitions = [dict(full=int(a), inactive=int(b), fields=int(c)) for a, b, c in
                  re.findall(r'VI field split: full=(\d+) inactive=(\d+) fields=(\d+) partition=complete', text)]
    if args.require_reduced_split:
        assert partitions and all(0 < p['inactive'] <= p['full'] for p in partitions)
        assert any(p['inactive'] < p['full'] for p in partitions), 'No active constraints exercised.'
    passed = all(row['passed'] for row in solves)
    paths = [Path(__file__), receipt, log]
    output.write_text(json.dumps(dict(scope=__doc__, case=args.case, passed=passed,
        relative_gate=relative, absolute_gate=absolute, solves=solves,
        reduced_partitions=partitions, reduced_partition_required=args.require_reduced_split,
        maximum_true_residual_over_gate=max(row['true_residual_over_gate'] for row in solves),
        independent_field_and_balance_gates_established=False,
        bindings={str(path): sha(path) for path in paths}), indent=2)+'\n')
    print(output, passed, flush=True)
    assert passed


if __name__ == '__main__':
    main()
