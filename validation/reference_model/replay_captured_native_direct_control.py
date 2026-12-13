"""One-step full-LU diagnostic on a byte-verified native capture.

Change only the preconditioner on the diagnostic replay. Retain the nonlinear
and true linear residual tolerances, finite material, fields and native history.
This does not qualify the capture or propagating flow before independent gates.
"""
from pathlib import Path
import argparse
import copy
import hashlib
import json
from accepted_history_snapshot import require_closed_history_data
from continue_audited_compliant_water import restart_input
import mpi_case_runner


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('capture'); parser.add_argument('--name', required=True)
    args = parser.parse_args(); E = Path('validation/evidence/reference-model')
    snapshot_path = E/(args.capture+'.json')
    native_path = E/(args.capture+'-native-checkpoint.json')
    snapshot, native = [json.loads(p.read_text()) for p in [snapshot_path, native_path]]
    assert require_closed_history_data(snapshot) and snapshot['accepted_history_snapshot']
    assert native['copy_complete'] and not native['native_restart_qualified']
    assert native['snapshot_case'] == args.capture
    assert native['expected_initial_time'] == snapshot['parameters']['end']
    sha = lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    for result in [snapshot, native]:
        for p,h in result['bindings'].items(): assert sha(p) == h, p
    original = Path('.agent-runtime/reference-model')/args.capture/'flow.i'
    assert sha(original) == snapshot['input_sha256']
    p = copy.deepcopy(snapshot['parameters'])
    assert p['grain_compliance_choice'] == 'physical' and p['beta_s'] == 1/p['material']['K_s']
    assert p['gas'] == 0. and p['mpi_ranks'] == 2
    app = Path(p['app']).resolve()
    assert sha(app.parent/'lib/libfour_phase_fracture-opt.so.0') == native['library_sha256']
    start = native['expected_initial_time']; end = start+p['dt']
    text = restart_input(original.read_text(), native['checkpoint_mesh'], native['checkpoint_base'],
                         start, end, 'native_restart_from' in p)
    baseline_text = text
    prefix, delimiter, old_pc = text.partition('[Preconditioning]\n')
    assert delimiter and 'VIReducedFieldSplitPreconditioner' in old_pc
    assert prefix.count('[Executioner]') == 1
    text = prefix + """[Preconditioning]
  [direct]
    type = SMP
    full = true
    petsc_options_iname = '-pc_type -pc_factor_mat_solver_type -mat_mumps_icntl_14 -mat_mumps_icntl_23 -mat_mumps_cntl_1 -mat_mumps_icntl_4'
    petsc_options_value = 'lu mumps 125 2048 0.0001 2'
  []
[]
"""
    assert text.partition('[Preconditioning]\n')[0] == baseline_text.partition('[Preconditioning]\n')[0]
    runtime = Path('.agent-runtime/reference-model')/args.name; runtime.mkdir(exist_ok=False)
    (runtime/'baseline-replay.i').write_text(baseline_text)
    deck = runtime/'flow.i'; deck.write_text(text)
    p.update(name=args.name, start_time=start, end=end, native_checkpoint_output=True,
        native_restart_from=args.capture, native_restart_receipt_sha256=sha(snapshot_path),
        native_checkpoint_base=native['checkpoint_base'],
        native_checkpoint_files_sha256=native['immutable_checkpoint_files_sha256'],
        captured_native_checkpoint_receipt=str(native_path),
        captured_native_checkpoint_receipt_sha256=sha(native_path),
        captured_native_replay_diagnostic=True, capture_native_restart_qualified=False,
        preconditioner_control='full coupled LU MUMPS',
        preconditioner_only_change=True, nonlinear_and_linear_tolerances_unchanged=True,
        mpi_entrypoint_source=str(Path(__file__).resolve()))
    control = runtime/'input-control.json'
    control.write_text(json.dumps(dict(scope=__doc__, parameters=p, deck=str(deck),
        deck_sha256=sha(deck), source=str(snapshot_path), source_sha256=sha(snapshot_path),
        native_capture=str(native_path), native_capture_sha256=sha(native_path),
        checkpoint_files_sha256=native['immutable_checkpoint_files_sha256'],
        preconditioner_only_change_verified=True,
        baseline_deck_sha256=sha(runtime/'baseline-replay.i')), indent=2)+'\n')
    mpi_case_runner.RANKS = p['mpi_ranks']
    mpi_case_runner.run(app, deck, Path('build/reference-model')/args.name, runtime, args.name, p)
    for path,h in native['immutable_checkpoint_files_sha256'].items(): assert sha(path) == h, path


if __name__ == '__main__':
    main()
