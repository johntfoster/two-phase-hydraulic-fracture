"""Check mechanics Jacobian actions after the original loaded flow solve.

Use an isolated, analytically checked instrumentation app with every
original physical source byte identical. Terminate after the first mechanics
Jacobian's directional reports; accept no physical advance.
"""
from pathlib import Path
import argparse
import json
import os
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
    parser.add_argument('--name', default='KGD-loaded-split-tangent-r1')
    parser.add_argument('--cpu', type=int, default=8)
    args = parser.parse_args()
    evidence = Path('validation/evidence/reference-model')
    source_path = evidence/'KGD-loaded-propagation-split-advance-r1.json'
    source = checked(source_path)
    assert source['exit_code'] != 0 and source['all_ranks_library_verified']
    command = source['command']
    app = Path(command[command.index('--n-threads=1')-1]).resolve()
    library = app.parent/'lib/libfour_phase_fracture-opt.so.0'
    digest = sha(library)
    assert digest == source['library_sha256']
    qualification = Path('.agent-runtime/split-postflow-tangent-cohort-r1/build-qualification-r1.json')
    q = checked(qualification)
    assert q['passed'] and q['analytic_tangent_control_passed']
    original_app = app
    app = Path('.agent-runtime/split-postflow-tangent-cohort-r1/moose_app/four_phase_fracture-opt').resolve()
    library = app.parent/'lib/libfour_phase_fracture-opt.so.0'
    digest = sha(library)
    assert digest == q['diagnostic_library_sha256']
    original = Path(command[command.index('-i')+1])
    assert sha(original) == source['input_sha256']
    root = Path('.agent-runtime/reference-model/wilson-landis')/args.name
    root.mkdir(exist_ok=False)
    deck = root/'flow.i'
    before = original.read_text()
    marker = '  type = FractureProblem\n'
    replacement = ('  type = FractureSplitJacobianProbeProblem\n'
                   '  probe_system = mechanics\n'
                   "  probe_variables = 'ux uy d amplitudes'\n"
                   "  probe_steps = '1e-5 1e-7 1e-9'\n"
                   '  probe_bounded_variables = d\n'
                   '  probe_row_blocks = true\n'
                   '  probe_direction_output = '+str((root/'direction').resolve())+'\n')
    assert before.count(marker)==1
    text = before.replace(marker,replacement)
    assert text.replace(replacement,marker)==before
    deck.write_text(text)
    base = Path('build/reference-model/wilson-landis')/args.name
    assert not base.with_suffix('.e').exists()
    parameters = dict(source['parameters'], name=args.name, app=str(app))
    control = root/'input-control.json'
    control.write_text(json.dumps(dict(parameters=parameters, source_execution=str(source_path),
                                       diagnostic_only=True, input_sha256=sha(deck)), indent=2)+'\n')
    command = [str(Path(sys.prefix)/'bin/mpiexec'), '--bind-to', 'none', '-n', '1',
               str(app), '--n-threads=1', '-i', str(deck), 'Outputs/file_base='+str(base),
               '-mechanics_snes_linesearch_monitor',
               '-mechanics_snes_linesearch_monitor_solution_update',
               'ascii:'+str((root/'mechanics-line-search-vectors.txt').resolve()),
               '-mechanics_snes_monitor_solution',
               'ascii:'+str((root/'mechanics-iterates.txt').resolve()),
               '-flow_snes_monitor_solution',
               'ascii:'+str((root/'flow-iterates.txt').resolve()),
               '-mechanics_snes_view', 'ascii:'+str((root/'mechanics-snes.txt').resolve()),
               '-mechanics_snes_converged_reason',
               '-mechanics_snes_view_pre', 'ascii:'+str((root/'mechanics-snes-before.txt').resolve())]
    os.sched_setaffinity(0, {args.cpu})
    os.nice(10)
    resource.setrlimit(resource.RLIMIT_AS, (12*1024**3, 12*1024**3))
    log = root/(args.name+'.log')
    observed = {}
    started = time.time()
    guard = None
    with log.open('x') as stream:
        child = subprocess.Popen(command, stdout=stream, stderr=subprocess.STDOUT,
                                 env=dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1'))
        birth = int(Path('/proc',str(child.pid),'stat').read_text().rsplit(')',1)[1].split()[19])
        (root/'execution-handle.json').write_text(json.dumps(dict(pid=child.pid,
            birth_ticks=birth, command=command), indent=2)+'\n')
        while child.poll() is None:
            rss = 0
            for pid in descendants(child.pid):
                try:
                    proc = Path('/proc',str(pid))
                    rss += int(proc.joinpath('statm').read_text().split()[1])*os.sysconf('SC_PAGE_SIZE')
                    loaded = {v.split()[-1] for v in proc.joinpath('maps').read_text().splitlines()
                              if 'libfour_phase_fracture-opt.so.' in v}
                    if loaded and str(pid) not in observed:
                        observed[str(pid)] = dict(cpu=args.cpu, libraries={v:sha(v) for v in loaded},
                            birth_ticks=int(proc.joinpath('stat').read_text().rsplit(')',1)[1].split()[19]))
                except OSError:
                    pass
            available = next(int(v.split()[1])*1024 for v in Path('/proc/meminfo').read_text().splitlines()
                             if v.startswith('MemAvailable:'))
            if guard is None and (time.time()-started > 900 or rss > 5*1024**3 or available < 8*1024**3):
                stat = Path('/proc',str(child.pid),'stat').read_text().rsplit(')',1)[1].split()
                assert int(stat[19]) == birth
                guard = '900s wall limit, 5GiB aggregate RSS limit, or 8GiB available-memory reserve'
                os.kill(child.pid, signal.SIGTERM)
            time.sleep(.5)
    verified = bool(observed) and all(set(v['libraries'].values())=={digest} for v in observed.values())
    text = log.read_text(errors='replace')
    report = root/'direction.report.0.txt'
    diagnostic = 'JACOBIAN_ACTION_PROBE_COMPLETE' in text and report.exists()
    assert not diagnostic or 'SPLIT_JACOBIAN_TRIGGER system=mechanics jacobian_call=1' in text
    vectors = sorted(root.glob('*.txt'))
    paths = [Path(__file__), qualification, source_path, original, deck, control, log, app, library, *vectors, *root.glob('direction.*.csv')]
    paths += [base.with_suffix(s) for s in ['.e','.csv'] if base.with_suffix(s).exists()]
    result = dict(scope=__doc__, case=args.name, diagnostic_completed=diagnostic,
                  original_physical_rows_unchanged=True, only_instrumentation_problem_type_changed=True,
                  source_library_sha256=source['library_sha256'],
                  command=command, exit_code=child.returncode, observed_rank_processes=observed,
                  library_verified=verified, library_sha256=digest, library_unchanged=sha(library)==digest,
                  elapsed_seconds=time.time()-started, resource_guard=guard,
                  shared_hardware_timing=True, performance_speedup_verified=False,
                  monitors=[str(p) for p in vectors], successful_physical_advance_verified=False,
                  full_KGD_agreement_verified=False, bindings={str(p):sha(p) for p in paths})
    output = evidence/(args.name+'.json')
    assert not output.exists()
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(output, flush=True)
    assert verified and sha(library)==digest


if __name__ == '__main__':
    main()
