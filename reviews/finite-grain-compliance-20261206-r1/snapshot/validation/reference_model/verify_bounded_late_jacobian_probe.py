"""Qualify bounded directions, late triggers and scalar coefficient actions.

Use independent Q1 quadrature matrices, exact scalar diagonal actions and
the uniform Newton sequence for log(1+p)-log(1.2). Include an affine nodal
state touching both bounds and a rejected step that crosses a bound.
These algorithmic fixtures verify no physical phase balance.
"""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import os
import re
import subprocess
import sys
import time
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent/'wilson_landis'))
from recover_late_jacobian_log import recover


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--app', required=True); parser.add_argument('--name', required=True)
    args = parser.parse_args(); sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    app = Path(args.app).resolve(); library = (app.parent/'lib/libfour_phase_fracture-opt.so.0').resolve()
    digest = sha(library); runtime = Path('.agent-runtime/reference-model')/args.name
    output = Path('validation/evidence/reference-model')/(args.name+'.json')
    assert not runtime.exists() and not output.exists(); runtime.mkdir()
    fixtures = [(f'p{value}-call{call}', str(value), value, call, False)
                for value in [.5, .75] for call in [1, 3]]
    fixtures += [('affine-endpoints', '.3*x+.7*y', None, 1, False),
                 ('rejected-bound-crossing', '.3*x+.7*y', None, 1, True)]
    records = []; paths = [Path(__file__), app, library]
    env = dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1'); env.pop('LD_PRELOAD', None)
    for label, expression, initial, trigger, reject in fixtures:
        deck = runtime/(label+'.i'); log = runtime/(label+'.log')
        prefix = (runtime/(label+'-direction')).resolve()
        steps = '1' if reject else '1e-4 1e-6 1e-8'
        deck.write_text(f'''[Problem]
  type = FractureBoundedLateJacobianProbeProblem
  probe_variables = 'p a'
  probe_bounded_variables = p
  probe_steps = '{steps}'
  probe_row_blocks = true
  probe_jacobian_number = {trigger}
  probe_direction_output = {prefix}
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
  []
  [a]
    family = SCALAR
    order = FIRST
    initial_condition = .6
  []
[]
[Functions]
  [initial]
    type = ParsedFunction
    expression = '{expression}'
  []
[]
[ICs]
  [p]
    type = FunctionIC
    variable = p
    function = initial
  []
[]
[Materials]
  [fixture]
    type = ADParsedMaterial
    property_name = fixture_log
    coupled_variables = p
    expression = 'log(1+p)-log(1.2)'
    enable_jit = true
  []
[]
[Kernels]
  [fixture]
    type = ADFractureWeakBalance
    variable = p
    local = fixture_log
  []
[]
[ScalarKernels]
  [fixture]
    type = ParsedODEKernel
    variable = a
    expression = '2*(a-.3)'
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
  [Quadrature]
    order = SEVENTH
  []
[]
''')
        observed = None
        with log.open('x') as stream:
            child = subprocess.Popen([str(app), '--n-threads=1', '-i', str(deck)],
                stdout=stream, stderr=subprocess.STDOUT, env=env)
            while child.poll() is None:
                try:
                    proc = Path('/proc', str(child.pid)); libs = {v.split()[-1]
                        for v in (proc/'maps').read_text().splitlines() if 'libfour_phase_fracture-opt.so.' in v}
                    if libs:
                        observed = dict(pid=child.pid, libraries={p: sha(p) for p in libs})
                except OSError:
                    pass
                time.sleep(.02)
        content = log.read_text(); assert child.returncode != 0
        assert observed and set(observed['libraries'].values()) == {digest}
        paths += [deck, log]+list(runtime.glob(label+'-direction.*.csv'))
        if reject:
            assert 'Bounded diagnostic step crosses a coefficient bound' in content
            assert 'JACOBIAN_ACTION_PROBE_COMPLETE' not in content
            records.append(dict(label=label, expected_bound_rejection=True, exit_code=child.returncode))
            continue
        parsed = recover(content); assert parsed['completion_marker_present']
        assert parsed['trigger_calls'] == [trigger] and len(parsed['actions']) == 6
        assert len(parsed['row_blocks']) == 12 and not parsed['missing_row_blocks']
        rows = list(csv.DictReader(Path(str(prefix)+'.p.0.csv').open()))
        assert len(rows) == 4
        pressure = initial
        if pressure is not None:
            for _ in range(trigger-1):
                pressure -= (1+pressure)*np.log((1+pressure)/1.2)
        coordinates = [(0.,0.), (1.,0.), (1.,1.), (0.,1.)]
        ordered = [next(row for row in rows if (float(row['x']), float(row['y'])) == xy)
                   for xy in coordinates]
        values = np.array([pressure if pressure is not None else .3*x+.7*y for x,y in coordinates])
        dofs = np.array([int(row['dof']) for row in ordered])
        expected_direction = values*(1-values)*np.sin(.73*(dofs+1))
        expected_direction /= abs(expected_direction).max()
        actual_direction = np.array([float(row['direction']) for row in ordered])
        np.testing.assert_allclose(actual_direction, expected_direction, rtol=0, atol=2e-15)
        assert np.all(actual_direction[(values == 0)|(values == 1)] == 0)
        matrix = np.zeros((4,4)); points, weights = np.polynomial.legendre.leggauss(4)
        for xi, wi in zip(points, weights):
            for eta, wj in zip(points, weights):
                N = np.array([(1-xi)*(1-eta), (1+xi)*(1-eta),
                              (1+xi)*(1+eta), (1-xi)*(1+eta)])/4
                matrix += wi*wj/4*np.outer(N,N)/(1+N@values)
        scalar_dofs = np.array(sorted(set(range(5))-set(dofs)))
        assert len(scalar_dofs) == 1
        scalar_direction = np.sin(.73*(scalar_dofs+1)); scalar_direction /= abs(scalar_direction).max()
        expected = dict(p=float(np.linalg.norm(matrix@actual_direction)),
                        a=float(2*np.linalg.norm(scalar_direction)))
        error = max(abs(row['action_norm']-expected[row['variable']]) for row in parsed['actions'])
        assert error < 1e-13 and max(row['relative_error'] for row in parsed['actions']) < 2e-8
        records.append(dict(label=label, requested_trigger=trigger, maximum_action_error=error,
                            direction=actual_direction.tolist(), independent_action_norms=expected,
                            actions=parsed['actions'], exit_code=child.returncode))
        print(label, error, flush=True)
    paths += [app.parent/'src/problems/FractureBoundedLateJacobianProbeProblem.C',
              app.parent/'include/problems/FractureBoundedLateJacobianProbeProblem.h']
    passed = len(records) == 6 and sha(library) == digest
    output.write_text(json.dumps(dict(scope=__doc__, passed=passed, records=records,
        action_norm_gate=1e-13, relative_FD_gate=2e-8, library_sha256=digest,
        physical_equations_verified=False, bindings={str(p): sha(p) for p in paths}), indent=2)+'\n')
    print(output, passed, flush=True); assert passed


if __name__ == '__main__':
    main()
