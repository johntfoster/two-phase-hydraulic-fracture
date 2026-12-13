"""Check bounded native recovery of a complete prescribed time sequence.

This infrastructure fixture solves du/dt=1 on one element. It is not
evidence for the fracture equations or their spatial and temporal accuracy.
Run inside the verified MOOSE environment with a separately frozen app.
"""
from pathlib import Path
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import time

import netCDF4
import numpy as np


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--app', required=True)
    parser.add_argument('--name', default='KGD-time-sequence-native-recovery-r1')
    parser.add_argument('--cpu', type=int, default=8)
    args = parser.parse_args()
    app = Path(args.app).resolve()
    library = app.parent / 'lib/libfour_phase_fracture-opt.so.0'
    digest = sha(library)
    root = Path('.agent-runtime/reference-model/wilson-landis') / args.name
    root.mkdir(exist_ok=False)
    os.sched_setaffinity(0, {args.cpu})
    deck = root / 'fixture.i'
    deck.write_text('''[Mesh]
  type = GeneratedMesh
  dim = 1
  nx = 1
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
  end_time = 0.4
  num_steps = 4
  nl_abs_tol = 1e-12
  [TimeStepper]
    type = TimeSequenceStepper
    time_sequence = '0 0.1 0.2 0.3 0.4'
    use_last_t_for_end_time = true
  []
[]
[Outputs]
  exodus = true
  checkpoint = true
[]
''')
    runs = []

    def run(label, base, extra):
        command = [str(app), '--n-threads=1', '-i', str(deck),
                   'Outputs/file_base=' + str(base), *extra]
        log = root / (label + '.log')
        started = time.time()
        with log.open('x') as stream:
            result = subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT,
                                    env=dict(os.environ, OMP_NUM_THREADS='1',
                                             OPENBLAS_NUM_THREADS='1'), timeout=120)
        runs.append(dict(label=label, command=command, exit_code=result.returncode,
                         seconds=time.time()-started, log=str(log)))
        assert result.returncode == 0, log

    def fields(base):
        with netCDF4.Dataset(str(base)+'.e') as data:
            return (np.array(data['time_whole'][:]),
                    np.array(data['vals_nod_var1'][:]))

    direct = root / 'direct'
    first = root / 'first'
    resumed = root / 'resumed'
    run('direct', direct, [])
    run('first', first, ['Executioner/num_steps=2'])
    first_times, first_values = fields(first)
    np.testing.assert_allclose(first_times, [0, .1, .2], rtol=0, atol=1e-15)
    candidates = sorted((root / 'first_cp').glob('*-mesh.cpa.gz'))
    assert candidates, 'Native checkpoint mesh missing'
    checkpoint = Path(str(candidates[-1]).removesuffix('-mesh.cpa.gz'))
    shutil.copyfile(str(first)+'.e', str(resumed)+'.e')
    run('resumed', resumed, ['--recover', str(checkpoint), 'Executioner/num_steps=4'])
    times, values = fields(resumed)
    direct_times, direct_values = fields(direct)
    np.testing.assert_array_equal(times, direct_times)
    np.testing.assert_array_equal(values[:len(first_times)], first_values)
    np.testing.assert_allclose(values, direct_values, rtol=0, atol=1e-14)
    np.testing.assert_allclose(values, np.broadcast_to(times[:, None], values.shape),
                               rtol=0, atol=1e-14)
    assert sha(library) == digest
    paths = [Path(__file__), deck, app, library, *root.glob('*.log')]
    paths.extend(root.rglob('*.e'))
    result = dict(scope=__doc__, passed=True, runs=runs,
                  prescribed_times=[0, .1, .2, .3, .4],
                  first_chunk_times=first_times.tolist(), recovered_times=times.tolist(),
                  inherited_fields_exact=True, analytic_solution_verified=True,
                  maximum_direct_recovery_difference=float(np.max(abs(values-direct_values))),
                  library_sha256=digest, library_unchanged=True,
                  fracture_validation=False,
                  bindings={str(p): sha(p) for p in paths})
    output = Path('validation/evidence/reference-model') / (args.name+'.json')
    assert not output.exists()
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(output)


if __name__ == '__main__':
    main()
