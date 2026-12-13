"""Test extension of a saved MOOSE time sequence on du/dt=1.

This infrastructure control has an exact solution. It does not verify any
fracture equation, constitutive law, physical ledger or spatial resolution.
Preserve both the ineffective recovery and the candidate restart outputs.
"""
from pathlib import Path
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import time
import traceback

import numpy as np
from netCDF4 import Dataset


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--app', required=True)
    parser.add_argument('--cpu', type=int, required=True)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    root = Path('.agent-runtime/reference-model/wilson-landis') / args.name
    output = Path('validation/evidence/reference-model') / (args.name + '.json')
    assert not root.exists() and not output.exists()
    root.mkdir()
    app = Path(args.app).resolve()
    library = app.parent / 'lib/libfour_phase_fracture-opt.so.0'
    frozen_library = sha(library)
    os.sched_setaffinity(0, {args.cpu})
    os.nice(19)
    record = dict(scope=__doc__, passed=False, runs=[], application_executed=True,
                  fracture_validation=False, full_history_restart_verified=False)
    paths = [Path(__file__), app, library]
    template = '''[Mesh]
  type = GeneratedMesh
  dim = 1
  nx = 1
[]
[Problem]
[]
[Variables]
  [u]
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
    value = 1
  []
[]
[Executioner]
  type = Transient
  solve_type = NEWTON
  end_time = END_TIME
  nl_abs_tol = 1e-12
  [TimeStepper]
    type = TimeSequenceStepper
    time_sequence = 'SEQUENCE'
    use_last_t_for_end_time = LAST_T
  []
[]
[Outputs]
  exodus = true
  checkpoint = true
[]
'''

    def run(label, sequence, end, last, extra=(), copied_prefix=None):
        base = root / label
        deck = base.with_suffix('.i')
        deck.write_text(template.replace('END_TIME', repr(end))
                        .replace('SEQUENCE', ' '.join(repr(t) for t in sequence))
                        .replace('LAST_T', 'true' if last else 'false'))
        if copied_prefix is not None:
            shutil.copyfile(copied_prefix.with_suffix('.e'), base.with_suffix('.e'))
        log = base.with_suffix('.log')
        command = [str(app), '--n-threads=1', '-i', str(deck),
                   'Outputs/file_base=' + str(base), *extra]
        started = time.time()
        with log.open('x') as stream:
            result = subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT,
                env=dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1'),
                timeout=120)
        row = dict(label=label, command=command, exit_code=result.returncode,
                   seconds=time.time() - started)
        record['runs'].append(row)
        paths.extend([deck, log])
        assert result.returncode == 0, str(log)
        field = base.with_suffix('.e')
        paths.append(field)
        with Dataset(field) as fields:
            times = np.asarray(fields['time_whole'][:], float)
            values = np.asarray(fields['vals_nod_var1'][:], float)
        row.update(times=times.tolist(), values=values.tolist())
        return base, times, values

    try:
        sequence = [0., .1, .2, .3, .4]
        direct, times, values = run('direct', sequence, .4, True)
        np.testing.assert_allclose(values, times[:, None] + np.zeros_like(values),
                                   rtol=0, atol=1e-14)
        first, first_times, first_values = run('first', sequence[:3], .2, True)
        groups = list(Path(str(first) + '_cp').glob('0002-mesh.cpa.gz'))
        assert len(groups) == 1
        checkpoint = Path(str(groups[0]).removesuffix('-mesh.cpa.gz')).resolve()
        native = list(checkpoint.parent.glob(checkpoint.name + '-*'))
        paths.extend(p for group in native for p in group.rglob('*') if p.is_file())
        _, recovered_times, recovered_values = run('recover_extended', sequence, .4, True,
            ['--recover', str(checkpoint)], copied_prefix=first)
        np.testing.assert_array_equal(recovered_times, first_times)
        np.testing.assert_array_equal(recovered_values, first_values)
        record['recovery_ignored_extension_demonstrated'] = True
        _, restarted_times, restarted_values = run('restart_extended', sequence, .4, False,
            ['Problem/restart_file_base=' + str(checkpoint)])
        record['candidate_restart_times'] = restarted_times.tolist()
        record['candidate_restart_values'] = restarted_values.tolist()
        assert restarted_times[-1] == times[-1]
        np.testing.assert_allclose(restarted_values,
            restarted_times[:, None] + np.zeros_like(restarted_values), rtol=0, atol=1e-14)
        assert restarted_times[0] == first_times[-1]
        assert set(restarted_times).issubset(set(times))
        record.update(passed=True, restart_extension_analytic_solution_verified=True,
                      restart_starts_at_saved_endpoint=True,
                      physical_fracture_overlap_still_required=True)
    except Exception as error:
        record.update(error=repr(error), traceback=traceback.format_exc())
    finally:
        record['library_sha256'] = frozen_library
        record['library_unchanged'] = sha(library) == frozen_library
        record['bindings'] = {str(p): sha(p) for p in paths if p.exists()}
        output.write_text(json.dumps(record, indent=2) + '\n')
        print(output, 'passed=', record['passed'], flush=True)
    assert record['passed'] and record['library_unchanged'], record.get('error')


if __name__ == '__main__':
    main()
