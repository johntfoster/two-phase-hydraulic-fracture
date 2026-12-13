"""Control MUMPS factor storage without changing the physical EG equations.

Both modes retain native checkpoint output and the same VI Newton/direct
solve controls. Out-of-core storage and its local memory cap are explicit;
their coupled-field and work checks precede use on the opening-refined mesh.
"""
from pathlib import Path
import argparse
import hashlib
import sys

import mpi_case_runner
import prepared_intrinsic_fracture as workflow
import prepared_checkpointed_compliant_fracture as entry


def main():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument('--factor-storage', choices=['in_core', 'out_of_core'], required=True)
    parser.add_argument('--factor-memory-mb', type=int, default=2048)
    own, remaining = parser.parse_known_args()
    naming = argparse.ArgumentParser(add_help=False)
    naming.add_argument('--name', required=True)
    name, _ = naming.parse_known_args(remaining)
    if not 128 <= own.factor_memory_mb <= 4096:
        raise ValueError('Require an explicit local factor memory cap from128 to4096MB.')
    scratch = (Path('.agent-runtime/mumps-factor-scratch') / name.name).resolve()
    if any(character.isspace() or character in "'\"" for character in str(scratch)):
        raise ValueError('Factor scratch path must be a single PETSc option token.')
    if own.factor_storage == 'out_of_core':
        scratch.mkdir(parents=True, exist_ok=False)
    original_render, original_run = workflow.render, mpi_case_runner.run

    def render(parts, tail):
        if 'pw' in parts['Variables'] and own.factor_storage == 'out_of_core':
            names = "  petsc_options_iname = '-snes_type -ksp_type -pc_type -pc_factor_mat_solver_type'"
            values = "  petsc_options_value = 'vinewtonrsls preonly lu mumps'"
            assert tail.count(names) == tail.count(values) == 1
            tail = tail.replace(names, names[:-1] +
                " -mat_mumps_icntl_22 -mat_mumps_icntl_23 -mat_mumps_icntl_4 -mat_mumps_ooc_tmpdir'")
            tail = tail.replace(values, values[:-1] +
                f" 1 {own.factor_memory_mb} 2 {scratch}'")
        return original_render(parts, tail)

    def run(app, deck, base, runtime, case, parameters):
        source = Path(__file__).resolve()
        loading = parameters['stage'] == 'coupled_loading'
        updated = dict(parameters,
                       preceding_factor_storage_entrypoint=parameters['mpi_entrypoint_source'],
                       mpi_entrypoint_source=str(source),
                       mpi_entrypoint_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                       factor_storage_mode=own.factor_storage if loading else 'unchanged_preparation',
                       factor_memory_cap_mb=own.factor_memory_mb if loading and own.factor_storage == 'out_of_core' else None,
                       factor_scratch=str(scratch) if loading and own.factor_storage == 'out_of_core' else None,
                       factor_storage_changes_physical_equations=False)
        return original_run(app, deck, base, runtime, case, updated)

    workflow.render, mpi_case_runner.run = render, run
    sys.argv = [sys.argv[0], *remaining]
    entry.main()


if __name__ == '__main__':
    main()
