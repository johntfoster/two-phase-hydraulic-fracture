"""Vary the diffuse-layer shear group at fixed intact Darcy diffusivity.

Scale viscosity and permeability together in the current one-solid fixture.
Retain the zero compliance endpoint, printed legacy shear, mesh, damage law,
reservoir and time sequence. This is an explicit sensitivity, not a fitted
published input or the physical intrinsic-shear propagation study.
"""
from pathlib import Path
import argparse
import hashlib
import math
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import mpi_case_runner
import reservoir_explicit_grain as entry


def main():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument('--permeability', type=float, required=True)
    own, remaining = parser.parse_known_args()
    if not math.isfinite(own.permeability) or own.permeability <= 0:
        raise ValueError('Require finite positive permeability and viscosity.')
    generate, run = entry.generate, mpi_case_runner.run

    def adapted(path, *args, **kwargs):
        parameters = generate(path, *args, **kwargs)
        text = path.read_text()
        before = '    viscosity = 1\n    permeability = 1\n'
        after = (f'    viscosity = {own.permeability:.17g}\n'
                 f'    permeability = {own.permeability:.17g}\n')
        assert text.count(before) == 1
        modified = text.replace(before, after)
        assert modified.replace(after, before) == text
        path.write_text(modified)
        return dict(parameters, permeability=own.permeability, viscosity=own.permeability,
                    fixed_Darcy_ratio=1., permeability_over_ell0_squared=own.permeability,
                    flow_group_scope='Only paired viscosity/permeability values change; no apparent-viscosity multiplier.')

    def bound_run(app, deck, base, runtime, name, parameters):
        source = Path(__file__).resolve()
        return run(app, deck, base, runtime, name, dict(parameters,
            preceding_permeability_entrypoint=parameters['mpi_entrypoint_source'],
            mpi_entrypoint_source=str(source),
            mpi_entrypoint_sha256=hashlib.sha256(source.read_bytes()).hexdigest()))

    entry.generate, mpi_case_runner.run = adapted, bound_run
    sys.argv = [sys.argv[0], *remaining]
    entry.main()


if __name__ == '__main__':
    main()
