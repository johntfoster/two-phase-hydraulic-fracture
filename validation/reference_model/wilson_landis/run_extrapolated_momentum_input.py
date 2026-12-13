"""Run a bounded input check or loaded extrapolated-momentum experiment."""
from pathlib import Path
import argparse
import json
import os
import resource
import subprocess
import sys
import types

from verify_kgd_bracket_prefix import checked, sha

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import mpi_case_runner as runner


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path)
    parser.add_argument('--syntax-only', action='store_true')
    parser.add_argument('--cpu', type=int, default=15)
    parser.add_argument('--wall-seconds', type=int, default=3600)
    args = parser.parse_args()
    config = checked(args.input)
    assert config['prepared'] and not config['application_executed']
    parameters = dict(config['parameters'])
    app = Path(parameters['app'])
    deck = Path(config['deck'])
    assert sha(deck) == config['deck_sha256']
    name = parameters['name']
    runtime = deck.parent
    E = Path('validation/evidence/reference-model')
    os.sched_setaffinity(0, {args.cpu})
    os.nice(10)

    def bounded():
        resource.setrlimit(resource.RLIMIT_AS, (8 * 1024**3, 8 * 1024**3))

    if args.syntax_only:
        output = E / (name + '-syntax-r1.json')
        assert not output.exists()
        log = runtime / 'check-input.log'
        command = [str(app), '--n-threads=1', '-i', str(deck), '--check-input']
        with log.open('x') as stream:
            run = subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT,
                timeout=60, preexec_fn=bounded,
                env=dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1'))
        passed = run.returncode == 0 and 'Syntax OK' in log.read_text()
        output.write_text(json.dumps(dict(passed=passed, exit_code=run.returncode,
            command=command, application_solve_executed=False,
            bindings={str(p): sha(p) for p in [Path(__file__), args.input, deck, log,
                app, app.parent / 'lib/libfour_phase_fracture-opt.so.0']}), indent=2)+'\n')
        print(output, passed, flush=True)
        assert passed
        return

    syntax = E / (name + '-syntax-r1.json')
    assert checked(syntax)['passed']
    if config['mode'] == 'advance':
        parity = E / 'KGD-LW-extrapolated-momentum-readbacks-r1.json'
        assert checked(parity)['passed']
        assert args.wall_seconds == 3600
    else:
        assert 0 < args.wall_seconds <= 300
    launcher = Path(sys.prefix) / 'bin/mpiexec'
    assert 'Open MPI) 5.0.8' in subprocess.check_output([str(launcher), '--version'], text=True)

    def launch(command, **kwargs):
        assert command[0] == 'mpiexec'
        command[:] = ['/usr/bin/timeout', '--signal=TERM', '--kill-after=10s',
            str(args.wall_seconds), str(launcher), '--bind-to', 'none', *command[1:]]
        kwargs['preexec_fn'] = bounded
        return subprocess.Popen(command, **kwargs)

    runner.RANKS = 1
    runner.subprocess = types.SimpleNamespace(Popen=launch, STDOUT=subprocess.STDOUT)
    parameters.update(physical_case_manifest=str(args.input),
        physical_case_manifest_sha256=sha(args.input), mpi_entrypoint_source=str(Path(__file__)),
        wall_seconds=args.wall_seconds, address_space_GiB_per_process=8,
        hardware_cpu=args.cpu, isolated_performance_comparison=False)
    runner.run(app, deck, Path('build/reference-model/wilson-landis') / name,
               runtime, name, parameters)


if __name__ == '__main__':
    main()
