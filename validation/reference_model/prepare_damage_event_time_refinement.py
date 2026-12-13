"""Prepare native-restart timestep controls around the measured growth events.

Use the audited closed time20 checkpoint for state/history, and immutable
accepted output only for target times. Generate a replay control and half/
quarter event intervals without running a new nonlinear solve.
"""
from pathlib import Path
import argparse
import copy
import hashlib
import json
import re
import numpy as np
from netCDF4 import Dataset
from continue_audited_compliant_water import restart_input


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name', required=True)
    parser.add_argument('--focus-state', type=int, default=167)
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    output = E/(args.name+'.json'); assert not output.exists()
    source_name = 'physical-grain-water-n24-native-t20-r1'
    source_path = E/(source_name+'.json'); source = json.loads(source_path.read_text())
    assert source['exit_code'] == 0 and source['all_ranks_library_verified']
    parameters = source['parameters']
    assert parameters['grain_compliance_choice'] == 'physical' and parameters['beta_s'] == 1/parameters['material']['K_s']
    sha = lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    paths = [Path(__file__), source_path]
    gates = [E/('physical-grain-water-n24-t20-'+n+'-r1.json') for n in
             ['mass', 'admissibility', 'essential-work', 'fluid-work']]
    for p in [source_path, *gates]:
        record = json.loads(p.read_text())
        if p in gates: assert record['passed'] and record['case'] == source_name
        for f, h in record['bindings'].items(): assert sha(f) == h, f
    paths.extend(gates)
    snapshot_path = E/'physical-water-n24-growth-accepted-snapshot-r1.json'
    snapshot = json.loads(snapshot_path.read_text()); assert snapshot['snapshot_capture_passed']
    for f, h in snapshot['bindings'].items(): assert sha(f) == h, f
    field = Path('build/reference-model/physical-water-n24-growth-accepted-snapshot-r1.e')
    with Dataset(field) as data: times = np.asarray(data['time_whole'][:])
    start = float(source['history'][-1]['time'])
    assert times[0] == start == 20. and np.all(np.diff(times) > 0)
    assert 0 < args.focus_state < len(times)-1
    original_path = Path('.agent-runtime/reference-model')/source_name/'flow.i'
    assert sha(original_path) == source['input_sha256']
    text = original_path.read_text()
    assert '  [TimeStepper]' not in text
    cpdir = Path('build/reference-model')/(source_name+'_cp')
    checkpoints = sorted(cpdir.glob('*-mesh.cpa.gz')); assert checkpoints
    mesh = checkpoints[-1]; checkpoint = Path(str(mesh).removesuffix('-mesh.cpa.gz')).resolve()
    checkpoint_files = [p for p in cpdir.iterdir() if p.is_file()]
    checkpoint_hashes = {str(p):sha(p) for p in checkpoint_files}
    base = restart_input(text, mesh, checkpoint, start, float(times[-1]), 'native_restart_from' in parameters)
    match = re.search(r'^  dtmin = (\S+)$', base, re.M); assert match
    old_dtmin = float(match[1])
    folder = Path('.agent-runtime/reference-model')/args.name; folder.mkdir(exist_ok=False)
    rows = []
    for factor in [1, 2, 4]:
        sequence = list(times[:args.focus_state+1])
        for left, right in zip(times[args.focus_state:-1], times[args.focus_state+1:]):
            sequence.extend([left+(right-left)*j/factor for j in range(1, factor)])
            sequence.append(right)
        sequence = np.asarray(sequence)
        assert np.all(np.diff(sequence) > 0) and sequence[0] == start and sequence[-1] == times[-1]
        assert set(times).issubset(sequence)
        if factor == 1: assert np.array_equal(sequence, times)
        assert np.min(np.diff(sequence)) >= old_dtmin/factor-1e-13
        stepper = '  [TimeStepper]\n    type = TimeSequenceStepper\n    time_sequence = '+"'"+' '.join(f'{t:.17g}' for t in sequence)+"'\n  []\n"
        candidate = base.replace('[Executioner]\n', '[Executioner]\n'+stepper)
        candidate, count = re.subn(r'^  dtmin = .*$', f'  dtmin = {old_dtmin/factor:.17g}', candidate, flags=re.M)
        assert count == 1
        undo = candidate.replace(stepper, '')
        undo = re.sub(r'^  dtmin = .*$', match[0], undo, flags=re.M)
        assert undo == base, 'Only the timestep sequence and proportional cutback floor may differ.'
        deck = folder/f'factor{factor}.i'; deck.write_text(candidate)
        rows.append(dict(factor=factor, deck=str(deck), intervals=len(sequence)-1,
            minimum_planned_dt=float(np.min(np.diff(sequence))),
            maximum_event_dt=float(np.max(np.diff(sequence[args.focus_state:]))),
            dtmin=old_dtmin/factor, all_original_target_times_retained=True,
            exact_replay_time_grid=factor == 1, nonlinear_solve_requested=False))
        paths.append(deck)
    paths += [snapshot_path, field, original_path, *checkpoint_files,
              Path(__file__).with_name('continue_audited_compliant_water.py')]
    assert all(sha(p) == h for p, h in checkpoint_hashes.items())
    output.write_text(json.dumps(dict(scope=__doc__, passed_input_plan=True, controls=rows,
        source_checkpoint_case=source_name, native_checkpoint_base=str(checkpoint),
        checkpoint_files_sha256=checkpoint_hashes, focus_saved_state=args.focus_state,
        focus_time=float(times[args.focus_state]), final_time=float(times[-1]),
        state_imported_from_audited_native_checkpoint=True,
        live_snapshot_used_only_for_target_times=True,
        physics_mesh_loads_and_solver_tolerances_unchanged=True,
        native_transfer_and_replay_control_acceptance_established=False,
        time_step_convergence_verified=False, physical_propagation_acceptance_established=False,
        bindings={str(p):sha(p) for p in paths}), indent=2)+'\n')
    print(output, [(r['factor'], r['intervals']) for r in rows], flush=True)


if __name__ == '__main__':
    main()
