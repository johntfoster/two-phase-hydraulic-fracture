"""Use the assembled fluid block for the solid/fluid Schur preconditioner.

Avoid explicitly forming the dense selfp approximation that failed refined
METIS ordering. The full nonlinear Jacobian and its solid/fluid coupling remain
the Krylov operator. Require the original field and true-residual gates before
refined use; no memory or convergence improvement is assumed.
"""
from pathlib import Path
import hashlib
import mpi_case_runner
import prepared_intrinsic_fracture as workflow
import prepared_solid_fluid_vi_fracture as entry


def main():
    old_render, old_run = workflow.render, mpi_case_runner.run

    def render(parts, tail):
        if 'pw' in parts['Variables']:
            index = tail.index('[Preconditioning]\n')
            block = tail[index:]
            marker = "petsc_options_value = 'full selfp'"
            assert block.count(marker) == 1
            tail = tail[:index]+block.replace(marker, "petsc_options_value = 'full a11'")
        return old_render(parts, tail)

    def run(app, deck, base, runtime, name, parameters):
        source = Path(__file__).resolve()
        params = dict(parameters, Schur_preconditioner='assembled fluid block a11',
                      explicit_selfp_product=False, physical_equations_changed=False,
                      preceding_a11_entrypoint=parameters['mpi_entrypoint_source'],
                      mpi_entrypoint_source=str(source),
                      mpi_entrypoint_sha256=hashlib.sha256(source.read_bytes()).hexdigest())
        return old_run(app, deck, base, runtime, name, params)

    workflow.render, mpi_case_runner.run = render, run
    entry.main()


if __name__ == '__main__':
    main()
