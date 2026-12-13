"""Check comparison equivalence and reject histories outside a saved prefix."""
from pathlib import Path
import json
import os
import subprocess
import sys

from verify_kgd_bracket_prefix import checked, sha


def main():
    evidence = Path('validation/evidence/reference-model')
    output = evidence / 'KGD-common-prefix-reader-controls-r1.json'
    runtime = Path('.agent-runtime/KGD-common-prefix-reader-controls-r1')
    assert not output.exists() and not runtime.exists()
    runtime.mkdir()
    old = evidence / 'KGD-core120-vs40-h0p5-matched-early-growth-r1.json'
    control = evidence / 'KGD-common-prefix-reader-equal-history-control-r1.json'
    assert checked(old)['records'] == checked(control)['records']
    script = Path(__file__).with_name('compare_kgd_common_prefix_region.py')
    long = 'KGD-constraint-profile-range-mpi4-t0p51002-r2'
    short = 'KGD-target25-core40-h0p5-sequence-step16-r1'
    controls = []
    paths = [Path(__file__), script, old, control]
    for label, coarse, fine, stage, reason in [
        ('reversed-prefix', short, long, '.15002', 'The second history must be a prefix.'),
        ('future-stage', long, short, '.31002', 'assert max(a.times) <= f.times[-1]')]:
        name = 'KGD-common-prefix-rejected-' + label + '-r1'
        rejected_output = evidence / (name + '.json')
        assert not rejected_output.exists()
        command = [sys.executable, str(script),
                   '--coarse-summary', coarse + '-constraint-audits-r3-execution',
                   '--fine-summary', fine + '-constraint-audits-r3-execution',
                   '--coarse-initial-transfer', coarse + '-initial-transfer-r1',
                   '--fine-initial-transfer', fine + '-initial-transfer-r1',
                   '--times', stage, '--comparison-core-width', '40',
                   '--same-spacing-extent-control', '--name', name]
        log = runtime / (label + '.log')
        with log.open('x') as stream:
            run = subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT,
                                 env=dict(os.environ, OPENBLAS_NUM_THREADS='1',
                                          OMP_NUM_THREADS='1'))
        text = log.read_text()
        assert run.returncode != 0 and 'AssertionError' in text and reason in text
        assert not rejected_output.exists()
        controls.append(dict(label=label, command=command, exit_code=run.returncode,
                             rejected_for_expected_reason=True, output_created=False))
        paths.append(log)
    result = dict(scope=__doc__, passed=True, equal_history_metrics_reproduced_exactly=True,
                  rejected_controls=controls, application_solve_executed=False,
                  physical_audit_gates_changed=False, full_KGD_agreement_verified=False,
                  bindings={str(p): sha(p) for p in paths})
    output.write_text(json.dumps(result, indent=2) + '\n')
    print(output)


if __name__ == '__main__':
    main()
