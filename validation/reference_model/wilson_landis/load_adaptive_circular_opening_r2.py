"""Adaptive opening continuation after the matched-path accuracy gates pass."""
from pathlib import Path
import argparse
import hashlib
import json
import re
import sys
import load_circular_opening_control as entry
import mpi_case_runner
from input_file import block


def main():
    parser = argparse.ArgumentParser(add_help=False, allow_abbrev=False)
    parser.add_argument('--continuation-gate', required=True)
    parser.add_argument('--dtmax', type=float, default=.01)
    parser.add_argument('--iteration-target', type=int, default=8)
    args, remaining = parser.parse_known_args()
    assert args.dtmax > 0 and args.iteration_target > 0
    E = Path('validation/evidence/reference-model')
    gate_path = E/(args.continuation_gate+'.json')
    gate = json.loads(gate_path.read_text())
    assert gate['passed']
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    for source, digest in gate['bindings'].items():
        assert sha(source) == digest, source
    original_run = mpi_case_runner.run

    def run(app, deck, base, runtime, name, parameters):
        assert parameters['native_preparation_case'] == gate['prepared_case']
        assert parameters['damage_residual_scale'] == gate['damage_residual_scale']
        assert 'opening_rate' in parameters and parameters['dt'] <= args.dtmax
        text = deck.read_text()
        def executioner(s):
            assert '  [TimeStepper]' not in s
            s, count = re.subn(r'^  dt = .*\n', '', s, flags=re.M)
            assert count == 1
            return s+f'  dtmax = {args.dtmax:.17g}\n'+block('TimeStepper', dict(type='IterationAdaptiveDT', dt=parameters['dt'],
                optimal_iterations=args.iteration_target, iteration_window=2,
                growth_factor=1.2, cutback_factor=.5))+'\n'
        text = entry.replace_section(text, 'Executioner', executioner)
        deck.write_text(text)
        parameters.update(time_stepper='IterationAdaptiveDT', dtmax=args.dtmax,
            iteration_target=args.iteration_target, growth_factor=1.2, cutback_factor=.5,
            continuation_gate=str(gate_path),
            preceding_adaptive_driver=parameters['mpi_entrypoint_source'],
            mpi_entrypoint_source=str(Path(__file__).resolve()))
        manifest = Path(parameters['physical_case_manifest'])
        record = json.loads(manifest.read_text())
        record['parameters'] = parameters
        record['bindings'].update({str(deck):sha(deck), str(gate_path):sha(gate_path),
                                   str(Path(__file__)):sha(__file__)})
        manifest.write_text(json.dumps(record, indent=2)+'\n')
        return original_run(app, deck, base, runtime, name, parameters)

    mpi_case_runner.run = run
    sys.argv = [sys.argv[0], *remaining]
    entry.main()


if __name__ == '__main__':
    main()
