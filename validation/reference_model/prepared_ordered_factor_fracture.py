"""Control matrix ordering without changing the physical loading problem.

Uses the bounded-memory native-checkpoint entry point. Ordering equivalence
must be checked on a closed small case before using a refined diagnostic.
"""
import argparse
import hashlib
from pathlib import Path
import sys

import mpi_case_runner
import prepared_intrinsic_fracture as workflow
import prepared_factor_budget_fracture as bounded


def main():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument('--factor-ordering', choices=['amd', 'pord'], required=True)
    own, remaining = parser.parse_known_args()
    ordering = {'amd': 0, 'pord': 4}[own.factor_ordering]
    original_render, original_run = workflow.render, mpi_case_runner.run

    def render(parts, tail):
        if 'pw' in parts['Variables']:
            lines = tail.splitlines()
            names = [i for i, line in enumerate(lines) if 'petsc_options_iname =' in line]
            values = [i for i, line in enumerate(lines) if 'petsc_options_value =' in line]
            assert len(names) == len(values) == 1
            assert '-mat_mumps_icntl_22' in lines[names[0]]
            for i, addition in [(names[0], ' -mat_mumps_icntl_7 -mat_mumps_icntl_28'),
                                (values[0], f' {ordering} 1')]:
                assert lines[i].endswith("'")
                lines[i] = lines[i][:-1] + addition + "'"
            tail = '\n'.join(lines) + ('\n' if tail.endswith('\n') else '')
        return original_render(parts, tail)

    def run(app, deck, base, runtime, case, parameters):
        source = Path(__file__).resolve()
        updated = dict(parameters,
                       factor_ordering_entrypoint=str(source),
                       factor_ordering_entrypoint_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                       factor_ordering=own.factor_ordering,
                       factor_ordering_icntl7=ordering,
                       factor_ordering_analysis_icntl28=1,
                       factor_ordering_changes_physical_equations=False)
        return original_run(app, deck, base, runtime, case, updated)

    workflow.render, mpi_case_runner.run = render, run
    sys.argv = [sys.argv[0], *remaining]
    bounded.main()


if __name__ == '__main__':
    main()
