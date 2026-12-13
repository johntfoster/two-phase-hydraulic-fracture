"""Closed spatial capillary redistribution at explicitly finite grain compliance.

Use the existing EG/EV finite-material core with K_s=25 and beta_s=1/K_s.
The incompressible-grain cosine solution is only a limit. Compare this case
with the independent conserved-volume finite-grain diffusion reference.
"""
from pathlib import Path
import hashlib
import json
import mpi_case_runner
import capillary_matrix_redistribution as entry


def main():
    original_run = mpi_case_runner.run
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()

    def run(app, deck, base, runtime, name, parameters):
        text = deck.read_text()
        assert text.count('    beta_s = 1e-14\n') == 1
        assert text.count("    K_s = '1e14'\n") == 1
        changed = text.replace('    beta_s = 1e-14\n', '    beta_s = 0.04\n')
        changed = changed.replace("    K_s = '1e14'\n", "    K_s = '25'\n")
        assert changed.replace('    beta_s = 0.04\n', '    beta_s = 1e-14\n').replace("    K_s = '25'\n", "    K_s = '1e14'\n") == text
        deck.write_text(changed)
        parameters.update(K_s=25., beta_s=.04, finite_grain_closed_core=True,
                          reference_diffusivity=None,
                          reference_type='Independent conserved-volume finite-grain diffusion',
                          preceding_finite_grain_entrypoint=parameters['mpi_entrypoint_source'],
                          mpi_entrypoint_source=str(Path(__file__).resolve()))
        manifest = Path(parameters['physical_case_manifest'])
        record = json.loads(manifest.read_text())
        record['parameters'] = parameters
        record['bindings'].update({str(deck): sha(deck), str(Path(__file__)): sha(__file__)})
        record['input_change'] = 'Only K_s and its physical compliance beta_s change from the nearly incompressible-grain core.'
        manifest.write_text(json.dumps(record, indent=2)+'\n')
        return original_run(app, deck, base, runtime, name, parameters)

    mpi_case_runner.run = run
    entry.main()


if __name__ == '__main__':
    main()
