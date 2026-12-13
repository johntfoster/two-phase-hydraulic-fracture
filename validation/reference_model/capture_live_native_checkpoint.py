"""Copy a live native checkpoint with closed output, without qualifying restart.

Verify source bytes and live-library identities before and after capture.
The copied checkpoint must pass a native initialization and overlapping-step
replay before it can supply a time-refinement campaign.
"""
from pathlib import Path
import argparse
import hashlib
import json
import shutil
import time
from accepted_history_snapshot import capture, live_workers, require_closed_history_data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source'); parser.add_argument('--name', required=True)
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    output = E/(args.name+'-native-checkpoint.json'); assert not output.exists()
    state_path = Path('.agent-runtime/detached-launches')/(args.source+'-state.json')
    assert not (E/(args.source+'.json')).exists(), 'Use the completed-run restart route for terminal data.'
    capture(args.source, args.name)
    snapshot_path = E/(args.name+'.json'); snapshot = json.loads(snapshot_path.read_text())
    assert require_closed_history_data(snapshot) and not snapshot['snapshot_restart_qualified']
    assert snapshot['parameters']['native_checkpoint_output'] is False
    manifest_path = Path(snapshot['snapshot_capture_manifest'])
    manifest = json.loads(manifest_path.read_text())
    assert manifest['source_parameters']['native_checkpoint_output']
    library = snapshot['library_sha256']
    witnesses = live_workers(json.loads(state_path.read_text()), library)
    source = Path('build/reference-model')/(args.source+'_cp')
    groups = sorted(source.glob('*-mesh.cpa.gz'), key=lambda p:int(p.name.split('-')[0]))
    assert groups
    mesh = groups[-1]; prefix = mesh.name.removesuffix('-mesh.cpa.gz')
    roots = sorted(source.glob(prefix+'-*'))
    assert len(roots) == 1+manifest['source_parameters']['mpi_ranks']
    assert {p.name for p in roots} == {prefix+'-mesh.cpa.gz', *[
        prefix+f'-restart-{rank}.rd' for rank in range(manifest['source_parameters']['mpi_ranks'])]}
    files = [p for root in roots for p in root.rglob('*') if p.is_file()]
    assert files and all(root.is_dir() for root in roots)
    sha = lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    original = {str(p):sha(p) for p in files}
    target = Path('.agent-runtime/reference-model')/args.name/'native-checkpoint'
    target.mkdir(exist_ok=False)
    for root in roots: shutil.copytree(root, target/root.name)
    for p,h in original.items():
        assert sha(p) == h == sha(target/Path(p).relative_to(source)), p
    assert {str(p):sha(p) for root in roots for p in root.rglob('*') if p.is_file()} == original
    for p,h in manifest['source_pair_sha256'].items():
        assert sha(p) == h, 'Source advanced during native capture; preserve diagnostic copy and use a fresh name.'
    assert live_workers(json.loads(state_path.read_text()), library) == witnesses
    paths = [Path(__file__), snapshot_path, manifest_path,
             *[p for p in target.rglob('*') if p.is_file()]]
    record = dict(scope=__doc__, snapshot_case=args.name, source_case=args.source,
        copy_complete=True, expected_initial_time=snapshot['parameters']['end'],
        checkpoint_prefix=prefix, checkpoint_base=str((target/prefix).resolve()),
        checkpoint_mesh=str((target/mesh.name).resolve()), library_sha256=library,
        native_restart_qualified=False, checkpoint_time_and_fields_verified=False,
        material_history_replay_verified=False, source_application_exit_code=None,
        source_run_completion_verified=False, captured_unix=time.time(),
        before_and_after_live_library_witnesses=witnesses,
        source_files_sha256_at_capture=original,
        immutable_checkpoint_files_sha256={str(p):sha(p) for p in target.rglob('*') if p.is_file()},
        required_next_test='Same-library native initialization and overlapping-step replay, followed by independent phase/work gates.',
        bindings={str(p):sha(p) for p in paths})
    output.write_text(json.dumps(record, indent=2)+'\n')
    print(output, record['expected_initial_time'], 'copy only; native restart not qualified', flush=True)


if __name__ == '__main__':
    main()
