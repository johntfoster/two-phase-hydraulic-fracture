"""Check native IterationAdaptiveDT recovery on the actual future KGD time grid.

The exact control solves u_dot=1/tau, u(0)=0. It tests synchronization and
native history preservation only. It establishes no fracture solution,
temporal accuracy or physical acceptance.
"""
from pathlib import Path
import json
import os
import shutil
import signal
import subprocess
import sys
import time
import traceback
import numpy as np
from netCDF4 import Dataset

from verify_kgd_bracket_prefix import checked, compare_prefix, sha


def render(tau, end, step, epsilon, knots):
    schedule = ''
    if len(knots):
        schedule = ("    time_t = '"+' '.join(repr(float(t)) for t in knots)+"'\n"
                    "    time_dt = '"+' '.join(repr(step) for _ in knots)+"'\n")
    return '''[Mesh]
  type = GeneratedMesh
  dim = 1
  nx = 2
[]
[Variables]
  [u]
    order = FIRST
  []
[]
[Kernels]
  [time]
    type = TimeDerivative
    variable = u
  []
  [source]
    type = BodyForce
    variable = u
    value = '''+repr(1/tau)+'''
  []
[]
[Postprocessors]
  [mean]
    type = ElementAverageValue
    variable = u
  []
[]
[Executioner]
  type = Transient
  solve_type = NEWTON
  scheme = implicit-euler
  end_time = '''+repr(end)+'''
  dtmax = '''+repr(step)+'''
  dtmin = 1e-6
  timestep_tolerance = '''+repr(epsilon)+'''
  nl_abs_tol = 1e-13
  nl_rel_tol = 1e-13
  petsc_options_iname = '-ksp_type -pc_type'
  petsc_options_value = 'preonly lu'
  [TimeStepper]
    type = IterationAdaptiveDT
    dt = '''+repr(step)+'''
    reset_dt = true
    optimal_iterations = 40
    iteration_window = 8
    growth_factor = 1.25
    cutback_factor = 0.5
'''+schedule+'''  []
[]
[Outputs]
  exodus = true
  csv = true
  checkpoint = true
[]
'''


def main():
    name = 'KGD-native-sync-schedule-analytic-r1'
    root = Path('.agent-runtime/reference-model/wilson-landis') / name
    root.mkdir(exist_ok=False)
    evidence = Path('validation/evidence/reference-model')
    output = evidence / (name+'.json')
    assert not output.exists()
    source_name = 'KGD-eta0p005-matched-growth-step16-r1'
    baseline_name = 'KGD-constraint-profile-range-mpi4-t0p51002-r2'
    source_receipt, baseline_receipt = [evidence / (n+'.json') for n in [source_name, baseline_name]]
    source, baseline = checked(source_receipt), checked(baseline_receipt)
    tau = source['parameters']['time_scale']
    ratio = tau/baseline['parameters']['time_scale']
    assert ratio == 8
    b = Path('build/reference-model/wilson-landis')
    source_field, baseline_field = [b / (n+'.e') for n in [source_name, baseline_name]]
    with Dataset(source_field) as ds, Dataset(baseline_field) as db:
        current = np.asarray(ds['time_whole'][:], float)
        reference = np.asarray(db['time_whole'][:], float)*ratio
    assert len(current) == 17 and len(reference) == 43
    np.testing.assert_allclose(current/tau, reference[:len(current)]/tau, rtol=0, atol=1e-12)
    future = reference[len(current):]
    assert len(future) == 26
    step = .02*tau
    end = float(future[-1])
    epsilon = float(16*np.spacing(end))
    assert epsilon/tau < 1e-12
    app = Path(source['parameters']['app']).resolve()
    library = app.parent / 'lib/libfour_phase_fracture-opt.so.0'
    assert sha(library) == source['library_sha256']
    os.sched_setaffinity(0, {13})
    paths = [Path(__file__), source_receipt, baseline_receipt, source_field, baseline_field,
             app, library, Path('.agent-runtime/moose/framework/src/timesteppers/IterationAdaptiveDT.C'),
             Path('.agent-runtime/moose/framework/src/timesteppers/TimeStepper.C')]
    result = dict(scope=__doc__, passed=False, future_normalized_times=(future/tau).tolist(),
        future_time_count=len(future), physical_time_scale=tau,
        absolute_sync_tolerance=epsilon, normalized_sync_tolerance=epsilon/tau,
        normalized_matching_gate=1e-12, physical_equations_or_tolerances_changed=False,
        fracture_validation=False, production_schedule_adopted=False, runs=[])

    def run(label, text, recovery=None, copy_from=None):
        case = root / label
        case.mkdir()
        deck, base = case / 'control.i', case / 'solution'
        deck.write_text(text)
        if copy_from is not None:
            for suffix in ['.e', '.csv']:
                shutil.copyfile(copy_from.with_suffix(suffix), base.with_suffix(suffix))
        command = [str(Path(sys.prefix)/'bin/mpiexec'), '--bind-to', 'none', '-n', '1',
                   str(app), '--n-threads=1', '-i', str(deck), 'Outputs/file_base='+str(base)]
        if recovery:
            command += ['--recover', str(recovery)]
        log = case / 'control.log'
        observed = {}
        started = time.time()
        with log.open('x') as stream:
            child = subprocess.Popen(command, stdout=stream, stderr=subprocess.STDOUT, start_new_session=True,
                env=dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1'))
            while child.poll() is None:
                # Open MPI workers advertise their rank in the environment.
                for proc in Path('/proc').iterdir():
                    if not proc.name.isdigit() or proc.name in observed:
                        continue
                    try:
                        if str(deck).encode() not in (proc/'cmdline').read_bytes():
                            continue
                        if b'OMPI_COMM_WORLD_RANK=0\0' not in (proc/'environ').read_bytes():
                            continue
                        loaded = {v.split()[-1] for v in (proc/'maps').read_text().splitlines()
                                  if 'libfour_phase_fracture-opt.so.' in v}
                        if loaded:
                            observed[proc.name] = dict(libraries={v: sha(v) for v in loaded},
                                birth_ticks=int((proc/'stat').read_text().rsplit(')', 1)[1].split()[19]))
                    except (OSError, ProcessLookupError):
                        pass
                if time.time()-started > 60:
                    os.killpg(child.pid, signal.SIGTERM)
                    child.wait(timeout=10)
                    raise RuntimeError('Exact scheduler control exceeded its declared 60-second cap')
                time.sleep(.05)
        result['runs'].append(dict(label=label, command=command, exit_code=child.returncode,
                                   elapsed_seconds=time.time()-started, observed_rank_libraries=observed))
        paths.extend([deck, log])
        assert child.returncode == 0, log.read_text(errors='replace')[-2500:]
        assert observed and all(set(v['libraries'].values()) == {source['library_sha256']} for v in observed.values())
        with Dataset(base.with_suffix('.e')) as ds:
            times = np.asarray(ds['time_whole'][:], float)
            values = np.asarray(ds['vals_nod_var1'][:], float)
        error = float(np.max(np.abs(values-times[:, None]/tau)))
        assert error < 2e-12
        result['runs'][-1]['maximum_exact_solution_error'] = error
        result['runs'][-1]['saved_times'] = times.tolist()
        paths.extend([base.with_suffix('.e'), base.with_suffix('.csv')])
        return base, times, values

    try:
        seed, seed_times, _ = run('seed', render(tau, float(current[-1]), step, epsilon, []))
        cpdir = Path(str(seed)+'_cp')
        step_id = str(len(seed_times)-1).zfill(4)
        groups = list(cpdir.glob(step_id+'-*'))
        assert len(groups) == 2 and all(g.is_dir() for g in groups)
        checkpoint = (cpdir/step_id).resolve()
        paths.extend([p for g in groups for p in g.rglob('*') if p.is_file()])
        recovered, recovered_times, recovered_values = run('recovered', render(tau, end, step, epsilon, future),
            recovery=checkpoint, copy_from=seed)
        counts = compare_prefix(seed.with_suffix('.e'), recovered.with_suffix('.e'))
        expected = np.concatenate([seed_times, future])
        assert len(recovered_times) == len(expected)
        np.testing.assert_allclose(recovered_times/tau, expected/tau, rtol=0, atol=1e-12)
        uninterrupted, fresh_times, fresh_values = run('uninterrupted',
            render(tau, end, step, epsilon, np.concatenate([seed_times[1:], future])))
        assert len(fresh_times) == len(expected)
        np.testing.assert_allclose(fresh_times/tau, recovered_times/tau, rtol=0, atol=1e-12)
        np.testing.assert_allclose(fresh_values, recovered_values, rtol=0, atol=2e-12)
        result.update(passed=True, native_inherited_prefix=counts, exactly_26_new_states_verified=True,
            recovery_and_uninterrupted_histories_agree=True,
            maximum_normalized_schedule_error=float(np.max(np.abs(recovered_times/tau-expected/tau))))
    except Exception as error:
        result.update(error=repr(error), traceback=traceback.format_exc())
        raise
    finally:
        result['bindings'] = {str(p): sha(p) for p in paths}
        output.write_text(json.dumps(result, indent=2)+'\n')
        print(output, result['passed'], flush=True)


if __name__ == '__main__':
    main()
