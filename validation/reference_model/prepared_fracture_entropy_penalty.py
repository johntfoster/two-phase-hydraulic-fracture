"""Run a matched entropy-penalty control using a qualified frozen fracture generator."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

from fracture_entropy_penalty_input import penalty_deck


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__, add_help=False)
    parser.add_argument('--entropy-penalty', type=int, choices=(4, 100, 1000), required=True)
    parser.add_argument('--reference-source', type=Path, required=True)
    parser.add_argument('--source-manifest', type=Path, required=True)
    parser.add_argument('--baseline-case', default='both-phase-ev-gas-water-n24-four-step-r1')
    own, remaining = parser.parse_known_args()
    manifest = json.loads(own.source_manifest.read_text())
    for path, digest in manifest['frozen_bindings'].items():
        assert sha(path) == digest, path
    baseline_path = Path('validation/evidence/reference-model')/(own.baseline_case+'.json')
    baseline = json.loads(baseline_path.read_text())
    assert baseline['exit_code'] == 0 and baseline['all_ranks_library_verified']
    original_deck = Path('.agent-runtime/reference-model')/own.baseline_case/'flow.i'
    assert sha(original_deck) == baseline['input_sha256']
    expected = penalty_deck(original_deck.read_text(), own.entropy_penalty)
    sys.path.insert(0, str(own.reference_source.resolve()))
    import mpi_case_runner
    import prepared_scalar_last_compliant_fracture as entry
    original_run = mpi_case_runner.run

    def run(app, deck, base, runtime, name, parameters):
        assert parameters['stage'] == 'coupled_loading', 'Reuse the qualified baseline preparation.'
        assert name != own.baseline_case
        assert sha(Path(app).resolve().parent/'lib/libfour_phase_fracture-opt.so.0') == baseline['library_sha256']
        # Exact input equality keeps physical data, all other face terms,
        # initialization, quadrature, solver and stopping tolerances fixed.
        generated = penalty_deck(Path(deck).read_text(), own.entropy_penalty)
        assert generated == expected, 'A matched sensitivity may change only the four entropy penalties.'
        Path(deck).write_text(generated)
        source = Path(__file__).resolve()
        params = dict(parameters, entropy_face_penalty=own.entropy_penalty,
            pressure_face_penalty=4, entropy_penalty_baseline_case=own.baseline_case,
            entropy_penalty_baseline_receipt_sha256=sha(baseline_path),
            exact_input_match_except_entropy_penalty=True,
            frozen_generator_manifest=str(own.source_manifest),
            frozen_generator_manifest_sha256=sha(own.source_manifest),
            preceding_penalty_mpi_entrypoint=parameters['mpi_entrypoint_source'],
            mpi_entrypoint_source=str(source), mpi_entrypoint_sha256=sha(source))
        return original_run(app, deck, base, runtime, name, params)

    mpi_case_runner.run = run
    sys.argv = [sys.argv[0], *remaining]
    entry.main()


if __name__ == '__main__':
    main()
