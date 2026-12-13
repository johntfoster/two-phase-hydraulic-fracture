"""Run matched-source n16 time refinements with frozen numerical tools."""
from pathlib import Path
import datetime
import hashlib
import json
import os
import subprocess
import sys
import time


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    cohort = Path('.agent-runtime/finite-well-time-study-cohort')
    manifest = json.loads((cohort/'manifest.json').read_text())
    assert all(digest(cohort/p) == sha for p, sha in manifest['files'].items())
    root = Path('validation/evidence/reference-model')
    verification = root/'finite-well-fixed-start-audit-verification.json'
    checked = json.loads(verification.read_text())
    assert checked['passed'] and checked['omitted_fixed_source_start_negative_control']['old_auditor_rejected']
    assert all(digest(p) == sha for p, sha in checked['source_sha256'].items())
    staging = root/'finite-well-fixed-start-time-refinement-staging.json'
    staged = json.loads(staging.read_text())
    assert all(digest(p) == sha for p, sha in staged['source_sha256'].items())
    state = Path('.agent-runtime/finite-well-time-study-state.json')
    completed = []
    def record(status, **extra):
        state.write_text(json.dumps(dict(status=status, pid=os.getpid(), completed=completed,
            updated_at=datetime.datetime.now(datetime.timezone.utc).isoformat(), **extra), indent=2)+'\n')
    def execute(command, name, phase):
        log = Path('.agent-runtime')/(name+'-'+phase+'.log')
        with log.open('x') as stream:
            child = subprocess.Popen(command, stdout=stream, stderr=subprocess.STDOUT,
                env=dict(os.environ, OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1'))
            record('running_'+phase, case=name, child_pid=child.pid, command=command, log=str(log))
            return child.wait()
    for gas, kind in [(.1, 'gas-water'), (0., 'water')]:
        name = f'finite-well-{kind}-n16-dt0p005-fixedstart-mpi2-t3p2'
        assert not (root/(name+'.json')).exists(), 'Do not repeat an existing execution'
        while True:
            workers = []
            for p in Path('/proc').glob('[0-9]*'):
                try:
                    cmd = p.joinpath('cmdline').read_bytes().decode().split('\0')
                    status = p.joinpath('stat').read_text().split(') ', 1)[1].split()[0]
                    if cmd[0].endswith('/four_phase_fracture-opt') and status not in ['T', 'Z']:
                        workers.append(int(p.name))
                except OSError:
                    pass
            if len(workers)+2 <= 14:
                break
            record('verified_wait_for_worker_capacity', case=name, actual_active_worker_pids=workers, maximum=14)
            time.sleep(10)
        command = [sys.executable, str(cohort/'run_finite_well_fixed_start.py'), '--gas', str(gas),
            '--name', name, '--cells', '16', '--dt', '.005', '--source-start-time', '.01', '--ranks', '2']
        code = execute(command, name, 'simulation')
        if code:
            record('terminal_simulation_failure', case=name, wrapper_exit_code=code)
            return
        run = json.loads((root/(name+'.json')).read_text())
        assert run['exit_code'] == 0 and run['all_rank_library_bindings_validated']
        assert run['library_unchanged_during_run'] and run['wrapper_unchanged_during_run']
        assert abs(float(run['history'][-1]['time'])-3.2) < 1e-12
        assert all(digest(cohort/p) == sha for p, sha in manifest['files'].items())
        code = execute([sys.executable, str(cohort/'verify_fixed_start_finite_well_transport.py'),
            name, '--evidence-name', name+'-mass'], name, 'mass-audit')
        if code:
            record('terminal_audit_failure', case=name, audit_exit_code=code)
            return
        baseline = f'finite-well-{kind}-n16-dt0p01-mpi4-t3p2'
        code = execute([sys.executable, str(cohort/'compare_injection_refinement.py'), baseline, name,
            '--name', f'finite-well-{kind}-n16-time-refinement-fixed-start'], name, 'comparison')
        if code:
            record('terminal_comparison_failure', case=name, comparison_exit_code=code)
            return
        completed.append(name)
    record('completed_audited_time_studies', scope='Two time steps at n16 with the same source history; not an established asymptotic time or spatial limit')


if __name__ == '__main__':
    main()
