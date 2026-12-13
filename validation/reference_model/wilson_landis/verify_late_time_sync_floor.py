"""Reproduce a one-ULP endpoint trial and verify precision-aware stopping.

Solve only u_dot=1/tau on the observed late-time grid. This checks numerical
clock handling, not fracture physics, physical acceptance or temporal accuracy.
"""
from pathlib import Path
import json
import math
import os
import re
import subprocess
import sys

import numpy as np
from netCDF4 import Dataset
from verify_native_sync_schedule import render
from verify_kgd_bracket_prefix import checked, sha


def main():
    evidence = Path('validation/evidence/reference-model')
    output = evidence/'KGD-late-time-sync-floor-r1.json'
    assert not output.exists()
    plan = checked(evidence/'KGD-main-iteration80-recovery-r1-plan.json')
    qualified = evidence/'KGD-native-sync-schedule-analytic-r1.json'
    assert checked(qualified)['passed']
    start = plan['source_end']
    tau = 1e6
    end = plan['control_normalized_end'] * 999999.9999999999
    below = math.nextafter(end, -math.inf)
    step = below-start
    assert start+step == below and end-below == math.ulp(end)
    tolerance = max(1e-10, 16*math.ulp(end))
    assert tolerance/tau < 1e-12 and 1e-10 < end-below
    app = Path('.agent-runtime/damaged-grain-compliance-cohort-r1/moose_app/four_phase_fracture-opt').resolve()
    root = Path('.agent-runtime/reference-model/wilson-landis/KGD-late-time-sync-floor-r1')
    root.mkdir(exist_ok=False)
    paths = [Path(__file__), qualified,
        Path('validation/reference_model/wilson_landis/continue_kgd_iteration_budget_r2.py'),
        Path('.agent-runtime/moose/framework/src/executioners/TransientBase.C'), app,
        app.parent/'lib/libfour_phase_fracture-opt.so.0']
    os.sched_setaffinity(0, {4})
    runs = []
    for label, epsilon in [('old_absolute', 1e-10), ('precision_floor', tolerance)]:
        folder = root/label
        folder.mkdir()
        base = folder/'solution'
        text = render(tau, end, step, epsilon, [])
        text = text.replace('[Executioner]\n', '[Executioner]\n  start_time = '+repr(start)+'\n  nl_max_its = 4\n', 1)
        deck = folder/'control.i'
        deck.write_text(text)
        log = folder/'control.log'
        command = [str(app), '--n-threads=1', '-i', str(deck), 'Outputs/file_base='+str(base)]
        with log.open('x') as stream:
            result = subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT, timeout=30,
                env=dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1'))
        raw = re.sub(r'\x1b\[[0-9;]*m', '', log.read_text())
        attempts = [dict(number=int(n), time=float(t), dt=float(dt)) for n,t,dt in
            re.findall(r'^Time Step (\d+), time = (\S+), dt = (\S+)', raw, re.M)]
        with Dataset(base.with_suffix('.e')) as data:
            times = np.asarray(data['time_whole'][:])
            values = np.asarray(data['vals_nod_var1'][:])
        exact = (times-start)/tau
        errors = np.max(abs(values-exact[:, None]), axis=1)
        assert np.max(errors) < 1e-12
        runs.append(dict(label=label, exit_code=result.returncode, command=command,
            clock_tolerance=epsilon, time_attempts=attempts,
            accepted_times=times.tolist(), maximum_analytic_field_error=float(np.max(errors))))
        paths += [deck, log, base.with_suffix('.e'), base.with_suffix('.csv')]
    assert len(runs[0]['time_attempts']) >= 2
    assert runs[0]['time_attempts'][1]['dt'] < 2*math.ulp(end)
    assert runs[1]['exit_code'] == 0 and len(runs[1]['time_attempts']) == 1
    assert abs(runs[1]['accepted_times'][-1]-end) <= tolerance
    record = dict(scope=__doc__, passed=True, source_start=start, target=end,
        one_ULP_seconds=math.ulp(end), normalized_endpoint_matching_gate=1e-12,
        corrected_absolute_sync_tolerance=tolerance, runs=runs,
        old_unintended_microstep_reproduced=True, corrected_one_physical_step_only=True,
        physical_or_nonlinear_acceptance_tolerances_changed=False,
        fracture_validation=False, bindings={str(path): sha(path) for path in paths})
    output.write_text(json.dumps(record, indent=2)+'\n')
    print(output, flush=True)


if __name__ == '__main__':
    main()
