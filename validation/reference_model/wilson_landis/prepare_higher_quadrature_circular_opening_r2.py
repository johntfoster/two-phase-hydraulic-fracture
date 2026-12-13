"""Fresh six-point preparation with the qualified finite material and scaling.

Change only the recorded Gauss quadrature order of the preparation deck.
Preserve all source preparations, native histories and nonlinear tolerances.
"""
from pathlib import Path
import hashlib
import json
import re
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import mpi_case_runner
import prepare_energy_normalized_circular_opening as entry


def main():
    original_run = mpi_case_runner.run
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()

    def run(app, deck, base, runtime, name, parameters):
        assert parameters['beta_s'] == 0 and parameters['quadrature_type'] == 'GAUSS'
        assert parameters['quadrature_order'] == 'FIFTH'
        assert parameters['damage_residual_scale'] == 1/parameters['Gc']
        text = deck.read_text()
        pattern = r'(^  \[Quadrature\]\n    order = )FIFTH(\n  \[\])'
        changed, count = re.subn(pattern, r'\g<1>ELEVENTH\2', text, flags=re.M)
        assert count == 1
        assert changed.replace('    order = ELEVENTH\n', '    order = FIFTH\n') == text
        deck.write_text(changed)
        parameters.update(quadrature_order='ELEVENTH', quadrature_points_per_axis=6,
                          preceding_quadrature_entrypoint=parameters['mpi_entrypoint_source'],
                          mpi_entrypoint_source=str(Path(__file__).resolve()),
                          quadrature_only_change=True)
        manifest = Path(parameters['physical_case_manifest'])
        record = json.loads(manifest.read_text())
        record['parameters'] = parameters
        record['bindings'].update({str(deck): sha(deck), str(Path(__file__)): sha(__file__)})
        record['quadrature_change'] = 'FIFTH to ELEVENTH Gauss; all other generated deck bytes unchanged.'
        manifest.write_text(json.dumps(record, indent=2)+'\n')
        return original_run(app, deck, base, runtime, name, parameters)

    mpi_case_runner.run = run
    entry.main()


if __name__ == '__main__':
    main()
