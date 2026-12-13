"""Compare a native same-library restart with an audited uninterrupted EG/EV run."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import re
import subprocess
import time

from netCDF4 import Dataset
import numpy as np
from fracture_injection import generate


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--evidence-name', default='storage-native-restart')
    parser.add_argument('--app', default='moose_app/four_phase_fracture-opt')
    parser.add_argument('--baseline-case', default='storage-wide-gas-water-smoke')
    parser.add_argument('--baseline-ledger', default='storage-wide-fracture-mass')
    args = parser.parse_args()
    folder = Path('.agent-runtime')/args.evidence_name
    folder.mkdir(exist_ok=False)
    app = Path(args.app).resolve()
    library = app.parent/'lib/libfour_phase_fracture-opt.so.0'
    before = digest(library)
    baseline_name = args.baseline_case
    evidence = Path('validation/evidence/reference-model')
    baseline_receipt = evidence/(baseline_name+'.json')
    baseline = json.loads(baseline_receipt.read_text())
    assert baseline['exit_code'] == 0 and baseline['library_sha256'] == before
    audited = evidence/(args.baseline_ledger+'.json')
    ledger = json.loads(audited.read_text())
    assert any(r['case'] == baseline_name and r['execution_exit_code'] == 0 for r in ledger['cases'])
    paths = [Path(__file__), Path('validation/reference_model/fracture_injection.py'),
        baseline_receipt, audited]
    config = dict(cells=4, gas=.1, gas_source_fraction=.1, capillary_curvature=.02, dt=.01)
    full = folder/'uninterrupted-input.i'
    generate(full, end=.04, **config)
    original_input = Path('.agent-runtime/reference-model')/(baseline_name+'.i')
    assert full.read_bytes() == original_input.read_bytes()
    paths += [full, original_input]

    mappings = []
    def execute(path, output):
        log = path.with_suffix('.log')
        with log.open('w') as stream:
            child = subprocess.Popen([str(app), '--n-threads=1', '-i', str(path),
                'Outputs/file_base='+str(output)], stdout=stream, stderr=subprocess.STDOUT,
                env=dict(os.environ, LD_PRELOAD=str(library), OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1'))
            mapped = {}
            deadline = time.monotonic()+20
            while child.poll() is None and not mapped and time.monotonic() < deadline:
                try:
                    loaded = {v.split()[-1] for v in Path('/proc', str(child.pid), 'maps').read_text().splitlines()
                        if 'libfour_phase_fracture-opt.so' in v}
                    mapped = {p: digest(p) for p in loaded}
                except FileNotFoundError:
                    pass
                time.sleep(.01)
            code = child.wait()
        assert code == 0 and mapped and all(h == before for h in mapped.values()), (log, mapped)
        mappings.append(dict(input=str(path), pid=child.pid, mapped_libraries=mapped))
        paths.extend([path, log, output.with_suffix('.e'), output.with_suffix('.csv')])

    prefix = folder/'prefix.i'
    generate(prefix, end=.02, **config)
    prefix.write_text(prefix.read_text().replace('[Outputs]\n', '[Outputs]\n  checkpoint = true\n'))
    prefix_output = folder/'prefix'
    execute(prefix, prefix_output)
    checkpoint_dir = folder/'prefix_cp'
    step = max(int(p.name.split('-mesh')[0]) for p in checkpoint_dir.glob('*-mesh.cpa.gz'))
    assert step == 2
    checkpoint = (checkpoint_dir/f'{step:04d}').resolve()
    checkpoint_files = sorted(p for p in checkpoint_dir.rglob('*') if p.is_file())
    checkpoint_hashes = {str(p): digest(p) for p in checkpoint_files}
    restart = folder/'restart.i'
    generate(restart, end=.04, **config)
    text = restart.read_text()
    text, n = re.subn(r'^\[Mesh\]\n.*?^\[\]\n',
        f'[Mesh]\n  file = {checkpoint}-mesh.cpa.gz\n[]\n', text, flags=re.M | re.S)
    assert n == 1
    text, n = re.subn(r'^\[ICs\]\n.*?^\[\]\n', '', text, flags=re.M | re.S)
    assert n == 1
    text, n = re.subn(r'^[ \t]+initial_condition[ \t]*=.*\n', '', text, flags=re.M)
    assert n == 1
    text = text.replace('[Problem]\n', f'[Problem]\n  restart_file_base = {checkpoint}\n')
    text = text.replace('[Executioner]\n', '[Executioner]\n  start_time = .02\n')
    restart.write_text(text)
    execute(restart, folder/'restart')
    assert all(digest(p) == h for p, h in checkpoint_hashes.items())
    baseline_fields = Path('build/reference-model')/(baseline_name+'.e')
    paths.append(baseline_fields)
    reports = []
    for name in ['prefix', 'restart']:
        with Dataset(baseline_fields) as reference, Dataset(folder/(name+'.e')) as current:
            for mesh in ['connect1', 'coordx', 'coordy']:
                np.testing.assert_array_equal(reference[mesh][:], current[mesh][:])
            times = np.asarray(current['time_whole'][:])
            expected_times = np.asarray(reference['time_whole'][:])
            selected = [int(np.argmin(abs(expected_times-t))) for t in times]
            np.testing.assert_allclose(expected_times[selected], times, rtol=0, atol=1e-12)
            fields = {}
            for key in current.variables:
                if not key.startswith(('vals_nod_var', 'vals_elem_var', 'vals_glo_var')):
                    continue
                a, b = reference[key][selected], current[key][:]
                assert not np.any(np.ma.getmaskarray(b)) and np.all(np.isfinite(b)), key
                error = float(np.max(abs(np.asarray(a)-np.asarray(b))))
                assert error < 5e-11, (name, key, error)
                fields[key] = error
            reports.append(dict(case=name, times=times.tolist(), field_absolute_differences=fields,
                maximum_absolute_difference=max(fields.values())))
    assert reports[0]['times'][-1] == .02 and reports[1]['times'][0] == .02
    assert reports[1]['times'][-1] == .04 and digest(library) == before
    target = evidence/(args.evidence_name+'.json')
    assert not target.exists()
    target.write_text(json.dumps(dict(scope='Same-library native checkpoint restart with new storage '
        'history and parent EG/EV; all saved nodal, elemental and scalar fields compared to an '
        'independently audited four-step uninterrupted gas-water fracture smoke run. Does not '
        'authorize loading older incompatible checkpoints or prove fracture convergence.',
        library_sha256=before, passed=True, cases=reports, actual_worker_library_bindings=mappings,
        checkpoint_unchanged=True, checkpoint_sha256=checkpoint_hashes,
        source_sha256={str(p): digest(p) for p in paths}), indent=2)+'\n')
    print('Native restart agrees with uninterrupted fields:',
        max(r['maximum_absolute_difference'] for r in reports))


if __name__ == '__main__':
    main()
