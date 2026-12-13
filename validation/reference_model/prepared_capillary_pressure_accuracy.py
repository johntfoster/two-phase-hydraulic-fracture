"""Tighten the algebraic tolerance of the unchanged capillary flow recipe.

Preparation, physical data, time steps, penalties and equations stay fixed.
The original independent work and conservation gates remain unchanged.
"""
from pathlib import Path
import hashlib

import mpi_case_runner
import prepared_intrinsic_fracture as workflow
import prepared_capillary_intrinsic_pressure_gradient as entry


def main():
    original_render, original_run = workflow.render, mpi_case_runner.run

    def render(parts, tail):
        if 'pw' in parts['Variables']:
            baseline = '  nl_abs_tol = 1e-13\n'
            assert tail.count(baseline) == 1
            assert '  nl_rel_tol = 1e-13\n' in tail
            assert '[Debug]' not in tail
            tail = tail.replace(baseline, '  nl_abs_tol = 1e-14\n')
            tail += '[Debug]\n  show_var_residual_norms = true\n[]\n'
        return original_render(parts, tail)

    def run(app, deck, base, runtime, name, parameters):
        source = Path(__file__).resolve()
        params = dict(parameters, coupled_nonlinear_absolute_tolerance=1e-14,
            previous_coupled_nonlinear_absolute_tolerance=1e-13,
            coupled_nonlinear_relative_tolerance=1e-13,
            algebraic_accuracy_control_only=True, variable_residual_norms_reported=True,
            independent_acceptance_gates_unchanged=True,
            preceding_accuracy_entrypoint=parameters['mpi_entrypoint_source'],
            mpi_entrypoint_source=str(source),
            mpi_entrypoint_sha256=hashlib.sha256(source.read_bytes()).hexdigest())
        return original_run(app, deck, base, runtime, name, params)

    workflow.render, mpi_case_runner.run = render, run
    entry.main()


if __name__ == '__main__':
    main()
