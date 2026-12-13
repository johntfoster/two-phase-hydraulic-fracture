"""Run the revised storage from an audited KGD field, with fresh numerical history."""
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

import numpy as np
from netCDF4 import Dataset, chartostring

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from input_file import block, section
from kgd import generate


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--name', default='kgd-printed-viscosity-R400-h0p5-stable-storage-control-t0p01')
    parser.add_argument('--end', type=float, default=.01)
    args = parser.parse_args()
    source = 'kgd-printed-viscosity-corner-R400-x120-h0p5-mpi4-basic-preflight'
    root = Path('validation/evidence/reference-model')
    parentfile = root/(source+'.json')
    old = json.loads(parentfile.read_text())
    assert old['exit_code'] == 0 and old['all_rank_library_bindings_validated']
    checkfile = root/(source+'-admissibility-all-states.json')
    massfile = root/(source+'-mass-power.json')
    check, mass = [json.loads(p.read_text()) for p in [checkfile, massfile]]
    assert check['all_accepted_states_included']
    assert min(v['pore_fraction'] for frame in check['history'] for v in frame['minimum_pore_by_entity'].values()) > 0
    assert mass['execution_receipt_sha256'] == digest(parentfile)
    fields = Path('build/reference-model/wilson-landis')/(source+'.e')
    assert mass['exodus_sha256'] == digest(fields) == check['sha256'][str(fields)]
    with Dataset(fields) as mesh:
        start = float(mesh['time_whole'][-1])
        frame = len(mesh['time_whole'])
        globals_ = list(chartostring(mesh['name_glo_var'][:]))
        gauge = float(mesh['vals_glo_var'][-1, globals_.index('pressure_gauge')])
    assert args.end > start and abs(start-.001) < 1e-14
    cohort = Path('.agent-runtime/stable-storage-cohort')
    app = (cohort/'moose_app/four_phase_fracture-opt').resolve()
    library = app.parent/'lib/libfour_phase_fracture-opt.so.0'
    manifest = json.loads((cohort/'manifest.json').read_text())
    assert all(digest(cohort/p) == h for p, h in manifest['files'].items())
    for relative in ['validation/reference_model/wilson_landis/kgd.py', 'validation/reference_model/input_file.py']:
        assert digest(relative) == manifest['files'][relative]
    validation = json.loads(Path('provenance/revision-20261203/stable-storage-increment-verification.json').read_text())
    assert validation['library_sha256'] == digest(library)
    runtime = Path('.agent-runtime/reference-model/wilson-landis')
    path, log = runtime/(args.name+'.i'), runtime/(args.name+'.log')
    target = root/(args.name+'.json')
    assert not target.exists() and not path.exists()
    p = generate(path, regime='viscosity', spacing=.5, radius=400., exponent=8,
        dt=.00025, end=args.end, line_search='basic', porosity=.01, biot=.02,
        aperture_estimator='corner', refined_length=120., printed_trace=True, mumps_workspace_percent=400)
    for key in ['regime', 'G', 'K', 'K_s', 'reference_solid_fraction', 'Gc', 'ell_s', 'viscosity',
                'permeability', 'radius', 'spacing', 'darcy_exponent', 'Q_full_per_unit_height',
                'apparent_viscosity_geometry', 'refined_crack_axis_extent', 'printed_trace']:
        assert p[key] == old['parameters'][key], key
    variables = ['ux', 'uy', 'qx', 'qy', 'd', 'pw', 'pressure_cell']
    text = path.read_text()
    text = text.replace('[UserObjects]\n', '[UserObjects]\n'+block('saved_state', dict(
        type='SolutionUserObject', mesh=str(fields.resolve()), timestep=frame,
        nodal_variable_order='SECOND', system_variables="'"+' '.join(variables)+"'")))
    initials = {v: dict(type='SolutionIC', variable=v, solution_uo='saved_state', from_variable=v) for v in variables}
    text, count = re.subn(r'^\[ICs\]\n.*?^\[\]\n',
        lambda match: section('ICs', [block(k, v) for k, v in initials.items()]), text, flags=re.M | re.S)
    assert count == 1
    text = text.replace('[Executioner]\n', f'[Executioner]\n  start_time = {start:.17g}\n')
    assert '  [pressure_gauge]\n    family = SCALAR' in text
    text = text.replace('  [pressure_gauge]\n    family = SCALAR',
        f'  [pressure_gauge]\n    initial_condition = {gauge:.17g}\n    family = SCALAR', 1)
    path.write_text(text)
    p.update(mpi_ranks=4, initialized_from=source, initialization='SolutionIC with fresh numerical material history',
             initialization_time=start)
    bindings = {str(p): digest(p) for p in [parentfile, checkfile, massfile, fields, path,
        Path(__file__), cohort/'manifest.json', Path('validation/reference_model/wilson_landis/kgd.py'),
        Path('validation/reference_model/input_file.py')]}
    state = Path('.agent-runtime')/(args.name+'-state.json')

    def record(status, **extra):
        state.write_text(json.dumps(dict(status=status, pid=os.getpid(), case=args.name,
            updated_at=datetime.datetime.now(datetime.timezone.utc).isoformat(), **extra), indent=2)+'\n')

    base = Path('build/reference-model/wilson-landis')/args.name
    command = ['.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh', 'run', '--',
        'mpiexec', '--bind-to', 'none', '-n', '4', 'env', 'LD_PRELOAD='+str(library),
        str(app), '--n-threads=1', '-i', str(path), 'Outputs/file_base='+str(base)]
    maps = {}
    before = digest(library)
    with log.open('w') as output:
        child = subprocess.Popen(command, stdout=output, stderr=subprocess.STDOUT,
            env=dict(os.environ, OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1'))
        record('running_coupled_control', launcher_pid=child.pid, command=command)
        while child.poll() is None:
            if len(maps) < 4:
                for proc in Path('/proc').iterdir():
                    if not proc.name.isdigit():
                        continue
                    try:
                        cmd = proc.joinpath('cmdline').read_bytes().decode().replace('\0', ' ')
                        if not cmd.startswith(str(app)) or str(base) not in cmd:
                            continue
                        loaded = set(v.split()[-1] for v in proc.joinpath('maps').read_text().splitlines()
                                     if 'libfour_phase_fracture-opt.so' in v)
                        if loaded:
                            assert all(Path(v).resolve() == library.resolve() for v in loaded)
                            maps[proc.name] = {v: digest(v) for v in loaded}
                    except (FileNotFoundError, ProcessLookupError):
                        pass
            time.sleep(.3)
    history = list(csv.DictReader(base.with_suffix('.csv').open())) if base.with_suffix('.csv').exists() else []
    assert digest(library) == before and all(digest(p) == h for p, h in bindings.items())
    result = dict(scope='New storage arithmetic initialized from an audited accepted physical field; '
        'old numerical checkpoint history is not reused. No full zero-start trajectory or source-figure agreement claim.',
        parameters=p, exit_code=child.returncode, history=history, input_sha256=digest(path),
        library_sha256=before, library_unchanged_during_run=True, driver_sha256=digest(__file__),
        driver_unchanged_during_run=True, all_rank_library_bindings_validated=len(maps) == 4,
        rank_library_bindings=maps, source_sha256=bindings, log_sha256=digest(log))
    target.write_text(json.dumps(result, indent=2)+'\n')
    continuity = 0.
    if base.with_suffix('.e').exists():
        with Dataset(fields) as a, Dataset(base.with_suffix('.e')) as b:
            assert np.array_equal(a['connect1'][:], b['connect1'][:])
            assert abs(float(b['time_whole'][0])-start) < 1e-14
            globals_b = list(chartostring(b['name_glo_var'][:]))
            continuity=max(continuity,abs(float(b['vals_glo_var'][0,globals_b.index('pressure_gauge')])-gauge))
            for kind, names, suffix in [('nod', variables[:-1], ''),
                                         ('elem', ['pressure_cell', 'water_mass_cell'], 'eb1')]:
                na, nb = [list(chartostring(f[f'name_{kind}_var'][:])) for f in [a, b]]
                for name in names:
                    continuity = max(continuity, float(np.max(abs(np.asarray(a[
                        f'vals_{kind}_var{na.index(name)+1}{suffix}'][-1])-np.asarray(b[
                        f'vals_{kind}_var{nb.index(name)+1}{suffix}'][0])))))
        assert continuity < 1e-10, continuity
    else:
        record('terminal_missing_output', execution_exit_code=child.returncode)
        return
    helper = cohort/'validation/reference_model/wilson_landis'
    audits = {}
    for label, command in [('mass', ['python3', str(helper/'verify_kgd_transport.py'), args.name,
                                    '--power', '--evidence-name', args.name+'-mass-power']),
                            ('pore', ['python3', str(helper/'diagnose_kgd_admissibility.py'), args.name, '--all-states'])]:
        with (runtime/(args.name+'-'+label+'-audit.log')).open('w') as out:
            child = subprocess.Popen(command, stdout=out, stderr=subprocess.STDOUT,
                env=dict(os.environ, OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1'))
            record('running_'+label+'_audit', child_pid=child.pid, initial_field_continuity_defect=continuity)
            audits[label] = child.wait()
    minimum=None
    if not audits['pore']:
        check=json.loads((root/(args.name+'-admissibility-all-states.json')).read_text())
        minimum=min(v['pore_fraction'] for frame in check['history'] for v in frame['minimum_pore_by_entity'].values())
    record('completed_control_and_audits' if result['exit_code'] == 0 and len(maps)==4 and
           not any(audits.values()) and minimum is not None and minimum>0
           else 'terminal_partial_or_audit_failure', execution_exit_code=result['exit_code'], audit_exit_codes=audits,
           initial_field_continuity_defect=continuity, minimum_sampled_pore_fraction=minimum, receipt=str(target))


if __name__ == '__main__':
    main()
