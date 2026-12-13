"""Restart an audited interrupted KGD prefix without changing its execution status."""
from pathlib import Path
import argparse
import csv
import datetime
import hashlib
import json
import os
import re
import subprocess
import sys
import time

from netCDF4 import Dataset, chartostring
import numpy as np


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def field_difference(parent, child):
    error = 0.
    with Dataset(parent) as a, Dataset(child) as b:
        for key in ['connect1', 'coordx', 'coordy']:
            np.testing.assert_array_equal(a[key][:], b[key][:])
        assert abs(float(a['time_whole'][-1])-float(b['time_whole'][0])) < 1e-12
        for kind, variables, suffix in [('nod', ['ux', 'uy', 'qx', 'qy', 'd', 'pw'], ''),
            ('elem', ['pressure_cell', 'water_mass_cell'], 'eb1')]:
            na, nb = [list(chartostring(m[f'name_{kind}_var'][:])) for m in [a, b]]
            for name in variables:
                x = np.asarray(a[f'vals_{kind}_var{na.index(name)+1}{suffix}'][-1])
                y = np.asarray(b[f'vals_{kind}_var{nb.index(name)+1}{suffix}'][0])
                assert np.all(np.isfinite(y))
                error = max(error, float(np.max(abs(x-y))))
        na, nb = [list(chartostring(m['name_glo_var'][:])) for m in [a, b]]
        error = max(error, abs(float(a['vals_glo_var'][-1, na.index('pressure_gauge')])-
            float(b['vals_glo_var'][0, nb.index('pressure_gauge')])))
    return error


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--name', default='kgd-printed-viscosity-R400-h0p5-storage-adaptive-restart1-t0p1')
    parser.add_argument('--source', default='kgd-printed-viscosity-R400-h0p5-storage-adaptive-t0p1')
    parser.add_argument('--end', type=float, default=.1)
    parser.add_argument('--initial-dt', type=float, default=.002)
    parser.add_argument('--max-dt', type=float, default=.002)
    parser.add_argument('--maximum-active-workers', type=int, default=20)
    args = parser.parse_args()
    assert 0 < args.initial_dt <= args.max_dt
    runtime = Path('.agent-runtime/reference-model/wilson-landis')
    output = Path('build/reference-model/wilson-landis')
    root = Path('validation/evidence/reference-model')
    state = Path('.agent-runtime')/(args.name+'-state.json')
    def record(status, **extra):
        state.write_text(json.dumps(dict(status=status, pid=os.getpid(), case=args.name,
            updated_at=datetime.datetime.now(datetime.timezone.utc).isoformat(), **extra), indent=2)+'\n')
    gate = root/(args.source+'-verified-prefix-restart-gate.json')
    summary = json.loads(gate.read_text())
    assert summary['passed'] and summary['record_kind'] == 'verified_interrupted_prefix_restart_gate'
    assert summary['original_execution_exit_code'] is None
    assert all(digest(p) == h for p, h in summary['source_sha256'].items())
    parentfile = root/(args.source+'-interrupted-prefix.json')
    parent = json.loads(parentfile.read_text())
    assert parent['exit_code'] is None and parent['interrupted_prefix_witness']['matching_simulation_absent']
    for pid, missing in parent['interrupted_prefix_witness']['original_handles_missing'].items():
        assert missing and not Path('/proc', pid).exists()
    old = parent['parameters']
    ranks, start = old.get('mpi_ranks', 1), float(parent['history'][-1]['time'])
    assert ranks == 4 and start < args.end
    assert start == summary['final_time']
    for proc in Path('/proc').glob('[0-9]*'):
        try:
            cmd = proc.joinpath('cmdline').read_bytes().decode().split('\0')
            assert not (cmd[0].endswith('/four_phase_fracture-opt') and
                'Outputs/file_base='+str(output/args.source) in cmd), 'Source simulation is live'
        except OSError:
            pass
    cohort = Path('.agent-runtime/stable-storage-cohort')
    manifest = json.loads((cohort/'manifest.json').read_text())
    assert all(digest(cohort/p) == h for p, h in manifest['files'].items())
    app = (cohort/'moose_app/four_phase_fracture-opt').resolve()
    library = app.parent/'lib/libfour_phase_fracture-opt.so.0'
    assert digest(library) == parent['library_sha256']
    sys.path.insert(0, str(cohort/'validation/reference_model/wilson_landis'))
    from kgd import generate
    directory = output/(args.source+'_cp')
    step = max(int(p.name.split('-mesh')[0]) for p in directory.glob('*-mesh.cpa.gz'))
    checkpoint = (directory/f'{step:04d}').resolve()
    pieces = [Path(str(checkpoint)+'-mesh.cpa.gz'), *sorted(directory.glob(f'{step:04d}-restart-*.rd'))]
    assert len(pieces) == ranks+1
    files = sorted(f for part in pieces for f in ([part] if part.is_file() else part.rglob('*')) if f.is_file())
    checkpoint_hashes = {str(p): digest(p) for p in files}
    path = runtime/(args.name+'.i')
    assert not path.exists() and not (root/(args.name+'.json')).exists()
    p = generate(path, regime=old['regime'], spacing=old['spacing'], radius=old['radius'],
        exponent=old['darcy_exponent'], dt=args.initial_dt, end=args.end,
        line_search=old['line_search'], porosity=old['intact_B']-old['calibration_margin'],
        biot=old['intact_B'], aperture_estimator='corner', refined_length=old['refined_crack_axis_extent'],
        printed_trace=old['printed_trace'], mumps_workspace_percent=old['mumps_workspace_percent'],
        quadrature_order=old.get('quadrature_order'), quadrature_type=old.get('quadrature_type', 'GAUSS'))
    for key in p:
        if key not in ['dt', 'end']:
            assert p[key] == old[key], key
    text = path.read_text()
    text, n = re.subn(r'^\[Mesh\]\n.*?^\[\]\n',
        f'[Mesh]\n  file = {checkpoint}-mesh.cpa.gz\n[]\n', text, flags=re.M | re.S)
    assert n == 1
    text, n = re.subn(r'^\[ICs\]\n.*?^\[\]\n', '', text, flags=re.M | re.S)
    assert n == 1
    assert 'initial_condition' not in text
    text = text.replace('[Problem]\n', f'[Problem]\n  restart_file_base = {checkpoint}\n')
    controls = f'''  start_time = {start:.17g}
  dtmax = {args.max_dt:.17g}
  [TimeStepper]
    type = IterationAdaptiveDT
    dt = {args.initial_dt:.17g}
    reset_dt = true
    optimal_iterations = 8
    iteration_window = 2
    growth_factor = 1.5
    cutback_factor = .5
  []
'''
    text = text.replace('[Executioner]\n', '[Executioner]\n'+controls)
    path.write_text(text)
    p.update(mpi_ranks=ranks, restart_from=args.source, restart_time=start,
        time_stepper='IterationAdaptiveDT', maximum_dt=args.max_dt, optimal_iterations=8,
        iteration_window=2, growth_factor=1.5, cutback_factor=.5,
        restart_receipt_sha256=digest(parentfile), restart_checkpoint_sha256=checkpoint_hashes)
    bindings = {str(q): digest(q) for q in [gate, parentfile, path, cohort/'manifest.json', Path(__file__)]}
    env = dict(os.environ, OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1')
    def execute(label, inputfile, extra=None):
        base = output/label
        command = ['.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh', 'run', '--',
            'mpiexec', '--bind-to', 'none', '-n', str(ranks), 'env', 'LD_PRELOAD='+str(library),
            str(app), '--n-threads=1', '-i', str(inputfile), 'Outputs/file_base='+str(base)]+(extra or [])
        while True:
            active = []
            for proc in Path('/proc').glob('[0-9]*'):
                try:
                    cmd = proc.joinpath('cmdline').read_bytes().decode().split('\0')
                    status = proc.joinpath('stat').read_text().split(') ', 1)[1].split()[0]
                    if cmd[0].endswith('/four_phase_fracture-opt') and status not in ['T', 'Z']:
                        active.append(int(proc.name))
                except OSError:
                    pass
            if len(active)+ranks <= args.maximum_active_workers:
                break
            record('verified_wait_for_active_worker_capacity', active_worker_pids=active,
                maximum=args.maximum_active_workers)
            time.sleep(10)
        maps = {}
        with (runtime/(label+'.log')).open('w') as stream:
            child = subprocess.Popen(command, stdout=stream, stderr=subprocess.STDOUT, env=env)
            record('running_'+label, launcher_pid=child.pid, command=command)
            while child.poll() is None:
                if len(maps) < ranks:
                    for proc in Path('/proc').glob('[0-9]*'):
                        try:
                            cmd = proc.joinpath('cmdline').read_bytes().decode().replace('\0', ' ')
                            if not cmd.startswith(str(app)) or 'Outputs/file_base='+str(base) not in cmd:
                                continue
                            loaded = {x.split()[-1] for x in proc.joinpath('maps').read_text().splitlines()
                                if 'libfour_phase_fracture-opt.so' in x}
                            if loaded:
                                assert all(Path(q).resolve() == library.resolve() for q in loaded)
                                maps[proc.name] = {q: digest(q) for q in loaded}
                                (runtime/(label+'-loader-bindings.json')).write_text(
                                    json.dumps(maps, indent=2)+'\n')
                        except OSError:
                            pass
                time.sleep(.2)
            code = child.returncode
        assert len(maps) == ranks and digest(library) == parent['library_sha256']
        assert all(digest(q) == h for q, h in checkpoint_hashes.items())
        return base, code, maps
    probe, code, maps = execute(args.name+'-restart-probe', path,
        ['Executioner/num_steps=0', 'Outputs/checkpoint=false'])
    assert code == 0
    with Dataset(probe.with_suffix('.e')) as mesh:
        assert len(mesh['time_whole']) == 1 and abs(float(mesh['time_whole'][0])-start) < 1e-12
    parent_fields = output/(args.source+'.e')
    continuity = field_difference(parent_fields, probe.with_suffix('.e'))
    assert continuity < 1e-10
    (root/(args.name+'-restart-probe.json')).write_text(json.dumps(dict(scope='Zero-step native restart '
        'probe only; four actual library mappings and physical-field continuity before continuation',
        exit_code=code, maximum_field_difference=continuity, rank_library_bindings=maps,
        input_sha256=digest(path), exodus_sha256=digest(probe.with_suffix('.e')),
        source_checkpoint_sha256=checkpoint_hashes), indent=2)+'\n')
    base, code, maps = execute(args.name, path)
    rows = list(csv.DictReader(base.with_suffix('.csv').open())) if base.with_suffix('.csv').exists() else []
    assert all(digest(q) == h for q, h in bindings.items())
    result = dict(scope='Same finite solid law and matched printed benchmark flow; native continuation '
        'of an audited finite-domain KGD field with adaptive backward Euler steps. Temporal and '
        'source-boundary convergence remain unproved.', parameters=p, exit_code=code, history=rows,
        input_sha256=digest(path), library_sha256=parent['library_sha256'],
        library_unchanged_during_run=True, driver_sha256=digest(__file__), driver_unchanged_during_run=True,
        all_rank_library_bindings_validated=True, rank_library_bindings=maps,
        source_checkpoint_unchanged=True, source_sha256=bindings)
    target = root/(args.name+'.json');assert not target.exists()
    target.write_text(json.dumps(result, indent=2)+'\n')
    if base.with_suffix('.e').exists():
        continuity = field_difference(parent_fields, base.with_suffix('.e'))
        assert continuity < 1e-10
    helper = Path('.agent-runtime/batched-transport-audit-cohort/validation/reference_model/wilson_landis')
    codes = []
    for label, command in [('mass', ['python3', str(helper/'verify_kgd_transport_batched.py'), args.name,
        '--power', '--evidence-name', args.name+'-mass-power']), ('pore', ['python3',
        str(helper/'diagnose_kgd_admissibility.py'), args.name, '--all-states'])]:
        with (runtime/(args.name+'-'+label+'-audit.log')).open('w') as stream:
            child = subprocess.Popen(command, stdout=stream, stderr=subprocess.STDOUT, env=env)
            record('running_'+label+'_audit', child_pid=child.pid)
            codes.append(child.wait())
    minimum = None
    if codes[1] == 0:
        a = json.loads((root/(args.name+'-admissibility-all-states.json')).read_text())
        minimum = min(v['pore_fraction'] for h in a['history'] for v in h['minimum_pore_by_entity'].values())
    complete = code == 0 and codes == [0, 0] and minimum is not None and minimum > 0
    complete = complete and rows and abs(float(rows[-1]['time'])-args.end) < 1e-12
    record('completed_audited_continuation' if complete else 'terminal_partial_or_audit_failure',
        simulation_exit_code=code, audit_exit_codes=codes, maximum_initial_field_difference=continuity,
        minimum_sampled_pore_fraction=minimum, receipt=str(target))


if __name__ == '__main__':
    main()
