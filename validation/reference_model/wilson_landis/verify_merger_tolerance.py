"""Replay the localized merger step with unchanged and tighter solver tolerances."""
from pathlib import Path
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
from merger import generate, replace_section


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    root = Path('validation/evidence/reference-model')
    source = 'merger-volume-h2-sigma0-mpi4-t3p5'
    source_receipt = root/(source+'-interrupted-prefix.json')
    fields = Path('build/reference-model/wilson-landis')/(source+'.e')
    old = json.loads(source_receipt.read_text())
    diagnostic = json.loads((root/(source+'-cell-ledger-localization.json')).read_text())
    frame = diagnostic['step_index']-1
    start, end = diagnostic['previous_time'], diagnostic['time']
    with Dataset(fields) as mesh:
        assert abs(float(mesh['time_whole'][frame])-start) < 1e-14
        globals_ = list(chartostring(mesh['name_glo_var'][:]))
        gauge = float(mesh['vals_glo_var'][frame, globals_.index('pressure_gauge')])
    original_bindings = {str(p): digest(p) for p in [source_receipt, fields]}
    app = Path('.agent-runtime/volume-source-roundoff-cohort/moose_app/four_phase_fracture-opt').resolve()
    library = app.parent/'lib/libfour_phase_fracture-opt.so.0'
    library_hash = digest(library)
    runtime = Path('.agent-runtime/reference-model/wilson-landis')
    state = Path('.agent-runtime/merger-tolerance-control-state.json')
    results = []

    def record(status, **extra):
        state.write_text(json.dumps(dict(status=status, pid=os.getpid(),
            updated_at=datetime.datetime.now(datetime.timezone.utc).isoformat(), **extra), indent=2)+'\n')

    for label, relative, absolute in [('original', '1e-8', '1e-10'), ('tight', '1e-10', '1e-12')]:
        name = 'merger-sigma0-step81-tolerance-'+label
        receipt = root/(name+'.json')
        assert not receipt.exists(), 'Preserve previous executions.'
        # Gate on actual workers, not queue files. The next replay uses four ranks.
        while True:
            live = []
            for proc in Path('/proc').iterdir():
                if not proc.name.isdigit():
                    continue
                try:
                    parts = proc.joinpath('cmdline').read_bytes().decode().split('\0')
                    if parts[0].endswith('/four_phase_fracture-opt'):
                        live.append(int(proc.name))
                except FileNotFoundError:
                    pass
            if len(live) <= 16:
                break
            record('verified_wait_for_live_capacity', live_application_pids=live)
            time.sleep(20)
        path = runtime/(name+'.i')
        p = generate(path, spacing=2., dt=end-start, end=end, compressibility_unit='sigma0')
        for key in ['G', 'K', 'K_s', 'reference_solid_fraction', 'water_bulk', 'viscosity',
                    'Gc', 'ell_s', 'source_quarter_rate', 'darcy_exponent', 'source_rate_basis']:
            assert p[key] == old['parameters'][key], key
        text = path.read_text()
        variables = ['ux', 'uy', 'qx', 'qy', 'd', 'pw', 'pressure_cell']
        solution = dict(type='SolutionUserObject', mesh=str(fields.resolve()), timestep=frame+1,
            nodal_variable_order='SECOND', system_variables="'"+' '.join(variables)+"'")
        text = text.replace('[UserObjects]\n', '[UserObjects]\n'+block('saved_state', solution))
        initials = {v: dict(type='SolutionIC', variable=v, solution_uo='saved_state', from_variable=v)
                    for v in variables}
        text = replace_section(text, 'ICs', initials)
        text = text.replace('[Executioner]\n', f'[Executioner]\n  start_time = {start:.17g}\n')
        text = text.replace('  nl_rel_tol = 1e-8', '  nl_rel_tol = '+relative)
        text = text.replace('  nl_abs_tol = 1e-10', '  nl_abs_tol = '+absolute)
        text = text.replace('  [pressure_gauge]\n    family = SCALAR',
                            f'  [pressure_gauge]\n    initial_condition = {gauge:.17g}\n    family = SCALAR', 1)
        path.write_text(text)
        base = Path('build/reference-model/wilson-landis')/name
        log = runtime/(name+'.log')
        command = ['.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh', 'run', '--',
            'mpiexec', '--bind-to', 'none', '-n', '4', 'env', 'LD_PRELOAD='+str(library),
            str(app), '--n-threads=1', '-i', str(path), 'Outputs/file_base='+str(base)]
        maps = {}
        with log.open('w') as output:
            child = subprocess.Popen(command, stdout=output, stderr=subprocess.STDOUT,
                env=dict(os.environ, OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1'))
            record('running_simulation', case=name, launcher_pid=child.pid, command=command)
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
                time.sleep(.2)
        p.update(mpi_ranks=4, tolerance_replay_source=source, source_frame=frame,
                 nl_rel_tol=float(relative), nl_abs_tol=float(absolute))
        execution = dict(scope='One-step tolerance control from a recovered accepted field; not physical continuation of the interrupted trajectory',
            parameters=p, exit_code=child.returncode, input_sha256=digest(path),
            library_sha256=library_hash, all_rank_library_bindings_validated=len(maps)==4,
            rank_library_bindings=maps, source_sha256=original_bindings, log_sha256=digest(log))
        receipt.write_text(json.dumps(execution, indent=2)+'\n')
        if child.returncode:
            record('terminal_simulation_failure', case=name, exit_code=child.returncode)
            raise SystemExit(1)
        continuity = 0.
        with Dataset(fields) as a, Dataset(base.with_suffix('.e')) as b:
            assert np.array_equal(a['connect1'][:], b['connect1'][:])
            assert abs(float(b['time_whole'][0])-start) < 1e-14
            assert len(b['time_whole'][:]) == 2
            for kind, names, suffix in [('nod', variables[:-1], ''), ('elem', ['pressure_cell', 'water_mass_cell'], 'eb1')]:
                na, nb = [list(chartostring(f[f'name_{kind}_var'][:])) for f in [a, b]]
                for v in names:
                    continuity = max(continuity, float(np.max(abs(
                        np.asarray(a[f'vals_{kind}_var{na.index(v)+1}{suffix}'][frame])-
                        np.asarray(b[f'vals_{kind}_var{nb.index(v)+1}{suffix}'][0])))))
        assert continuity < 1e-10, continuity
        auditor = '.agent-runtime/merger-ledger-localization-cohort/validation/reference_model/wilson_landis/verify_kgd_transport.py'
        audit_log = runtime/(name+'-audit.log')
        with audit_log.open('w') as output:
            audit = subprocess.Popen(['python3', auditor, name, '--power', '--evidence-name', name+'-mass-power'],
                stdout=output, stderr=subprocess.STDOUT,
                env=dict(os.environ, OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1'))
            record('running_strict_audit', case=name, audit_pid=audit.pid)
            code = audit.wait()
        local = json.loads((root/(name+'-cell-ledger-localization.json')).read_text())
        results.append(dict(case=name, audit_exit_code=code, continuity_defect=continuity,
            cell_defect=local['maximum_element_mass_rate_defect'], passed=local['passed'],
            execution_receipt_sha256=digest(receipt), cell_diagnostic_sha256=digest(root/(name+'-cell-ledger-localization.json'))))
    assert digest(library) == library_hash
    assert all(digest(p) == h for p, h in original_bindings.items())
    output = root/'merger-step81-tolerance-comparison.json'
    assert not output.exists()
    output.write_text(json.dumps(dict(scope='One-step solver sensitivity with unchanged strict cell ledger and physical equations',
        cases=results, library_sha256=library_hash, driver_sha256=digest(__file__),
        limitation='The original interrupted trajectory remains failed; a one-step replay does not validate its full history.'), indent=2)+'\n')
    record('completed_tolerance_measurements', results=results)


if __name__ == '__main__':
    main()
