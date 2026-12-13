"""Krylov reorthogonalization control with unchanged residual tolerances.

The compact field mapping passes saved-field equivalence, but one recursive
Krylov convergence estimate does not pass its monitored true residual gate.
Refine the classical Gram-Schmidt orthogonalization at every step and retain
the physical equations, bound algorithm and all numerical acceptance gates.
"""
from pathlib import Path
import hashlib
import mpi_case_runner
import prepared_intrinsic_fracture as workflow
import prepared_cached_vi_schur_fracture as entry


def main():
    old_render, old_run = workflow.render, mpi_case_runner.run

    def render(parts, tail):
        if 'pw' in parts['Variables']:
            names, values = " -ksp_norm_type -ksp_pc_side'", " 100 unpreconditioned right'"
            assert tail.count(names) == tail.count(values) == 1
            tail = tail.replace(names, " -ksp_norm_type -ksp_pc_side -ksp_gmres_cgs_refinement_type'")
            tail = tail.replace(values, " 100 unpreconditioned right refine_always'")
        return old_render(parts, tail)

    def run(app, deck, base, runtime, name, parameters):
        source = Path(__file__).resolve()
        params = dict(parameters,
                      preceding_precision_entrypoint=parameters['mpi_entrypoint_source'],
                      mpi_entrypoint_source=str(source),
                      mpi_entrypoint_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                      precision_control_scope=__doc__,
                      krylov_orthogonality_refinement='always' if parameters['stage'] == 'coupled_loading' else 'unchanged preparation',
                      declared_linear_and_nonlinear_tolerances_changed=False)
        return old_run(app, deck, base, runtime, name, params)

    workflow.render, mpi_case_runner.run = render, run
    entry.main()


if __name__ == '__main__':
    main()
