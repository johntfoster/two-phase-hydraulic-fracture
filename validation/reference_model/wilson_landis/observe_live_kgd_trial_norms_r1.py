"""Observe trial inactive-set norms for one live fine-KGD line search.

Read norm outputs at function return, then detach at the next SNES monitor. This samples one iteration and establishes no speedup,
convergence result or physical qualification. Debugger overhead is included
in the running job's observed wall cost.
"""
from pathlib import Path
import hashlib, json, os, signal, subprocess, sys, time

from verify_kgd_bracket_prefix import checked, sha


def main():
    os.sched_setaffinity(0, {0})
    E = Path('validation/evidence/reference-model')
    source = E / 'KGD-active-mesh-and-profile-observation-r1.json'
    observation = checked(source)
    case = 'KGD-fine-predictor-hash-reuse-long-r1'
    worker = next(r for r in observation['records'] if r['case'] == case)
    rank = next(r for r in worker['actual_rank_processes'] if r['rank'] == 0)
    proc = Path('/proc', str(rank['pid']))
    fields = (proc / 'stat').read_text().rsplit(')', 1)[1].split()
    assert fields[0] not in ['Z', 'X'] and int(fields[19]) == rank['birth_ticks']
    libraries = {line.split()[-1] for line in (proc / 'maps').read_text().splitlines()
                 if 'libfour_phase_fracture-opt.so' in line or '/libpetsc.so.' in line}
    assert set(rank['libraries']).issubset(libraries)
    assert all(sha(p) == digest for p, digest in rank['libraries'].items())
    root = Path('.agent-runtime/reference-model/wilson-landis/KGD-fine-live-trial-norms-r1').resolve()
    root.mkdir(exist_ok=False)
    prefix = Path(sys.prefix)
    headers = [prefix / 'petsc/include/petsc/private' / f for f in ['snesimpl.h', 'linesearchimpl.h']]
    code = root / 'offset.c'
    code.write_text('''#include <stddef.h>
#include <stdio.h>
#include <petsc/private/snesimpl.h>
#include <petsc/private/linesearchimpl.h>
int main(void) {
  printf("%zu %zu %zu %zu %zu %zu %zu %zu\\n",
    offsetof(struct _p_SNES, linesearch),
    offsetof(struct _p_LineSearch, lambda),
    offsetof(struct _p_LineSearch, damping),
    offsetof(struct _p_LineSearch, result),
    sizeof(PetscReal), sizeof(void*), sizeof(SNESLineSearchReason),
    offsetof(struct _p_SNES, iter));
  return 0;
}
''')
    binary = root / 'offset'
    compile_log = root / 'compile.log'
    with compile_log.open('x') as stream:
        compilation = subprocess.run([str(prefix / 'bin/mpicc'), '-I' + str(prefix / 'petsc/include'),
                                      str(code), '-o', str(binary)], stdout=stream, stderr=subprocess.STDOUT,
                                     timeout=60, env=dict(os.environ, PATH=str(prefix / 'bin') + ':' + os.environ['PATH']))
    assert compilation.returncode == 0
    offsets = list(map(int, subprocess.check_output([str(binary)], text=True).split()))
    ls_offset, lambda_offset, damping_offset, reason_offset, real_size, ptr_size, reason_size, iter_offset = offsets
    assert (real_size, ptr_size, reason_size) == (8, 8, 4)
    observed = root / 'monitor-observation.json'
    script = root / 'observe.gdb'
    script.write_text('''set pagination off
set confirm off
set debuginfod enabled off
python
import gdb,json,pathlib,time
calls=[]
class FinishedNorm(gdb.FinishBreakpoint):
    def __init__(self, frame, address, record):
        super().__init__(frame,internal=True)
        self.address=address
        self.record=record
    def stop(self):
        self.record['inactive_set_norm']=float(gdb.parse_and_eval('*(double*)'+str(self.address)))
        self.record['returned_unix']=time.time()
        self.record['return_code']=int(gdb.parse_and_eval('$eax'))
        calls.append(self.record)
        return False
class EnterNorm(gdb.Breakpoint):
    def stop(self):
        frame=gdb.newest_frame()
        assert frame.name()=='SNESVIComputeInactiveSetFnorm'
        frames=[]
        parent=frame.older()
        for _ in range(5):
            if parent is None:break
            frames.append(parent.name());parent=parent.older()
        address=int(gdb.parse_and_eval('$rcx'))
        record=dict(entered_unix=time.time(),snes_iteration=int(gdb.parse_and_eval('*(int*)($rdi + ITER_OFFSET)')),callers=frames)
        FinishedNorm(frame,address,record)
        return False
EnterNorm('*SNESVIComputeInactiveSetFnorm',internal=True)
gdb.Breakpoint('*SNESMonitor')
end
continue
python
assert gdb.selected_frame().name()=='SNESMonitor'
ls=int(gdb.parse_and_eval('*(unsigned long*)($rdi + LS_OFFSET)'))
assert ls>0
value=dict(observed_unix=time.time(),iteration=int(gdb.parse_and_eval('$esi')),
           preceding_line_search_lambda=float(gdb.parse_and_eval('*(double*)(LS_ADDRESS + LAMBDA_OFFSET)'.replace('LS_ADDRESS',str(ls)))),
           configured_line_search_damping=float(gdb.parse_and_eval('*(double*)(LS_ADDRESS + DAMPING_OFFSET)'.replace('LS_ADDRESS',str(ls)))),
           preceding_line_search_reason=int(gdb.parse_and_eval('*(int*)(LS_ADDRESS + REASON_OFFSET)'.replace('LS_ADDRESS',str(ls)))),
           norm_calls=calls)
pathlib.Path(OBSERVED).write_text(json.dumps(value,indent=2)+'\\n')
print('LIVE_TRIAL_NORMS '+json.dumps(value))
end
detach
quit
'''.replace('LS_OFFSET', str(ls_offset)).replace('LAMBDA_OFFSET', str(lambda_offset))
       .replace('DAMPING_OFFSET', str(damping_offset)).replace('REASON_OFFSET', str(reason_offset))
       .replace('ITER_OFFSET',str(iter_offset)).replace('OBSERVED', repr(str(observed))))
    log = root / 'observe.log'
    started = time.time()
    interrupted = False
    with log.open('x') as stream:
        debugger = subprocess.Popen(['/usr/bin/gdb', '--batch', '--quiet', '-p', str(rank['pid']), '-x', str(script)],
                                    stdout=stream, stderr=subprocess.STDOUT)
        try:
            exit_code = debugger.wait(timeout=240)
        except subprocess.TimeoutExpired:
            interrupted = True
            debugger.send_signal(signal.SIGINT)
            exit_code = debugger.wait(timeout=20)
    after = (proc / 'stat').read_text().rsplit(')', 1)[1].split()
    assert int(after[19]) == rank['birth_ticks'] and after[0] not in ['Z', 'X', 'T', 't']
    paths = [Path(__file__), source, *headers, code, binary, compile_log, script, log]
    sampled = json.loads(observed.read_text()) if observed.exists() else None
    if sampled:
        paths.append(observed)
    passed = exit_code == 0 and not interrupted and sampled is not None and sampled['iteration'] > 0 and len(sampled['norm_calls']) > 0
    out = E / 'KGD-fine-live-trial-norms-r1.json'
    assert not out.exists()
    result = dict(scope=__doc__, passed=passed, case=case, rank=rank,
                  mapped_libraries={p: sha(p) for p in libraries}, offsets=offsets,
                  actual_process_still_live_and_detached=True, observation=sampled,
                  settings_or_physical_fields_changed=False, new_MOOSE_solve=False,
                  debugger_exit_code=exit_code, observation_timeout=interrupted,
                  debugger_elapsed_seconds=time.time()-started,
                  timing_perturbation_present=True,
                  bindings={str(p): sha(p) for p in paths})
    out.write_text(json.dumps(result, indent=2) + '\n')
    print(out, passed)


if __name__ == '__main__':
    main()
