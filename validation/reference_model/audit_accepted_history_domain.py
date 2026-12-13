"""Qualified domain audit of immutable accepted data; no execution-success claim."""
from pathlib import Path
import argparse
import hashlib
import json
import time
from accepted_history_snapshot import require_closed_history_data
from diagnose_compliant_admissibility_batched import diagnose


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case'); parser.add_argument('--name', required=True)
    args = parser.parse_args(); E = Path('validation/evidence/reference-model')
    output = E/(args.name+'.json'); assert not output.exists()
    source = E/(args.case+'.json'); run = json.loads(source.read_text())
    assert run['accepted_history_snapshot'] and require_closed_history_data(run)
    qualification = E/'compliant-domain-batch-full-history-qualification-r1.json'
    qualified = json.loads(qualification.read_text())
    assert qualified['passed'] and qualified['physical_admissibility_gates_unchanged']
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    for p, h in qualified['bindings'].items(): assert sha(p) == h, p
    started = time.perf_counter(); result = diagnose(args.case)
    paths = [Path(__file__), source, qualification,
             Path(__file__).with_name('accepted_history_snapshot.py'),
             Path(__file__).with_name('diagnose_compliant_admissibility_batched.py'),
             Path(__file__).with_name('damaged_grain_field_reference.py'),
             Path('build/reference-model')/(args.case+'.e')]
    result.update(scope=__doc__, elapsed_seconds=time.perf_counter()-started,
                  accepted_history_snapshot=True, source_application_exit_code=run['source_application_exit_code'],
                  source_execution_terminal_at_capture=run['source_execution_terminal_at_capture'],
                  source_run_completion_verified=False, physics_gates_unchanged=True,
                  phase_mass_work_and_opening_verified=False,
                  bindings={str(p): sha(p) for p in paths})
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(output, result['passed'], result['elapsed_seconds'], flush=True)
    assert result['passed'], 'Preserve failed accepted-prefix admissibility; do not clip.'


if __name__ == '__main__': main()
