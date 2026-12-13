"""Check candidate mesh-core inputs with the unchanged compiled application.

Only MOOSE parameter checks run. No equilibrium or hydraulic timestep is
solved, and the candidate cannot replace the running verification cohorts.
"""
from pathlib import Path
import hashlib
import json
import os
import subprocess
import sys
import time
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mpi_case_runner import descendants


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    evidence = Path('validation/evidence/reference-model')
    output = evidence/'KGD-target25-core40-MOOSE-input-check-r1.json'
    assert not output.exists()
    paths = [Path(__file__), Path(__file__).resolve().parents[1]/'mpi_case_runner.py']
    rows = []
    os.sched_setaffinity(0, {8})
    for spacing in ['0p5', '0p2']:
        plan_path = evidence/f'KGD-target25-core40-h{spacing}-geometry-plan-r1-input.json'
        plan = json.loads(plan_path.read_text())
        for path, digest in plan['bindings'].items():
            assert sha(path) == digest, path
        assert plan['input_and_geometry_preflight_passed']
        source_path = evidence/(plan['source_preparation']+'.json')
        source = json.loads(source_path.read_text())
        app = Path(source['command'][source['command'].index('--n-threads=1')-1]).resolve()
        library = app.parent/'lib/libfour_phase_fracture-opt.so.0'
        expected = source['library_sha256']
        assert sha(library) == expected
        deck = Path(plan['deck'])
        log = deck.parent/'MOOSE-check-input.log'
        command = ['.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh',
            'run', '--', str(app), '--n-threads=1', '-i', str(deck), '--check-input']
        observed = {}
        started = time.time()
        with log.open('x') as stream:
            child = subprocess.Popen(command, stdout=stream, stderr=subprocess.STDOUT,
                env=dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1'))
            while child.poll() is None:
                for pid in descendants(child.pid):
                    try:
                        proc = Path('/proc', str(pid))
                        mapped = {line.split()[-1] for line in proc.joinpath('maps').read_text().splitlines()
                            if 'libfour_phase_fracture-opt.so.' in line}
                        if mapped and str(pid) not in observed:
                            observed[str(pid)] = dict(birth_ticks=int(proc.joinpath('stat').read_text().rsplit(')', 1)[1].split()[19]),
                                affinity=sorted(os.sched_getaffinity(pid)),
                                mapped_library_sha256={p:sha(p) for p in mapped})
                    except OSError:
                        pass
                time.sleep(.05)
        assert child.returncode == 0, log
        assert observed and all(set(row['mapped_library_sha256'].values()) == {expected}
            for row in observed.values())
        assert sha(library) == expected
        assert sha(deck) == plan['bindings'][str(deck)]
        rows.append(dict(plan=str(plan_path), exit_code=child.returncode, command=command,
            observed_processes=observed, library_sha256=expected,
            seconds=time.time()-started, input_check_only=True,
            counts=plan['candidate_counts'], geometry=plan['geometry']))
        paths += [plan_path, source_path, app, library, deck, log]
    result = dict(scope=__doc__, passed=True, records=rows,
        mechanical_or_hydraulic_advances_solved=False, existing_runs_changed=False,
        measured_timing_speedup=False, outer_mesh_error_qualified=False,
        full_profile_sampling_qualified=False,
        bindings={str(path):sha(path) for path in paths})
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(output)


if __name__ == '__main__':
    main()
