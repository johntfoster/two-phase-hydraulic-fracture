"""Execute a zero-advance fresh Exodus initialization and compare saved fields."""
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
from verify_kgd_bracket_prefix import checked, sha
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import mpi_case_runner as runner


def equal(a, b):
    return (a.shape == b.shape
        and np.array_equal(np.ma.getmaskarray(a), np.ma.getmaskarray(b))
        and np.array_equal(np.ma.filled(a, 0), np.ma.filled(b, 0)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('configuration')
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    B = Path('build/reference-model/wilson-landis')
    config_path = E / (args.configuration + '.json')
    config = checked(config_path)
    p = copy.deepcopy(config['parameters'])
    name = p['name']
    output = E / (name + '-field-comparison.json')
    assert not output.exists() and not (E / (name + '.json')).exists()
    assert p['stage'] == 'portable_initialization_control' and p['zero_new_advances_required']
    root = Path('.agent-runtime/reference-model/wilson-landis') / name
    app = Path(p['app']).resolve()
    source_path = E / (config['source_case'] + '.json')
    source = checked(source_path)
    assert sha(app.parent / 'lib/libfour_phase_fracture-opt.so.0') == source['library_sha256']
    real_popen = subprocess.Popen

    def bounded():
        resource.setrlimit(resource.RLIMIT_AS, (8 * 1024**3, 8 * 1024**3))

    def launch(command, **kwargs):
        assert command[0] == 'mpiexec'
        command[:] = ['/usr/bin/timeout', '--signal=TERM', '--kill-after=10s', '420',
            str(Path(sys.prefix) / 'bin/mpiexec'), '--bind-to', 'none', *command[1:]]
        kwargs.update(preexec_fn=bounded, start_new_session=True)
        return real_popen(command, **kwargs)

    runner.RANKS = config['target_MPI_ranks']
    runner.subprocess = types.SimpleNamespace(Popen=launch, STDOUT=subprocess.STDOUT)
    os.sched_setaffinity(0, set(config['cpus']))
    p.update(physical_case_manifest=str(config_path), mpi_entrypoint_source=str(Path(__file__)))
    try:
        runner.run(app, Path(config['deck']), B / name, root, name, p)
    except RuntimeError:
        pass
    receipt = E / (name + '.json')
    result = checked(receipt)
    assert result['exit_code'] == 0 and result['all_ranks_library_verified']
    source_field = B / (config['source_case'] + '.e')
    target_field = B / (name + '.e')
    records, geometry, globals_ = [], [], []
    with Dataset(source_field) as a, Dataset(target_field) as b:
        assert set(a.variables) == set(b.variables), 'Output variable inventory changed'
        assert len(b['time_whole']) == 1
        assert float(b['time_whole'][0]) == config['selected_time']
        source_index = config['selected_source_index']
        scalar_names = {'amplitudes_' + str(i) for i in range(9)} | {'pressure_gauge'}
        for key, variable in a.variables.items():
            if key == 'info_records':
                # Embedded input text describes the fresh initialization deck.
                continue
            if 'time_step' not in variable.dimensions:
                geometry.append(dict(variable=key, exact=equal(variable[:], b[key][:])))
                continue
            expected, actual = variable[source_index], b[key][0]
            if key == 'vals_glo_var':
                names = list(chartostring(a['name_glo_var'][:]))
                for i, label in enumerate(names):
                    globals_.append(dict(name=str(label), source=float(expected[i]), actual=float(actual[i]),
                        difference=float(actual[i] - expected[i]),
                        is_solution_scalar=label in scalar_names,
                        exact=bool(actual[i] == expected[i])))
                continue
            difference = np.ma.filled(actual - expected, 0)
            records.append(dict(variable=key, exact=equal(expected, actual),
                maximum_absolute_difference=float(np.max(abs(difference)))))
    passed = (all(row['exact'] for row in geometry) and all(row['exact'] for row in records)
        and all(row['exact'] for row in globals_ if row['is_solution_scalar']))
    paths = [Path(__file__), config_path, source_path, receipt, source_field, target_field]
    output.write_text(json.dumps(dict(scope=__doc__, passed=passed,
        source_MPI_ranks=config['source_MPI_ranks'], target_MPI_ranks=config['target_MPI_ranks'],
        selected_source_state=config['selected_source_index'], selected_time=config['selected_time'],
        saved_output_states=1, no_new_advances=True, field_records=records,
        geometry_and_schema_records=geometry, global_records=globals_,
        all_field_arrays_exact=all(row['exact'] for row in records),
        all_solution_scalars_exact=all(row['exact'] for row in globals_ if row['is_solution_scalar']),
        postprocessor_roundoff_reported_separately=True,
        native_checkpoint_recovery_used=False, physical_advance_qualified=False,
        first_step_predictor_history_not_restored=True,
        future_actual_overlap_and_all_physical_gates_required=True,
        bindings={str(path): sha(path) for path in paths}), indent=2) + '\n')
    print(output, passed, flush=True)
    assert passed


if __name__ == '__main__':
    main()
