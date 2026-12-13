"""Record accepted-step cutbacks caused by the Newton iteration controller.

Use actual saved time intervals and frozen solver logs. Distinguish a
successful expensive solve from a failed solve. This read-only diagnostic
does not establish time accuracy or authorize a production timestep change.
"""
from pathlib import Path
import argparse
import datetime
import hashlib
import json
import os
import re
import shutil
import numpy as np
from netCDF4 import Dataset


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('case')
    p.add_argument('--worker-pid', type=int, required=True)
    p.add_argument('--worker-birth', type=int, required=True)
    p.add_argument('--name', required=True)
    a = p.parse_args()
    out = Path('validation/evidence/reference-model')/(a.name+'.json')
    archive = Path('.agent-runtime')/a.name
    assert not out.exists() and not archive.exists()
    proc = Path('/proc', str(a.worker_pid))
    stat = proc.joinpath('stat').read_text().rsplit(')', 1)[1].split()
    assert int(stat[19]) == a.worker_birth and stat[0] not in ['T', 't', 'Z', 'X']
    command = proc.joinpath('cmdline').read_bytes().replace(b'\0', b' ').decode()
    assert a.case in command
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    libraries = sorted({v.split()[-1] for v in proc.joinpath('maps').read_text().splitlines()
                        if 'libfour_phase_fracture-opt.so.' in v})
    assert len(libraries) == 1
    runtime = Path('.agent-runtime/reference-model/wilson-landis')/a.case
    deck = runtime/'flow.i'
    source = Path('.agent-runtime/moose/framework/src/timesteppers/IterationAdaptiveDT.C')
    code = source.read_text()
    assert 'shrink_outer_its(_optimal_iterations + _iteration_window)' in code
    assert '_outer_its > shrink_outer_its || _l_its > shrink_l_its' in code
    assert 'dt *= _cutback_factor;' in code
    text = deck.read_text()
    parameter = lambda key: float(re.search(r'^    '+key+r' = (.+)$', text, re.M)[1])
    target, window, factor = [parameter(k) for k in ['optimal_iterations', 'iteration_window', 'cutback_factor']]
    archive.mkdir()
    log = archive/(a.case+'.log')
    shutil.copyfile(runtime/log.name, log)
    content = re.sub(r'\x1b\[[0-9;]*m', '', log.read_text())
    f = Path('build/reference-model/wilson-landis')/(a.case+'.e')
    with Dataset(f) as ds:
        times = np.asarray(ds['time_whole'][:], dtype=float)
    rows = []
    for block in re.split(r'(?=Time Step \d+, time = )', content)[1:]:
        header = re.search(r'Time Step (\d+), time = ([^,\n]+), dt = ([^\n]+)', block)
        assert header
        step = int(header[1])
        newton = re.findall(r'(\d+) Nonlinear \|R\| = ([^\n]+)', block)
        if not newton:
            continue
        accepted = 'Solve Converged' in block and step < len(times)
        r = dict(step=step, logged_time=float(header[2]), logged_dt=float(header[3]),
                 last_newton_iteration=int(newton[-1][0]), last_residual=float(newton[-1][1]),
                 solve_converged_in_log='Solve Converged' in block, state_saved=accepted,
                 solve_failure_in_log='Solve Did NOT Converge' in block)
        if accepted:
            r['saved_time'] = float(times[step])
            r['actual_saved_interval'] = float(times[step]-times[step-1])
            assert np.isclose(r['logged_time'], times[step], rtol=2e-5, atol=1e-6)
            assert np.isclose(r['logged_dt'], r['actual_saved_interval'], rtol=2e-5, atol=1e-6)
            r['newton_count_exceeds_controller_threshold'] = r['last_newton_iteration'] > target+window
        rows.append(r)
    pairs = []
    for first, second in zip(rows, rows[1:]):
        if not (first['state_saved'] and second['state_saved'] and second['step'] == first['step']+1):
            continue
        ratio = second['actual_saved_interval']/first['actual_saved_interval']
        pairs.append(dict(first_step=first['step'], next_step=second['step'],
            previous_successful_Newton_iterations=first['last_newton_iteration'],
            actual_interval_ratio=ratio,
            successful_Newton_count_cutback=bool(first['newton_count_exceeds_controller_threshold']
                and np.isclose(ratio, factor, rtol=1e-10, atol=1e-12)
                and not first['solve_failure_in_log'] and not second['solve_failure_in_log'])))
    recent = rows[-12:]
    assert pairs and rows
    result = dict(scope=__doc__, case=a.case, diagnostic_completed=True,
        recorded_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        actual_worker=dict(pid=a.worker_pid, birth_ticks=a.worker_birth, state=stat[0],
                           affinity=sorted(os.sched_getaffinity(a.worker_pid)),
                           loaded_library_sha256={v:sha(v) for v in libraries}),
        controls=dict(optimal_iterations=target, iteration_window=window, successful_solve_cutback_factor=factor),
        last_saved_time=float(times[-1]), saved_frames=len(times), recent_steps=recent,
        recent_successful_step_pairs=pairs[-12:],
        successful_Newton_count_cutbacks=sum(r['successful_Newton_count_cutback'] for r in pairs),
        production_input_changed=False, physical_gates_weakened=False,
        time_accuracy_requirement_inferred_from_iteration_count=False,
        propagating_KGD_agreement_verified=False,
        bindings={str(v):sha(v) for v in [Path(__file__), deck, source, log]})
    out.write_text(json.dumps(result, indent=2)+'\n')
    print(out, json.dumps(result['recent_successful_step_pairs'], indent=2), flush=True)


if __name__ == '__main__':
    main()
