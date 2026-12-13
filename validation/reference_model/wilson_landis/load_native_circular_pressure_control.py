"""Known-pressure control with the same native variables as opening continuation.

The reference case supplies the accepted time schedule. Its opening values
are not applied: constrain the uniform pressure to the prescribed ramp.
"""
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
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument('--pressure-rate', type=float, required=True)
    args, remaining = parser.parse_known_args()
    assert args.pressure_rate > 0
    original_run = mpi_case_runner.run
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()

    def run(app, deck, base, runtime, name, parameters):
        assert parameters['stage'] == 'opening_control_loading'
        text = deck.read_text()
        function = re.search(r'^  \[opening_target\]\n.*?^  \[\]', text, re.M | re.S)
        control = re.search(r'^  \[load_control\]\n.*?^  \[\]', text, re.M | re.S)
        assert function and control and '    field = uy\n' in control[0]
        ramp = block('opening_target', dict(type='ParsedFunction',
                     expression=f"'{args.pressure_rate:.17g}*(t-{parameters['start']:.17g})'"))
        text = text[:function.start()]+ramp+text[function.end():]
        control = re.search(r'^  \[load_control\]\n.*?^  \[\]', text, re.M | re.S)
        text = text[:control.start()]+control[0].replace('    field = uy\n', '    field = pw\n')+text[control.end():]
        deck.write_text(text)
        parameters['pressure_schedule_reference_case'] = parameters.pop('reference_pressure_case')
        parameters.pop('opening_target_times')
        parameters.pop('opening_target_values')
        parameters.update(stage='prescribed_pressure_loading', pressure_rate=args.pressure_rate,
                          pressure=args.pressure_rate*(parameters['end']-parameters['start']),
                          prescribed_pressure_control=True,
                          preceding_pressure_control_driver=parameters['mpi_entrypoint_source'],
                          mpi_entrypoint_source=str(Path(__file__).resolve()))
        manifest = Path(parameters['physical_case_manifest'])
        record = json.loads(manifest.read_text())
        record['parameters'] = parameters
        record['bindings'][str(deck)] = sha(deck)
        record['bindings'][str(Path(__file__))] = sha(__file__)
        record['pressure_control'] = 'Use pw rather than uy in the nodal control row; apply the prescribed pressure ramp.'
        manifest.write_text(json.dumps(record, indent=2)+'\n')
        return original_run(app, deck, base, runtime, name, parameters)

    mpi_case_runner.run = run
    sys.argv = [sys.argv[0], *remaining]
    entry.main()


if __name__ == '__main__':
    main()
