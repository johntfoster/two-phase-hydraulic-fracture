"""Replay a fully audited KGD input on explicitly placed MPI ranks.

Keep the complete input byte-for-byte. Observe each loaded application library
and pin each rank to a distinct physical core. Parallel execution alone does
not qualify field agreement, physical balances or propagation.
"""
from pathlib import Path
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import types

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import mpi_case_runner as runner


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def checked(path):
    record = json.loads(path.read_text())
    for name, digest in record.get('bindings', {}).items():
        assert sha(name) == digest, name
    return record


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('source')
    p.add_argument('--source-audits', required=True)
    p.add_argument('--name', required=True)
    p.add_argument('--cpus', type=int, nargs='+', required=True)
    p.add_argument('--input-only', action='store_true')
    a = p.parse_args()
    assert a.cpus and len(set(a.cpus)) == len(a.cpus)
    for cpu in a.cpus:
        siblings = Path(f'/sys/devices/system/cpu/cpu{cpu}/topology/thread_siblings_list').read_text().strip()
        expanded = set()
        for interval in siblings.split(','):
            ends = list(map(int, interval.split('-')))
            expanded.update(range(ends[0], ends[-1]+1))
        assert expanded.intersection(a.cpus) == {cpu}, 'Use distinct physical cores.'
    evidence = Path('validation/evidence/reference-model')
    source_path = evidence/(a.source+'.json')
    source = checked(source_path)
    assert source['exit_code'] == 0 and source['all_ranks_library_verified']
    audits_path = evidence/(a.source_audits+'.json')
    audits = checked(audits_path)
    assert audits['passed'] and audits['case'] == a.source
    assert audits['original_physical_gates_unchanged']
    assert {row['label'] for row in audits['stages']} == {
        'common-damage', 'damage-history', 'mass', 'admissibility', 'work', 'matrix-storage'}
    for row in audits['stages']:
        gate = checked(Path(row['receipt']))
        assert row['exit_code'] == 0 and gate['passed'] and gate['case'] == a.source
    original = Path(source['command'][source['command'].index('-i')+1])
    assert sha(original) == source['input_sha256']
    assert not source['parameters'].get('native_recovery_used', False), 'Use a fresh-field source for rank changes.'
    app = Path(source['parameters']['app']).resolve()
    library = (app.parent/'lib/libfour_phase_fracture-opt.so.0').resolve()
    assert sha(library) == source['library_sha256']
    runtime = Path('.agent-runtime/reference-model/wilson-landis')/a.name
    runtime.mkdir(exist_ok=False)
    deck = runtime/'flow.i'
    shutil.copy2(original, deck)
    assert sha(deck) == sha(original)
    params = dict(source['parameters'], name=a.name, mpi_entrypoint_source=str(Path(__file__)),
        mpi_replay_source_case=a.source, mpi_replay_source_receipt_sha256=sha(source_path),
        requested_rank_cpus=a.cpus, mpi_ranks=len(a.cpus), scientific_equations_changed=False,
        input_bytes_changed=False, native_recovery_used=False)
    control = runtime/'input-control.json'
    control.write_text(json.dumps(dict(scope=__doc__, parameters=params,
        source_execution=str(source_path), source_audits=str(audits_path),
        source_input=str(original), input_sha256=sha(deck),
        application_executed=False if a.input_only else None), indent=2)+'\n')
    if a.input_only:
        print(control, flush=True)
        return
    params['physical_case_manifest'] = str(control)
    launcher = Path(sys.prefix)/'bin/mpiexec'
    assert 'Open MPI) 5.0.8' in subprocess.check_output([str(launcher), '--version'], text=True)
    os.sched_setaffinity(0, set(a.cpus))
    original_descendants = runner.descendants
    placements = {}

    def placed_descendants(pid):
        descendants = original_descendants(pid)
        for number in descendants:
            proc = Path('/proc', str(number))
            try:
                loaded = {str(Path(line.split()[-1]).resolve()) for line in (proc/'maps').read_text().splitlines()
                          if 'libfour_phase_fracture-opt.so.' in line}
                if not loaded:
                    continue
                assert loaded == {str(library)}
                rank = int(next(value.split(b'=', 1)[1] for value in (proc/'environ').read_bytes().split(b'\0')
                                if value.startswith(b'OMPI_COMM_WORLD_RANK=')))
                cpu = a.cpus[rank]
                for task in (proc/'task').iterdir():
                    os.sched_setaffinity(int(task.name), {cpu})
                fields = (proc/'stat').read_text().rsplit(')', 1)[1].split()
                observation = dict(rank=rank, cpu=cpu, birth_ticks=int(fields[19]))
                if str(number) in placements:
                    assert placements[str(number)] == observation
                placements[str(number)] = observation
            except (FileNotFoundError, ProcessLookupError):
                pass
        return descendants

    def launch(command, **kwargs):
        assert command[0] == 'mpiexec'
        command[:] = [str(launcher), '--bind-to', 'none', *command[1:]]
        return subprocess.Popen(command, **kwargs)

    runner.RANKS = len(a.cpus)
    runner.descendants = placed_descendants
    runner.subprocess = types.SimpleNamespace(Popen=launch, STDOUT=subprocess.STDOUT)
    receipt = runner.run(app, deck, Path('build/reference-model/wilson-landis')/a.name,
                         runtime, a.name, params)
    assert {row['rank'] for row in placements.values()} == set(range(len(a.cpus)))
    assert {pid:row['birth_ticks'] for pid, row in placements.items()} == {
        pid:row['birth_ticks'] for pid, row in receipt['observed_rank_processes'].items()}
    (runtime/'rank-placements.json').write_text(json.dumps(dict(
        all_requested_cores_observed=True, placements=placements), indent=2)+'\n')


if __name__ == '__main__':
    main()
