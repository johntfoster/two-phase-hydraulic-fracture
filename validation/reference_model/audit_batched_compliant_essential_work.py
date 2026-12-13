"""Apply the qualified batched lift to unchanged essential-test work gates."""
from pathlib import Path
import argparse
import hashlib
import json
import sys
from accepted_history_snapshot import require_closed_history_data
from accepted_history_audit_readers import load
from batched_compliant_essential_work import Reference


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case'); parser.add_argument('--mechanical', required=True)
    parser.add_argument('--name', required=True); parser.add_argument('--domain-gate')
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    output = E/(args.name+'.json')
    assert not output.exists()
    receipt = E/(args.case+'.json'); run = json.loads(receipt.read_text())
    assert require_closed_history_data(run) and run['all_ranks_library_verified']
    beta = run['parameters']['beta_s']
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    paths = [Path(__file__), receipt, Path(__file__).with_name('batched_compliant_essential_work.py')]
    controls = [E/'batched-compliant-essential-work-controls-r1.json', E/'batched-compliant-mechanical-ledger-controls-r1.json']
    if run.get('accepted_history_snapshot'):
        assert args.domain_gate
        domain = E/(args.domain_gate+'.json')
        d = json.loads(domain.read_text()); assert d['case'] == args.case
        controls.append(domain)
    for path in controls:
        control = json.loads(path.read_text()); assert control['passed']
        for p, h in control['bindings'].items():
            assert sha(p) == h, p
    module, manifest = load('verify_intrinsic_essential_work')
    cache = {}
    def work(X, u, old_u, d, pw, S, velocity, dt, parameters):
        if not cache:
            cache.update(X=X, parameters=parameters, reference=Reference(X, parameters, beta))
        assert cache['X'] is X and cache['parameters'] is parameters
        return cache['reference'].work(u, old_u, d, pw, S, velocity, dt)
    module.work = work
    sys.argv = [str(module.__file__), args.case, '--mechanical', args.mechanical,
                '--name', args.name, '--control', 'essential-boundary-work-controls-r3']
    try:
        module.main()
    finally:
        if output.exists():
            result = json.loads(output.read_text())
            paths.extend([manifest, Path(module.__file__), *controls])
            result.update(batched_essential_work_scope=__doc__, beta_s=beta,
                source_run_completion_verified=run['exit_code'] == 0,
                accepted_history_snapshot=run.get('accepted_history_snapshot', False),
                physical_opening_resolution_verified=False)
            result['bindings'].update({str(p):sha(p) for p in paths})
            output.write_text(json.dumps(result, indent=2)+'\n')


if __name__ == '__main__':
    main()
