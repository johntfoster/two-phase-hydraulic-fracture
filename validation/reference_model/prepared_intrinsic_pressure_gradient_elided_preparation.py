"""Omit unused fraction gradients in mechanical preparation only.

The coupled pressure-gradient recipe already omits them. Mechanical energy,
stress, damage force, constraints and solver settings remain unchanged.
The material's runtime consumer guard remains active in both stages.
"""
from pathlib import Path
import hashlib

import mpi_case_runner
import prepared_intrinsic_pressure_gradient as entry


def main():
    original_adapt, original_run = entry.adapt, mpi_case_runner.run

    def adapt(parts):
        parts = original_adapt(parts)
        if 'pw' not in parts['Variables']:
            assert set(parts['Variables']) == {'ux', 'uy', 'd'}
            assert set(parts['Materials']) == {'active'}
            active = parts['Materials']['active']
            assert active['type'] == 'ADReferenceDamageEnergy'
            assert active.get('compute_fraction_gradients', 'true') in ('true', True)
            assert all(not any('fraction_gradient' in str(value) for value in obj.values())
                       for objects in (parts['Kernels'], parts['BCs']) for obj in objects.values())
            active['compute_fraction_gradients'] = 'false'
        return parts

    def run(app, deck, base, runtime, name, parameters):
        source = Path(__file__).resolve()
        params = dict(parameters, preparation_unused_fraction_gradients_disabled=True,
            preparation_physical_equations_changed=False,
            preparation_gradient_consumer_guard_active=True,
            preceding_preparation_mpi_entrypoint_source=parameters['mpi_entrypoint_source'],
            mpi_entrypoint_source=str(source),
            mpi_entrypoint_sha256=hashlib.sha256(source.read_bytes()).hexdigest())
        return original_run(app, deck, base, runtime, name, params)

    entry.adapt, mpi_case_runner.run = adapt, run
    entry.main()


if __name__ == '__main__':
    main()
