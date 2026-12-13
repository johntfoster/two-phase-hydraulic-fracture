"""Qualify the late trigger against the exact Q1 log(1+p) Newton sequence.

This is an algorithmic fixture. It verifies the diagnostic's trigger and
Jacobian actions; no physical mixture balance or constitutive model is tested.
"""
from pathlib import Path
import argparse
import hashlib
import json
import os
import re
import subprocess
import time

import numpy as np


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--app', required=True); parser.add_argument('--name', required=True)
    args = parser.parse_args(); sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    app = Path(args.app).resolve(); library = (app.parent/'lib/libfour_phase_fracture-opt.so.0').resolve()
    digest = sha(library); runtime = Path('.agent-runtime/reference-model')/args.name
    receipt = Path('validation/evidence/reference-model')/(args.name+'.json')
    assert not runtime.exists() and not receipt.exists(); runtime.mkdir()
    matrix = np.array([[4, 2, 1, 2], [2, 4, 2, 1], [1, 2, 4, 2], [2, 1, 2, 4]])/36
    direction = np.sin(.73*np.arange(1, 5)); direction /= abs(direction).max()
    records = []; paths = [Path(__file__), app, library]
    env = dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1'); env.pop('LD_PRELOAD', None)
    for initial in [.25, 1.]:
        for trigger in [1, 3]:
            label = f'p{initial}-call{trigger}'; deck = runtime/(label+'.i'); log = runtime/(label+'.log')
            deck.write_text(f'''[Problem]
  type = FractureLateJacobianProbeProblem
  probe_variables = p
  probe_steps = '1e-4 1e-6 1e-8'
  probe_row_blocks = true
  probe_jacobian_number = {trigger}
[]
[Mesh]
  type = GeneratedMesh
  dim = 2
  nx = 1
  ny = 1
  elem_type = QUAD9
[]
[Variables]
  [p]
    initial_condition = {initial}
  []
[]
[Materials]
  [fixture]
    type = ADParsedMaterial
    property_name = fixture_log_density
    coupled_variables = p
    expression = 'log(1+p)'
    enable_jit = true
  []
[]
[Kernels]
  [fixture]
    type = ADFractureWeakBalance
    variable = p
    local = fixture_log_density
  []
[]
[Executioner]
  type = Steady
  solve_type = NEWTON
  nl_abs_tol = 1e-13
  nl_rel_tol = 1e-13
  nl_max_its = 10
  petsc_options_iname = '-snes_type -snes_linesearch_type -ksp_type -pc_type -pc_factor_mat_solver_type'
  petsc_options_value = 'newtonls bt preonly lu mumps'
[]
[Outputs]
  csv = true
[]
''')
            observed = None
            with log.open('x') as stream:
                child = subprocess.Popen([str(app), '--n-threads=1', '-i', str(deck),
                    'Outputs/file_base=build/reference-model/'+args.name+'-'+label],
                    stdout=stream, stderr=subprocess.STDOUT, env=env)
                while child.poll() is None:
                    try:
                        proc = Path('/proc', str(child.pid))
                        libs = {line.split()[-1] for line in (proc/'maps').read_text().splitlines()
                                if 'libfour_phase_fracture-opt.so.' in line}
                        if libs:
                            observed = dict(pid=child.pid,
                                birth_ticks=int((proc/'stat').read_text().rsplit(')', 1)[1].split()[19]),
                                libraries={v: sha(v) for v in libs})
                    except OSError:
                        pass
                    time.sleep(.01)
            text = log.read_text()
            completed = child.returncode != 0 and 'JACOBIAN_ACTION_PROBE_COMPLETE' in text
            assert completed, log
            triggers = re.findall(r'LATE_JACOBIAN_TRIGGER jacobian_call=(\d+)', text)
            assert list(map(int, triggers)) == [trigger], triggers
            rows = [dict(variable=v, step=float(h), action_norm=float(a), fd_norm=float(f),
                         error_norm=float(e), relative_error=float(r)) for v,h,a,f,e,r in re.findall(
                r'JACOBIAN_ACTION variable=(\w+) step=(\S+) action_norm=(\S+) fd_norm=(\S+) error_norm=(\S+) relative_error=(\S+)', text)]
            assert len(rows) == 3
            pressure = initial
            for _ in range(trigger-1):
                pressure -= (1+pressure)*np.log1p(pressure)
            expected = float(np.linalg.norm(matrix@direction)/(1+pressure))
            error = max(abs(r['action_norm']-expected) for r in rows)
            assert error < 1e-13 and max(r['relative_error'] for r in rows) < 2e-8
            assert observed and set(observed['libraries'].values()) == {digest}
            records.append(dict(initial=initial, requested_call=trigger, expected_uniform_pressure=pressure,
                independent_action_norm=expected, maximum_action_norm_error=error, rows=rows,
                diagnostic_completed=True, expected_nonzero_exit=child.returncode, observed_process=observed))
            paths += [deck, log]; print(label, error, flush=True)
    paths += [app.parent/p for p in ['src/problems/FractureLateJacobianProbeProblem.C',
        'include/problems/FractureLateJacobianProbeProblem.h', 'src/problems/FractureJacobianProbeProblem.C',
        'include/problems/FractureJacobianProbeProblem.h']]
    passed = len(records) == 4 and sha(library) == digest
    receipt.write_text(json.dumps(dict(scope=__doc__, passed=passed, records=records,
        action_norm_gate=1e-13, relative_FD_gate=2e-8, library_sha256=digest,
        physical_equations_or_trajectory_verified=False,
        bindings={str(p): sha(p) for p in paths}), indent=2)+'\n')
    print(receipt, passed, flush=True); assert passed


if __name__ == '__main__':
    main()
