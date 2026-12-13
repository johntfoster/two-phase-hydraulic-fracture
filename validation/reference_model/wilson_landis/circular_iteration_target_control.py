"""Iteration-target control for the current finite-material matched benchmark.

Change only the existing adaptive timestepper's iteration target. Retain its
step cap, growth/cutback factors, nonlinear tolerances and physical equations.
Time refinement remains necessary for figure comparisons. Input-only mode
renders a deck from a qualified preparation without running the application.
"""
from pathlib import Path
import argparse
import hashlib
import json
import sys

import circular_explicit_grain_mpi as entry
import circular_kgd as workflow
import mpi_case_runner


def main():
    parser = argparse.ArgumentParser(description=__doc__, add_help=False)
    parser.add_argument('--iteration-target', type=int, required=True)
    parser.add_argument('--equilibrium-gate', required=True)
    parser.add_argument('--admissibility-gate', required=True)
    parser.add_argument('--input-only', action='store_true')
    a, remaining = parser.parse_known_args()
    assert a.iteration_target > 2
    assert '--prepared-from' in remaining and '--restart-from' not in remaining
    assert '--prepare-only' not in remaining
    sha = lambda path: hashlib.sha256(Path(path).read_bytes()).hexdigest()
    E = Path('validation/evidence/reference-model')
    gates = [E/(name+'.json') for name in [a.equilibrium_gate, a.admissibility_gate]]
    checks = []
    for path in gates:
        record = json.loads(path.read_text())
        assert record['passed']
        for source, digest in record['bindings'].items():
            assert sha(source) == digest, source
        checks.append(record)
    original_decks, original_run = workflow.decks, mpi_case_runner.run

    def decks(runtime, args):
        parts, tail, parameters = original_decks(runtime, args)
        assert parameters['time_stepper'] == 'IterationAdaptiveDT'
        assert parameters['optimal_iterations'] == 8 and parameters['iteration_window'] == 2
        old = '    optimal_iterations = 8\n'
        assert tail.count(old) == 1
        tail = tail.replace(old, f'    optimal_iterations = {a.iteration_target}\n')
        parameters['optimal_iterations'] = a.iteration_target
        return parts, tail, parameters

    def run(app, deck, base, runtime, name, parameters):
        assert parameters['stage'] == 'coupled_loading'
        assert parameters['beta_s'] == 0 and parameters['grain_compliance_choice'] == 'explicit_zero'
        assert all(record['case'] == parameters['prepared_case'] for record in checks)
        source = Path(__file__).resolve()
        parameters = dict(parameters, iteration_target_control_source=str(source),
            iteration_target_control_sha256=sha(source),
            iteration_target_preparation_gates={str(path): sha(path) for path in gates},
            preceding_iteration_target_mpi_entrypoint_source=parameters['mpi_entrypoint_source'],
            mpi_entrypoint_source=str(source), mpi_entrypoint_sha256=sha(source))
        if a.input_only:
            output = runtime/'input-only.json'
            assert not output.exists()
            output.write_text(json.dumps(dict(scope=__doc__, application_executed=False,
                parameters=parameters, deck=str(deck), deck_sha256=sha(deck)), indent=2)+'\n')
            print(output, flush=True)
            return
        return original_run(app, deck, base, runtime, name, parameters)

    workflow.decks, mpi_case_runner.run = decks, run
    sys.argv = [sys.argv[0], *remaining]
    entry.main()


if __name__ == '__main__':
    main()
