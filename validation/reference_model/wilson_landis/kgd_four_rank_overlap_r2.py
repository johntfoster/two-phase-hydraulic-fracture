"""Time one ordinary canonical four-rank solve of an already accepted interval.

The source two-rank job continues unchanged. A frozen accepted-output snapshot
is a numerical comparison, not qualification of that job's unfinished window.
The saved-state guess helper is absent from this actual nonlinear solve.
"""
from pathlib import Path
import argparse
import copy
import json
import os
import re
import resource
import shutil
import subprocess
import sys
import time
import types

import numpy as np
from netCDF4 import Dataset, chartostring
from compare_joint_startup_scales import section
from run_kgd_exodus_zero_control_r1 import equal
from verify_kgd_bracket_prefix import checked, sha
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import mpi_case_runner as runner


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--execute', action='store_true')
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    B = Path('build/reference-model/wilson-landis')
    name = 'KGD-fine-four-rank-overlap-to0p232743-r2'
    root = Path('.agent-runtime/reference-model/wilson-landis') / name
    configuration = E / (name + '-input.json')
    source_case = 'KGD-fine-saved-state-replay-n4-r3'
    qualification_path = E / 'KGD-field-based-four-rank-conversion-qualified-r1.json'
    qualification = checked(qualification_path)
    assert qualification['passed'] and qualification['canonical_native_readback_exact']
    source = checked(E / (source_case + '.json'))
    if not args.execute:
        assert not configuration.exists() and not root.exists()
        snapshot = Path('.archive/KGD-four-rank-overlap-reference-20261210-r1')
        snapshot.mkdir(exist_ok=True)
        live_case = 'KGD-fine-continued-profile-t0p51002-r2'
        live_field = B / (live_case + '.e')
        field = snapshot / (live_case + '.e')
        if not field.exists():
            before_hash = sha(live_field)
            shutil.copy2(live_field, field)
            assert before_hash == sha(live_field) == sha(field), 'Reference changed during snapshot'
        live_root = Path('.agent-runtime/reference-model/wilson-landis') / live_case
        log_text = (live_root / (live_case + '.log')).read_text()
        blocks = re.split(r'(?=Time Step \d+, time =)', log_text)
        accepted = next(block for block in blocks if block.startswith('Time Step 27,'))
        clean = re.sub(r'\x1b\[[0-9;]*m', '', accepted)
        assert 'Solve Converged!' in clean
        duration = float(re.search(r'Finished Solving\s+\[\s*([0-9.]+) s\]', clean)[1])
        reference_log = snapshot / 'two-rank-accepted-step27.log'
        if reference_log.exists():
            assert reference_log.read_text() == accepted
        else:
            reference_log.write_text(accepted)
        if (snapshot / 'two-rank-input.i').exists():
            assert sha(snapshot / 'two-rank-input.i') == sha(live_root / 'flow.i')
        else:
            shutil.copy2(live_root / 'flow.i', snapshot / 'two-rank-input.i')
        with Dataset(field) as f:
            times = np.asarray(f['time_whole'][:])
        with Dataset(B / (source_case + '.e')) as f:
            start = float(f['time_whole'][-1])
        end = start + 20000.0
        positions = np.flatnonzero(abs(times - end) < 1e-9)
        assert len(positions) == 1
        original = Path(source['command'][source['command'].index('-i') + 1])
        before = original.read_text()
        text = before.replace('type = KGDSavedStatePredictor', 'type = SimplePredictor')
        text = re.sub(r'^    source_(?:exodus|timestep) = .*\n', '', text, flags=re.M)
        text = re.sub(r'^  start_time = .*$', '  start_time = ' + repr(start), text, flags=re.M)
        text = re.sub(r'^  end_time = .*$', '  end_time = ' + repr(end), text, flags=re.M)
        assert '  num_steps = 1\n' in text
        text = text.replace('  num_steps = 1\n', '  num_steps = 2\n')
        for title in ['Materials', 'Kernels', 'DGKernels', 'BCs', 'Bounds', 'ScalarKernels',
                      'DiracKernels', 'UserObjects', 'Postprocessors', 'Dampers', 'Outputs']:
            assert section(text, title) == section(before, title), title
        root.mkdir()
        deck = root / 'flow.i'
        deck.write_text(text)
        p = copy.deepcopy(source['parameters'])
        p.update(name=name, stage='coupled_loading', app=str(Path('moose_app/four_phase_fracture-opt').resolve()),
            start=start, end=end, mpi_ranks=4, restart_from='KGD-fine-saved-state-replay-n4-r3-selected-initial-state-r1',
            native_recovery_from=source_case, inherited_saved_states=2,
            audit_initial_reference_is_selected_source_state=True,
            fresh_Exodus_initialization=False, native_checkpoint_recovery_used=True,
            known_target_guess_only=False, numerical_overlap_control=True)
        preseed = B / (source_case + '.e')
        paths = [Path(__file__), preseed, E/(source_case+'-selected-initial-state-r1.json'), qualification_path, E / (source_case + '.json'), original,
            field, reference_log, snapshot / 'two-rank-input.i', deck]
        configuration.write_text(json.dumps(dict(scope=__doc__, input_prepared=True, parameters=p,
            deck=str(deck), checkpoint=qualification['native_checkpoint_path'], cpus=[0, 1, 5, 7],
            preseed_exodus_source=str(preseed), preseed_exodus_sha256=sha(preseed),
            wall_budget_seconds=2400, reference_field=str(field), reference_state=int(positions[0]),
            two_rank_solve_wall_seconds=duration, source_accepted_window_not_fully_qualified=True,
            material_rows_and_nonlinear_tolerances_unchanged=True,
            all_six_physical_audits_and_native_readback_required=True,
            performance_or_field_agreement_assumed=False,
            bindings={str(p): sha(p) for p in paths}), indent=2) + '\n')
        print(configuration, flush=True)
        return
    config = checked(configuration)
    p = copy.deepcopy(config['parameters'])
    app = Path(p['app'])
    assert sha(app.parent / 'lib/libfour_phase_fracture-opt.so.0') == qualification['canonical_library_sha256']
    assert not (E / (name + '.json')).exists()
    os.sched_setaffinity(0, set(config['cpus']))
    real_popen = subprocess.Popen

    def limit():
        resource.setrlimit(resource.RLIMIT_AS, (8 * 1024**3, 8 * 1024**3))

    def launch(command, **kwargs):
        assert command[0] == 'mpiexec'
        command += ['--recover', config['checkpoint']]
        command[:] = ['/usr/bin/timeout', '--signal=TERM', '--kill-after=10s',
            str(config['wall_budget_seconds']), str(Path(sys.prefix) / 'bin/mpiexec'),
            '--bind-to', 'none', *command[1:]]
        kwargs.update(preexec_fn=limit, start_new_session=True)
        return real_popen(command, **kwargs)

    runner.RANKS = 4
    runner.subprocess = types.SimpleNamespace(Popen=launch, STDOUT=subprocess.STDOUT)
    p.update(physical_case_manifest=str(configuration), mpi_entrypoint_source=str(Path(__file__)))
    preseed = Path(config['preseed_exodus_source'])
    target_field = (B / name).with_suffix('.e')
    assert not target_field.exists() and sha(preseed) == config['preseed_exodus_sha256']
    shutil.copy2(preseed, target_field)
    assert sha(target_field) == sha(preseed)
    started = time.time()
    result = runner.run(app, Path(config['deck']), B / name, root, name, p)
    result['observed_application_wall_seconds'] = time.time() - started
    with Dataset(preseed) as a, Dataset(target_field) as b:
        count = len(a['time_whole'])
        assert count == 2 and len(b['time_whole']) == 3
        prefix = {key: equal(variable[:], b[key][:count])
            for key, variable in a.variables.items() if 'time_step' in variable.dimensions}
        assert all(prefix.values()), prefix
    result['inherited_saved_output_prefix_exact'] = True
    result['inherited_saved_output_states'] = count
    checkpoints = sorted((B / (name + '_cp')).glob('*-mesh.cpa.gz'))
    assert checkpoints
    checkpoint = checkpoints[-1].with_name(checkpoints[-1].name.split('-mesh')[0])
    result['native_checkpoint_path'] = str(checkpoint.resolve())
    (E / (name + '.json')).write_text(json.dumps(result, indent=2) + '\n')
    with Dataset(config['reference_field']) as a, Dataset((B / name).with_suffix('.e')) as b:
        assert float(b['time_whole'][-1]) == p['end']
        differences = {}
        for key, variable in a.variables.items():
            if 'time_step' not in variable.dimensions or key in ['time_whole', 'vals_glo_var']:
                continue
            differences[key] = float(np.max(abs(np.ma.filled(
                b[key][-1] - variable[config['reference_state']], 0))))
        names = list(chartostring(a['name_glo_var'][:]))
        before = np.asarray(a['vals_glo_var'][config['reference_state']])
        after = np.asarray(b['vals_glo_var'][-1])
        global_differences = {str(n): float(v) for n, v in zip(names, after - before)}
    log = root / (name + '.log')
    text = re.sub(r'\x1b\[[0-9;]*m', '', log.read_text())
    duration = float(re.search(r'Finished Solving\s+\[\s*([0-9.]+) s\]', text)[1])
    output = E / (name + '-comparison.json')
    paths = [Path(__file__), configuration, E / (name + '.json'), (B / name).with_suffix('.e'), log]
    output.write_text(json.dumps(dict(scope=__doc__, comparison_completed=True,
        four_rank_solve_wall_seconds=duration, two_rank_solve_wall_seconds=config['two_rank_solve_wall_seconds'],
        solve_wall_ratio=duration / config['two_rank_solve_wall_seconds'],
        field_maximum_absolute_differences=differences, signed_global_differences=global_differences,
        physical_history_qualified=False, production_continuation_promoted=False,
        preseeded_output_prefix_exact=True, inherited_saved_states=2,
        bindings={str(q): sha(q) for q in paths}), indent=2) + '\n')
    print(output, flush=True)


if __name__ == '__main__':
    main()
