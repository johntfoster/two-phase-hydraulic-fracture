"""Run a bounded three-block solver control with unchanged physical rows.

Preserve the actual application exit status. Runtime completion, a resource
cap or a small-fixture solve never substitutes for the independent physical
audits and field comparison required before promotion.
"""
from pathlib import Path
import argparse
import csv
import json
import os
import re
import resource
import signal
import subprocess
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mpi_case_runner import descendants
from verify_kgd_bracket_prefix import checked, sha


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--plan', required=True)
    parser.add_argument('--cpu', type=int, default=8)
    parser.add_argument('--wall-seconds', type=int, default=240)
    args = parser.parse_args()
    assert 0 < args.wall_seconds <= 900
    evidence = Path('validation/evidence/reference-model')
    plan_path = evidence / (args.plan + '.json')
    plan = checked(plan_path)
    assert plan['input_prepared'] and plan['input_changes_exactly_reversible']
    assert plan['physical_equations_and_time_step_unchanged']
    name = plan['case']
    output = evidence / (name + '.json')
    root = Path(plan['input']).parent
    deck = Path(plan['input'])
    parameters = plan['parameters']
    app = Path(parameters['app'])
    library = app.parent / 'lib/libfour_phase_fracture-opt.so.0'
    assert sha(library) == plan['library_sha256']
    base = Path('build/reference-model/wilson-landis') / name
    assert not output.exists() and not base.with_suffix('.e').exists()
    assert parameters['mpi_ranks'] == 1
    command = [str(Path(sys.prefix) / 'bin/mpiexec'), '--bind-to', 'none', '-n', '1',
               str(app), '--n-threads=1', '-i', str(deck), 'Outputs/file_base=' + str(base)]
    views = {}
    for system in ('flow', 'mechanics', 'damage'):
        views[system] = root / (system + '-snes-pre.txt')
        command += ['-' + system + '_snes_view_pre',
                    'ascii:' + str(views[system].resolve()),
                    '-' + system + '_snes_converged_reason']
    os.sched_setaffinity(0, {args.cpu})
    os.nice(10)
    resource.setrlimit(resource.RLIMIT_AS, (12 * 1024**3, 12 * 1024**3))
    log = root / (name + '.log')
    observed = {}
    started = time.time()
    guard = None
    guard_time = None
    with log.open('x') as stream:
        child = subprocess.Popen(command, stdout=stream, stderr=subprocess.STDOUT,
                                 start_new_session=True,
                                 env=dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1'))
        birth = int(Path('/proc', str(child.pid), 'stat').read_text().rsplit(')', 1)[1].split()[19])
        handle = root / 'execution-handle.json'
        handle.write_text(json.dumps(dict(pid=child.pid, birth_ticks=birth,
            command=command, wall_limit_seconds=args.wall_seconds), indent=2) + '\n')
        while child.poll() is None:
            rss = 0
            for pid in descendants(child.pid):
                try:
                    proc = Path('/proc', str(pid))
                    rss += int((proc / 'statm').read_text().split()[1]) * os.sysconf('SC_PAGE_SIZE')
                    loaded = {v.split()[-1] for v in (proc / 'maps').read_text().splitlines()
                              if 'libfour_phase_fracture-opt.so.' in v}
                    if loaded and str(pid) not in observed:
                        observed[str(pid)] = dict(cpu=args.cpu,
                            birth_ticks=int((proc / 'stat').read_text().rsplit(')', 1)[1].split()[19]),
                            libraries={v: sha(v) for v in loaded})
                        (root / 'rank-observations.json').write_text(json.dumps(observed, indent=2) + '\n')
                except OSError:
                    pass
            available = next(int(v.split()[1]) * 1024 for v in Path('/proc/meminfo').read_text().splitlines()
                             if v.startswith('MemAvailable:'))
            if guard is None and (time.time() - started > args.wall_seconds or
                                  rss > 5 * 1024**3 or available < 8 * 1024**3):
                stat = Path('/proc', str(child.pid), 'stat').read_text().rsplit(')', 1)[1].split()
                assert int(stat[19]) == birth
                guard = 'wall limit, 5GiB aggregate RSS limit, or 8GiB available-memory reserve'
                guard_time = time.time()
                os.killpg(child.pid, signal.SIGTERM)
            elif guard_time is not None and time.time() - guard_time > 10:
                os.killpg(child.pid, signal.SIGKILL)
            time.sleep(.25)
    text = log.read_text(errors='replace')
    verified = bool(observed) and all(set(v['libraries'].values()) == {plan['library_sha256']}
                                    for v in observed.values())
    history = []
    if base.with_suffix('.csv').exists():
        with base.with_suffix('.csv').open() as stream:
            history = list(csv.DictReader(stream))
    end = float(re.search(r'^  end_time = (.*)$', deck.read_text(), re.M)[1])
    complete = (child.returncode == 0 and guard is None and len(history) > 1 and
                abs(float(history[-1]['time']) - end) <= 1e-10 * max(1, abs(end)))
    original_norms = [float(v) for v in re.findall(
        r'Split original combined residual = ([0-9.eE+-]+)', text)]
    expected_types = dict(flow='newtonls', mechanics='newtonls', damage='vinewtonrsls')
    types = {system: bool(path.exists() and ('type: ' + expected_types[system]) in path.read_text())
             for system, path in views.items()}
    paths = [Path(__file__), plan_path, deck, log, handle, app, library,
             root / 'input-control.json', *[p for p in views.values() if p.exists()]]
    paths += [base.with_suffix(s) for s in ('.csv', '.e') if base.with_suffix(s).exists()]
    result = dict(scope=__doc__, case=name, parameters=parameters, command=command,
        input_sha256=sha(deck), exit_code=child.returncode, history=history,
        execution_reached_requested_end=complete,
        all_ranks_library_verified=verified, library_sha256=plan['library_sha256'],
        library_unchanged=sha(library) == plan['library_sha256'],
        observed_rank_processes=observed, runtime_system_solver_types_verified=types,
        original_combined_residuals=original_norms,
        original_coupled_residual_gate_passed=bool(complete and original_norms and original_norms[-1] <= 1e-12),
        elapsed_seconds=time.time() - started, resource_guard=guard,
        wall_limit_seconds=args.wall_seconds, shared_hardware_timing=True,
        physical_audits_required=True, successful_physical_advance_verified=False,
        production_adoption_verified=False, performance_speedup_verified=False,
        full_KGD_agreement_verified=False, bindings={str(p): sha(p) for p in paths})
    assert not output.exists()
    output.write_text(json.dumps(result, indent=2) + '\n')
    print(output, flush=True)
    assert verified and result['library_unchanged']


if __name__ == '__main__':
    main()
