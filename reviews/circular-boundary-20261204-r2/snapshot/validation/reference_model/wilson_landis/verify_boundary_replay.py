"""Compare a relocated coupled replay and audit its separate phase/work ledgers."""
from pathlib import Path
import argparse
import json
import shutil
import numpy as np
from netCDF4 import Dataset
from replay_boundary_snapshot import sha
from verify_prescribed_exterior_work import audit as work_audit
from verify_prescribed_exterior_balance import audit as balance_audit


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--snapshot', type=Path, required=True)
    p.add_argument('--work', type=Path, required=True)
    p.add_argument('--source-case', required=True)
    p.add_argument('--name', required=True)
    args = p.parse_args()
    snapshot, work = args.snapshot.resolve(), args.work.resolve()
    replay_path = work / 'replay.json'
    replay = json.loads(replay_path.read_text())
    assert replay['snapshot'] == sha(snapshot.parent / 'manifest.json')
    assert replay['exit_code'] == 0 and replay['copied_library_initialization_verified']
    assert sha(work / 'replay.log') == replay['log_sha256']
    source_path = snapshot / 'validation/evidence/reference-model' / (args.source_case + '.json')
    source = json.loads(source_path.read_text())
    assert source['exit_code'] == 0 and source['library_sha256'] == replay['library_sha256']
    maximum = 0.
    for suffix in ['.csv', '.e']:
        original = snapshot / 'build/reference-model/wilson-landis' / (args.source_case + suffix)
        actual = work / ('result' + suffix)
        if suffix == '.csv':
            a, b = [np.genfromtxt(path, delimiter=',', names=True) for path in [original, actual]]
            assert a.dtype.names == b.dtype.names
            arrays = [(a[k], b[k]) for k in a.dtype.names]
        else:
            with Dataset(original) as a, Dataset(actual) as b:
                assert set(a.variables) == set(b.variables)
                arrays = [(np.array(a[k][:]), np.array(b[k][:])) for k in a.variables
                          if k.startswith(('vals_nod_var', 'vals_elem_var', 'time_whole', 'coord', 'connect'))]
        for a, b in arrays:
            assert a.shape == b.shape
            maximum = max(maximum, float(np.max(np.abs(a-b))) / max(1., float(np.max(np.abs(a)))))
    assert maximum < 2e-12, maximum
    E = Path('validation/evidence/reference-model')
    run_path = E / (args.name + '.json')
    base = Path('build/reference-model/wilson-landis') / args.name
    assert not run_path.exists()
    for suffix in ['.e', '.csv']:
        assert not base.with_suffix(suffix).exists()
        shutil.copy2(work / ('result' + suffix), base.with_suffix(suffix))
    parameters = dict(source['parameters'], name=args.name)
    mesh, deck = snapshot / replay['mesh'], snapshot / replay['input']
    paths = [Path(__file__), replay_path, work / 'replay.log', mesh, deck, source_path,
             base.with_suffix('.e'), base.with_suffix('.csv')]
    run_path.write_text(json.dumps(dict(scope=__doc__, parameters=parameters,
        exit_code=0, command=replay['command'], library_sha256=replay['library_sha256'],
        snapshot=replay['snapshot'], maximum_scaled_saved_field_difference=maximum,
        bindings={str(path):sha(path) for path in paths}), indent=2)+'\n')
    work_audit(args.name, args.name + '-work')
    balance_audit(args.name, args.name + '-work', args.name + '-balance')
    print(run_path, 'maximum scaled replay difference', maximum, flush=True)


if __name__ == '__main__':
    main()
