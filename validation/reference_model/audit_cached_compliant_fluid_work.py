"""Batch state evaluation while retaining the scalar fluid-work assembly."""
from pathlib import Path
import argparse
import hashlib
import inspect
import json
import os
from accepted_history_snapshot import require_closed_history_data
from accepted_history_audit_readers import load
from batched_fluid_work_states import factory


def audit(case, mechanical, name, domain_gate=None):
    E = Path('validation/evidence/reference-model')
    receipt = E/(case+'.json'); run = json.loads(receipt.read_text())
    assert require_closed_history_data(run) and run['all_ranks_library_verified']
    sha = lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    controls = [E/(n+'.json') for n in ['batched-bracketed-compliant-energy-controls-r1',
        'batched-bracketed-suction-branch-controls-r1']]
    if run.get('accepted_history_snapshot'):
        assert domain_gate
        domain = E/(domain_gate+'.json'); d = json.loads(domain.read_text())
        assert d['case'] == case
        controls.append(domain)
    for path in [receipt, *controls]:
        result = json.loads(path.read_text())
        if path in controls: assert result['passed']
        for p, h in result['bindings'].items(): assert sha(p) == h, p
    module, manifest = load('verify_intrinsic_fluid_energy_ledger')
    original = inspect.getsource(module.audit)
    start = original.index('    def state(k,e,xi,eta):')
    end = original.index('    records = []; maximum_energy_average_defect', start)
    replacement = ('    state = batched_state_factory(X, displacement, nod, cell, velocity,\n'
                   '        solid_velocity, layout, data, p, chemical)\n\n')
    transformed = original[:start]+replacement+original[end:]
    generated = Path('.agent-runtime')/(name+'-assembly.py'); assert not generated.exists()
    generated.write_text(transformed)
    namespace = dict(vars(module), batched_state_factory=factory)
    exec(compile(transformed, str(generated), 'exec'), namespace)
    result = namespace['audit'](case, mechanical)
    paths = [Path(__file__), generated, manifest, receipt, *controls,
             Path(__file__).with_name('batched_fluid_work_states.py'),
             Path(__file__).with_name('batched_bracketed_compliant_reference.py')]
    result['bindings'].update({str(p):sha(p) for p in paths})
    result.update(scope=__doc__, state_evaluation_batched=True,
        scalar_volume_facet_and_remainder_assembly_unchanged=True,
        source_execution_complete=run['exit_code'] == 0,
        accepted_history_snapshot=run.get('accepted_history_snapshot', False),
        beta_s=run['parameters']['beta_s'], physical_opening_resolution_verified=False)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case'); parser.add_argument('--mechanical', required=True)
    parser.add_argument('--name', required=True); parser.add_argument('--domain-gate')
    args = parser.parse_args(); os.sched_setaffinity(0, {6})
    output = Path('validation/evidence/reference-model')/(args.name+'.json')
    assert not output.exists()
    result = audit(args.case, args.mechanical, args.name, args.domain_gate)
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(output, result['passed'], flush=True)
    assert result['passed'], 'Preserve failed phase-work evidence.'


if __name__ == '__main__':
    main()
