"""Execute a known accepted-step replay; compare actual initial and final fields.

Full physical and native qualification is separate from field agreement.
"""
from pathlib import Path
import argparse
import copy
import json
import os
import resource
import subprocess
import sys
import types

import numpy as np
from netCDF4 import Dataset, chartostring
from run_kgd_exodus_zero_control_r1 import equal
from verify_kgd_bracket_prefix import checked, sha
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import mpi_case_runner as runner


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('configuration')
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    B = Path('build/reference-model/wilson-landis')
    path = E / (args.configuration + '.json')
    config = checked(path)
    checked(E / 'KGD-saved-state-replay-source-r2.json')
    p = copy.deepcopy(config['parameters'])
    name = p['name']
    assert p['stage'] == 'known_accepted_step_replay' and p['known_target_guess_only']
    root = Path('.agent-runtime/reference-model/wilson-landis') / name
    output = E / (name + '-field-comparison.json')
    assert not output.exists() and not (E / (name + '.json')).exists()
    real_popen = subprocess.Popen

    def bounded():
        resource.setrlimit(resource.RLIMIT_AS, (8 * 1024**3, 8 * 1024**3))

    def launch(command, **kwargs):
        assert command[0] == 'mpiexec'
        command[:] = ['/usr/bin/timeout', '--signal=TERM', '--kill-after=10s', '1200',
            str(Path(sys.prefix) / 'bin/mpiexec'), '--bind-to', 'none', *command[1:]]
        kwargs.update(preexec_fn=bounded, start_new_session=True)
        return real_popen(command, **kwargs)

    runner.RANKS = config['target_MPI_ranks']
    runner.subprocess = types.SimpleNamespace(Popen=launch, STDOUT=subprocess.STDOUT)
    os.sched_setaffinity(0, set(config['cpus']))
    p.update(physical_case_manifest=str(path), mpi_entrypoint_source=str(Path(__file__)))
    try:
        runner.run(Path(p['app']), Path(config['deck']), B / name, root, name, p)
    except RuntimeError:
        pass
    receipt = E / (name + '.json')
    result = checked(receipt)
    assert result['exit_code'] == 0 and result['all_ranks_library_verified']
    checkpoints = sorted((B / (name + '_cp')).glob('*-mesh.cpa.gz'))
    assert checkpoints
    native = checkpoints[-1].with_name(checkpoints[-1].name.split('-mesh')[0])
    groups = list(native.parent.glob(native.name + '-*'))
    assert len(groups) == 1 + config['target_MPI_ranks']
    native_files = [q for group in groups for q in group.rglob('*') if q.is_file()]
    assert native_files
    result.update(native_checkpoint_path=str(native.resolve()),
        native_checkpoint_outputs_sha256={str(q): sha(q) for q in native_files})
    receipt.write_text(json.dumps(result, indent=2) + '\n')
    target = B / (name + '.e')
    source = B / (config['source_case'] + '.e')
    records, geometry, globals_ = [], [], []
    with Dataset(source) as a, Dataset(target) as b:
        assert set(a.variables) == set(b.variables)
        assert len(b['time_whole']) == 2
        indices = [config['initial_index'], config['target_index']]
        np.testing.assert_array_equal(a['time_whole'][indices], b['time_whole'][:])
        scalar_names = {'amplitudes_' + str(i) for i in range(9)} | {'pressure_gauge'}
        for key, variable in a.variables.items():
            if key == 'info_records':
                continue
            if 'time_step' not in variable.dimensions:
                geometry.append(dict(variable=key, exact=equal(variable[:], b[key][:])))
                continue
            for destination, index in enumerate(indices):
                expected, actual = variable[index], b[key][destination]
                if key == 'vals_glo_var':
                    names = list(chartostring(a['name_glo_var'][:]))
                    for j, label in enumerate(names):
                        globals_.append(dict(state=destination, name=str(label),
                            difference=float(actual[j] - expected[j]),
                            is_solution_scalar=label in scalar_names,
                            exact=bool(actual[j] == expected[j])))
                else:
                    difference = np.ma.filled(actual - expected, 0)
                    records.append(dict(state=destination, variable=key, exact=equal(expected, actual),
                        maximum_absolute_difference=float(np.max(abs(difference)))))
    log = root / (name + '.log')
    predictor_marker = 'KGD_SAVED_STATE_GUESS_IMPORTED' in log.read_text()
    initial_exact = all(r['exact'] for r in records + globals_
        if r['state'] == 0 and r.get('is_solution_scalar', True))
    target_exact = all(r['exact'] for r in records + globals_
        if r['state'] == 1 and r.get('is_solution_scalar', True))
    passed = initial_exact and target_exact and all(r['exact'] for r in geometry) and predictor_marker
    paths = [Path(__file__), path, receipt, source, target, log]
    output.write_text(json.dumps(dict(scope=__doc__, passed=passed,
        initial_fields_and_scalars_exact=initial_exact, target_fields_and_scalars_exact=target_exact,
        geometry_and_schema_records=geometry, field_records=records, global_records=globals_,
        predictor_marker_found=predictor_marker, real_nonzero_timestep_completed=True,
        new_physical_prediction=False, physical_replay_qualified=False,
        full_original_physical_suite_and_native_readback_required=True,
        bindings={str(q): sha(q) for q in paths}), indent=2) + '\n')
    print(output, passed, flush=True)
    assert passed


if __name__ == '__main__':
    main()
