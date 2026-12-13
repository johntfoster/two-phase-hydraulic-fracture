"""Prepare the same circular material with its damage row divided by reference Gc.

Only an algebraic residual multiplier changes. The field-parity gate and
nonlinear tolerances remain fixed. Use a fresh preparation and native history.
"""
from pathlib import Path
import hashlib
import json
import re
import prepare_native_circular_opening_control as entry
import mpi_case_runner


def main():
    original_run = mpi_case_runner.run
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()

    def run(app, deck, base, runtime, name, parameters):
        text = deck.read_text()
        section = re.search(r'^\[Variables\]\n.*?^\[\]\n', text, re.M | re.S)
        assert section
        damage = re.search(r'^  \[d\]\n.*?^  \[\]', section[0], re.M | re.S)
        assert damage
        scale = 1/parameters['Gc']
        value, count = re.subn(r'^    scaling = .*$', f'    scaling = {scale:.17g}', damage[0], flags=re.M)
        assert count == 1
        changed = section[0].replace(damage[0], value)
        updated = text[:section.start()]+changed+text[section.end():]
        assert updated.replace(value, damage[0]) == text
        deck.write_text(updated)
        parameters.update(damage_residual_scale=scale,
                          previous_damage_residual_scale=parameters['opening_scale']**-2,
                          damage_normalization='reference Gc in fixture units',
                          preceding_preparation_driver=parameters['mpi_entrypoint_source'],
                          mpi_entrypoint_source=str(Path(__file__).resolve()))
        # Finalize this fresh generation manifest before launching the app.
        manifest = Path(parameters['physical_case_manifest'])
        record = json.loads(manifest.read_text())
        record['parameters'] = parameters
        record['bindings'][str(deck)] = sha(deck)
        record['bindings'][str(Path(__file__))] = sha(__file__)
        record['damage_normalization'] = 'Only the d-row multiplier changes; no material or load change.'
        manifest.write_text(json.dumps(record, indent=2)+'\n')
        return original_run(app, deck, base, runtime, name, parameters)

    mpi_case_runner.run = run
    entry.main()


if __name__ == '__main__':
    main()
