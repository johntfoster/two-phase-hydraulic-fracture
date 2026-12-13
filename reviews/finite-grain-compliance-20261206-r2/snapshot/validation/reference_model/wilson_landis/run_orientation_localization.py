"""Run paired EG flow checks for two equal-volume localization geometries."""
from pathlib import Path
import datetime
import hashlib
import json
import os
import subprocess
import time


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    cohort = Path('.agent-runtime/orientation-localization-cohort-v2')
    manifest = json.loads((cohort/'manifest.json').read_text())
    assert all(digest(cohort/p) == sha for p, sha in manifest['files'].items())
    folder = cohort/'validation/reference_model/wilson_landis'
    app = Path('.agent-runtime/wide-storage-cohort/moose_app/four_phase_fracture-opt').resolve()
    library = app.parent/'lib/libfour_phase_fracture-opt.so.0'
    assert digest(library) == 'df539b2694599d2e9e86768cb66706a312788ba6d34ac079d92846e50b3034fa'
    evidence = Path('validation/evidence/reference-model')
    geometry = json.loads((evidence/'orientation-localization-volume-verification.json').read_text())
    assert len(geometry['records']) == 6
    state = Path('.agent-runtime/orientation-localization-v2-study-state.json')
    completed = []
    def record(status, **extra):
        state.write_text(json.dumps(dict(status=status, pid=os.getpid(), completed=completed,
            updated_at=datetime.datetime.now(datetime.timezone.utc).isoformat(), **extra), indent=2)+'\n')
    env = dict(os.environ, OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1')
    def execute(command, name, phase, bind_library=False):
        log = Path('.agent-runtime')/(name+'-'+phase+'.log')
        maps = {}
        with log.open('x') as stream:
            child = subprocess.Popen(command, stdout=stream, stderr=subprocess.STDOUT, env=env)
            record('running_'+phase, case=name, child_pid=child.pid, command=command)
            while child.poll() is None:
                if bind_library and not maps:
                    for proc in Path('/proc').glob('[0-9]*'):
                        try:
                            cmd = proc.joinpath('cmdline').read_bytes().decode().split('\0')
                            if cmd[0] != str(app) or 'Outputs/file_base=build/reference-model/wilson-landis/orientation/'+name not in cmd:
                                continue
                            libs = set(v.split()[-1] for v in proc.joinpath('maps').read_text().splitlines()
                                       if 'libfour_phase_fracture-opt.so' in v)
                            if libs:
                                assert libs == {str(library)}
                                maps[proc.name] = {str(library):digest(library)}
                                Path('.agent-runtime', name+'-actual-loader.json').write_text(json.dumps(maps, indent=2)+'\n')
                        except OSError:
                            pass
                time.sleep(.2)
        assert all(digest(cohort/p) == sha for p, sha in manifest['files'].items())
        if bind_library:
            if len(maps) != 1:
                record('terminal_loader_binding_gate_failure', case=name, wrapper_exit_code=child.returncode,
                       captured_mappings=len(maps))
            assert len(maps) == 1
        return child.returncode
    for p, q, repeat in [(1, 0, 96), (2, 1, 48), (1, 1, 68)]:
        for centered in [False, True]:
            name = f'orientation-localization-v2-p{p}q{q}-'+('node-centered' if centered else 'between-nodes')
            assert not (evidence/(name+'.json')).exists()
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
                # One serial geometry check may run alongside the existing
                # allocation; never launch this study's cases concurrently.
                if len(active)+1 <= 17:
                    break
                record('verified_wait_for_one_geometry_worker', actual_active_worker_pids=active)
                time.sleep(10)
            command = ['.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh', 'run', '--',
                'python3', str(folder/'orientation.py'), '--name', name, '--p', str(p), '--q', str(q),
                '--opening', '.01024', '--spacing', '.25', '--half-width', '4', '--repeat', str(repeat),
                '--printed-trace', '--app', str(app)]
            if centered:
                command.append('--node-centered')
            code = execute(command, name, 'flow', True)
            if code:
                record('terminal_flow_failure', case=name, exit_code=code)
                return
            code = execute(['python3', str(folder/'verify_orientation.py'), name], name, 'mass-work')
            if code:
                record('terminal_audit_failure', case=name, audit_exit_code=code)
                return
            code = execute(['python3', str(folder/'measure_orientation_opening.py'), name,
                            '--name', name+'-geometry'], name, 'geometry')
            if code:
                record('terminal_geometry_failure', case=name, geometry_exit_code=code)
                return
            completed.append(name)
    record('completed_six_audited_localization_cases', scope='Fixed prescribed geometry sensitivity at one aperture; source placement and full Figure11 range remain unresolved')


if __name__ == '__main__':
    main()
