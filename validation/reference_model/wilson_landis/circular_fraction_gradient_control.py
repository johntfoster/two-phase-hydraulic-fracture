"""Compare unused-gradient evaluation in the matched finite-material recipe.

Use an immutable generator snapshot, explicit zero grain compliance and
the published flow/viscosity option. Fresh preparations avoid cross-library
or changed-variable native reuse. Every physical equation remains active.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__, add_help=False)
    parser.add_argument('--gradient-evaluation', choices=('default', 'disabled'), required=True)
    parser.add_argument('--reference-source', required=True, type=Path)
    parser.add_argument('--source-manifest', required=True, type=Path)
    args, remaining = parser.parse_known_args()
    manifest = json.loads(args.source_manifest.read_text())
    for path, digest in manifest['frozen_bindings'].items():
        assert sha(path) == digest, path
    sys.path.insert(0, str(args.reference_source.resolve()))
    sys.path.insert(0, str((args.reference_source/'wilson_landis').resolve()))
    import circular_kgd as workflow
    import circular_explicit_grain_mpi as entry
    import mpi_case_runner
    original_render, original_run = workflow.render, mpi_case_runner.run

    def render(parts, tail):
        if args.gradient_evaluation == 'disabled':
            active = [v for v in parts['Materials'].values() if v['type'] == 'ADReferenceDamageEnergy']
            assert len(active) == 1
            active[0]['compute_fraction_gradients'] = 'false'
            for values in parts['Materials'].values():
                if values['type'] == 'ADFractureFluidBalance':
                    assert str(values['relative_volume_flux_form']).lower() == 'true'
                    assert values['brinkman_shear'] == 'wilson_landis_flux_gradient'
                    assert values['fraction_gradient_property'] == 'fracture_water_fraction_gradient'
                    del values['fraction_gradient_property']
        return original_render(parts, tail)

    def run(app, deck, base, runtime, name, parameters):
        source = Path(__file__).resolve()
        params = dict(parameters, fraction_gradient_evaluation=args.gradient_evaluation,
            fraction_gradient_elision_changes_physical_equations=False,
            frozen_generator_manifest=str(args.source_manifest),
            frozen_generator_manifest_sha256=sha(args.source_manifest),
            previous_fraction_gradient_mpi_entrypoint=parameters['mpi_entrypoint_source'],
            mpi_entrypoint_source=str(source), mpi_entrypoint_sha256=sha(source))
        return original_run(app, deck, base, runtime, name, params)

    workflow.render, mpi_case_runner.run = render, run
    sys.argv = [sys.argv[0], *remaining]
    entry.main()


if __name__ == '__main__':
    main()
