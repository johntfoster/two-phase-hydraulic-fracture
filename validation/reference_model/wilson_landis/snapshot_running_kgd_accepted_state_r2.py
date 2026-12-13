"""Freeze an explicitly selected accepted KGD checkpoint without stopping it.

The producer must still be running its next step. Validate actual MPI birth
identities, convergence, saved history, checkpoint counter and stable bytes.
This snapshot requires separate physical audits and native decoding.
"""
from pathlib import Path
import argparse
import csv
import json
import re
import shutil
import sys
import time
import numpy as np
from netCDF4 import Dataset
from verify_kgd_bracket_prefix import checked, sha, compare_prefix
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mpi_case_runner import descendants


def live(handle):
    try:
        row = Path('/proc', str(handle['pid']), 'stat').read_text().rsplit(')', 1)[1].split()
        return row[0] not in ['Z', 'X'] and int(row[19]) == handle['birth_ticks']
    except FileNotFoundError:
        return False


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source')
    parser.add_argument('--owner-handle', required=True)
    parser.add_argument('--owner-script-sha256')
    parser.add_argument('--expected-endpoint', type=float, required=True)
    parser.add_argument('--expected-saved-states', type=int, required=True)
    parser.add_argument('--native-counter', required=True)
    parser.add_argument('--name', required=True)
    parser.add_argument('--archive', required=True)
    args = parser.parse_args()
    E, B = Path('validation/evidence/reference-model'), Path('build/reference-model/wilson-landis')
    output = E / (args.name + '.json')
    archive = Path(args.archive)
    assert not output.exists() and not archive.exists()
    assert archive.is_relative_to(Path('.archive'))
    hp = Path(args.owner_handle)
    handle = json.loads(hp.read_text())
    assert live(handle)
    expected_owner = handle.get('script_sha256', args.owner_script_sha256)
    assert expected_owner is not None and sha(handle['script']) == expected_owner
    assert handle['script'].encode() in Path('/proc', str(handle['pid']), 'cmdline').read_bytes()
    config_path = E / (args.source + '-input.json')
    config = checked(config_path)
    p = config['parameters']
    assert p['stage'] == 'coupled_loading'
    source = B / (args.source + '.e')
    before_field = sha(source)
    with Dataset(source) as f:
        times = np.asarray(f['time_whole'][:], float)
    assert len(times) == args.expected_saved_states
    assert abs(times[-1] / p['time_scale'] - args.expected_endpoint) < 1e-12
    assert np.all(np.diff(times) > 0)
    history = list(csv.DictReader(source.with_suffix('.csv').open()))
    assert len(history) == len(times)
    np.testing.assert_allclose([float(row['time']) for row in history], times, rtol=0, atol=1e-8)
    root = Path('.agent-runtime/reference-model/wilson-landis') / args.source
    text = re.sub(r'\x1b\[[0-9;]*m', '', (root / (args.source + '.log')).read_text())
    blocks = re.split(r'(?=^Time Step \d+,)', text, flags=re.M)
    accepted = [block for block in blocks if block.startswith('Time Step ') and 'Solve Converged!' in block]
    assert len(accepted) == len(times) - p['native_recovery_inherited_frames']
    step = int(re.match(r'Time Step (\d+),', accepted[-1])[1])
    assert args.native_counter == f'{step:04d}'
    assert step == len(times) - 1
    assert re.search(r'^Time Step ' + str(step + 1) + r',', text, re.M)
    residual = re.findall(r'^\s*(\d+) Nonlinear \|R\| = ([0-9.eE+-]+)', accepted[-1], re.M)
    assert residual and float(residual[-1][1]) < 1e-12
    native = B / (args.source + '_cp') / args.native_counter
    groups = list(native.parent.glob(native.name + '-*'))
    assert {g.name for g in groups} == {native.name + '-mesh.cpa.gz',
        *[native.name + f'-restart-{rank}.rd' for rank in range(p['mpi_ranks'])]}
    files = [f for group in groups for f in group.rglob('*') if f.is_file()]
    assert files
    library = Path(p['app']).resolve().parent / 'lib/libfour_phase_fracture-opt.so.0'
    expected_library = sha(library)
    ranks = []
    for pid in descendants(handle['pid']):
        proc = Path('/proc', str(pid))
        try:
            row = (proc / 'stat').read_text().rsplit(')', 1)[1].split()
            if row[0] in ['Z', 'X']:
                continue
            libraries = {line.split()[-1] for line in (proc / 'maps').read_text().splitlines()
                         if 'libfour_phase_fracture-opt.so.' in line}
            if not libraries:
                continue
            rank = int(next(v.split(b'=', 1)[1] for v in (proc / 'environ').read_bytes().split(b'\0')
                            if v.startswith(b'OMPI_COMM_WORLD_RANK=')))
            assert {sha(path) for path in libraries} == {expected_library}
            ranks.append(dict(pid=pid, birth_ticks=int(row[19]), rank=rank,
                              libraries={path: sha(path) for path in libraries}))
        except (FileNotFoundError, ProcessLookupError):
            continue
    assert len(ranks) == p['mpi_ranks'] and {r['rank'] for r in ranks} == set(range(p['mpi_ranks']))
    archive.mkdir()
    paths = [source, source.with_suffix('.csv'), config_path, Path(config['deck']), *files]
    records = []
    for path in paths:
        digest = sha(path)
        copied = archive / path
        copied.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, copied)
        assert sha(path) == sha(copied) == digest, ('Source changed during snapshot', path)
        records.append(dict(source=str(path), archived=str(copied), sha256=digest))
    assert sha(source) == before_field
    assert live(handle) and all(live(r) for r in ranks)
    log = archive / ('accepted-step' + str(step) + '.log')
    log.write_text(accepted[-1])
    inherited = Path(config['preseed_exodus_source'])
    prefix = compare_prefix(inherited, archive / source)
    bindings = [Path(__file__), hp, Path(handle['script']), log, inherited, *[Path(row['archived']) for row in records]]
    output.write_text(json.dumps(dict(scope=__doc__, snapshot_integrity_verified=True,
        source_case=args.source, source_still_running=True, source_application_exit_code=None,
        source_MPI_processes_confirmed_live=ranks, producer_interrupted=False,
        accepted_saved_states=len(times), accepted_physical_times=times.tolist(),
        accepted_normalized_endpoint=float(times[-1] / p['time_scale']),
        actual_Newton_updates=int(residual[-1][0]), final_projected_residual=float(residual[-1][1]),
        native_checkpoint_counter=args.native_counter,
        archived_native_checkpoint=str((archive / native).resolve()), archived_field=str(archive / source),
        inherited_two_state_prefix_exact=prefix, all_source_bytes_stable_during_snapshot=True,
        nonlinear_convergence_witness=True, full_physical_audits_still_required=True,
        exact_native_readback_still_required=True, physical_history_qualified=False,
        full_KGD_agreement_verified=False, preserved_files=records, observed_unix=time.time(),
        bindings={str(path): sha(path) for path in bindings}), indent=2) + '\n')
    print(output, 'Newton', residual[-1], flush=True)


if __name__ == '__main__':
    main()
