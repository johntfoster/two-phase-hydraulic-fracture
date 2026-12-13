"""Apply unchanged physical mass/work checks to coherent accepted snapshots.

No live source completion or restart qualification follows from these checks.
Reader adaptation is limited to explicit immutable-data guards and labels.
"""
from pathlib import Path
import argparse
import hashlib
import json
import sys
from accepted_history_snapshot import require_closed_history_data
from accepted_history_audit_readers import load
from damaged_grain_reference import evaluate
from damaged_grain_field_reference import directional, fractions_and_gradient
from damaged_grain_mass_reference import evaluate as mass_evaluate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case'); parser.add_argument('--name', required=True)
    parser.add_argument('--mode', choices=['mass', 'mechanical', 'essential', 'fluid'], required=True)
    parser.add_argument('--mechanical'); parser.add_argument('--domain-gate')
    args = parser.parse_args(); E = Path('validation/evidence/reference-model')
    output = E/(args.name+'.json'); assert not output.exists()
    receipt = E/(args.case+'.json'); run = json.loads(receipt.read_text())
    assert run['accepted_history_snapshot'] and require_closed_history_data(run)
    beta = run['parameters']['beta_s']; m = run['parameters']['material']
    assert beta == m['beta_s'] == 1/m['K_s']
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    paths = [Path(__file__), receipt, Path(__file__).with_name('accepted_history_snapshot.py'),
             Path(__file__).with_name('accepted_history_audit_readers.py')]
    for name in ['finite-grain-compliance-mass-reader-r1', 'finite-grain-compliance-field-reference-r1']:
        path = E/(name+'.json'); control = json.loads(path.read_text()); assert control['passed']
        for p, h in control['bindings'].items(): assert sha(p) == h, p
        paths.append(path)
    if not run['source_execution_terminal_at_capture']:
        assert args.domain_gate
        path = E/(args.domain_gate+'.json'); domain = json.loads(path.read_text())
        assert domain['passed'] and domain['case'] == args.case and domain['accepted_history_snapshot']
        for p, h in domain['bindings'].items(): assert sha(p) == h, p
        paths.append(path)
    def scalar(F, d, q, pw, S, data):
        result = evaluate(F, d, q, pw, S, data, beta); result['pw'] = pw
        import numpy as np
        result['solid_phi'] = np.array([result['solid_fraction'], 0.])
        return result
    if args.mode == 'essential':
        assert args.mechanical
        module, manifest = load('verify_intrinsic_essential_work')
        import audit_compliant_essential_work as wrapper
        wrapper.audit = module
        sys.argv = [sys.argv[0], args.case, '--name', args.name, '--mechanical', args.mechanical]
        wrapper.main()
        result = json.loads(output.read_text())
        assert result['accepted_history_snapshot'] and not result['source_run_completion_verified']
        return
    kind = dict(mass='verify_weighted_fracture_transport', mechanical='verify_intrinsic_fracture_mechanical_work',
                fluid='verify_intrinsic_fluid_energy_ledger')[args.mode]
    module, manifest = load(kind)
    module.evaluate = lambda F, d, q, pw, S, data: mass_evaluate(F, d, q, pw, S, data, beta) if args.mode == 'mass' else scalar(F, d, q, pw, S, data)
    if args.mode == 'mechanical':
        module.directional = lambda *v: directional(*v, beta_s=beta)
        module.fractions_and_gradient = lambda *v: fractions_and_gradient(*v, beta_s=beta)
    if args.mode == 'fluid': assert args.mechanical
    result = module.audit(args.case, args.mechanical) if args.mode == 'fluid' else module.audit(args.case)
    if args.mode == 'mass': result['passed'] = True
    paths += [Path(module.__file__), manifest, Path('build/reference-model')/(args.case+'.e'),
              Path(__file__).with_name('damaged_grain_reference.py'), Path(__file__).with_name('damaged_grain_mass_reference.py'),
              Path(__file__).with_name('damaged_grain_field_reference.py')]
    result.update(scope=__doc__, accepted_history_snapshot=True,
                  source_application_exit_code=run['source_application_exit_code'],
                  source_execution_terminal_at_capture=run['source_execution_terminal_at_capture'],
                  source_run_completion_verified=False, snapshot_restart_qualified=False,
                  beta_s=beta, opening_resolution_item9='outstanding')
    result['bindings'] = dict(result.get('bindings', {}), **{str(p): sha(p) for p in paths})
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(output, result['passed'], flush=True)
    assert result['passed'], 'Preserve failed snapshot physics gates.'


if __name__ == '__main__': main()
