"""Test opening-constraint row scaling with the qualified damage normalization.

Only the positive constant multiplying the scalar load equation changes.
Keep material, target openings, nonlinear tolerances and field gates fixed.
"""
from pathlib import Path
import argparse
import hashlib
import json
import re
import sys
import load_circular_opening_control as entry
import mpi_case_runner


def main():
    parser = argparse.ArgumentParser(add_help=False, allow_abbrev=False)
    parser.add_argument('--load-row-scale', type=float)
    args, remaining = parser.parse_known_args()
    original_run = mpi_case_runner.run
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()

    def run(app, deck, base, runtime, name, parameters):
        assert parameters['damage_residual_scale'] == 1/parameters['Gc']
        scale = args.load_row_scale or 1/parameters['Gc']**.5
        assert scale > 0
        text = deck.read_text()
        match = re.search(r'^  \[pressure_load\]\n.*?^  \[\]\n',text,re.M|re.S)
        assert match and 'family = SCALAR' in match[0]
        old = re.search(r'^    scaling = (.*)$',match[0],re.M)
        assert old
        replacement,count = re.subn(r'^    scaling = .*$',f'    scaling = {scale:.17g}',match[0],flags=re.M)
        assert count == 1
        changed = text[:match.start()]+replacement+text[match.end():]
        assert changed.replace(replacement,match[0]) == text
        deck.write_text(changed)
        parameters.update(previous_load_row_scale=float(old[1]), load_row_scale=scale,
            preceding_load_scaling_entrypoint=parameters['mpi_entrypoint_source'],
            mpi_entrypoint_source=str(Path(__file__).resolve()),
            scalar_constraint_normalization_only=True)
        manifest = Path(parameters['physical_case_manifest'])
        record = json.loads(manifest.read_text())
        record['parameters'] = parameters
        record['bindings'].update({str(deck):sha(deck),str(Path(__file__)):sha(__file__)})
        manifest.write_text(json.dumps(record,indent=2)+'\n')
        return original_run(app,deck,base,runtime,name,parameters)

    mpi_case_runner.run = run
    sys.argv = [sys.argv[0],*remaining]
    entry.main()


if __name__ == '__main__':
    main()
