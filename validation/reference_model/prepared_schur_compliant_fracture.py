"""Pressure Schur solver control for the unchanged compliant EG equations.

Group displacement, water velocity and damage in the first block; pressure,
its cell enrichment and gauge form the second. Use global block LU factors
with the sparse selfp Schur approximation and monitor the true outer residual.
This small-case candidate requires field and independent balance verification
before any opening-refined replay.
"""
from pathlib import Path
import hashlib
import mpi_case_runner
import prepared_intrinsic_fracture as workflow
import prepared_checkpointed_compliant_fracture as entry


SPLIT = """
[Preconditioning]
  [pressure_schur]
    type = FSP
    full = true
    topsplit = coupled
    [coupled]
      splitting = 'mechanical pressure'
      splitting_type = schur
      petsc_options_iname = '-pc_fieldsplit_schur_fact_type -pc_fieldsplit_schur_precondition'
      petsc_options_value = 'full selfp'
    []
    [mechanical]
      vars = 'ux uy vwx vwy d'
      petsc_options_iname = '-ksp_type -pc_type -pc_factor_mat_solver_type -mat_mumps_icntl_14 -mat_mumps_icntl_23'
      petsc_options_value = 'preonly lu mumps 100 2048'
    []
    [pressure]
      vars = 'pw pressure_cell pressure_gauge'
      petsc_options_iname = '-ksp_type -pc_type -pc_factor_mat_solver_type -mat_mumps_icntl_14 -mat_mumps_icntl_23'
      petsc_options_value = 'preonly lu mumps 100 2048'
    []
  []
[]
"""


def main():
    old_render, old_run = workflow.render, mpi_case_runner.run

    def render(parts, tail):
        if 'pw' in parts['Variables']:
            assert 'vgx' not in parts['Variables'], 'Single-water solver control.'
            names = "  petsc_options_iname = '-snes_type -ksp_type -pc_type -pc_factor_mat_solver_type'"
            values = "  petsc_options_value = 'vinewtonrsls preonly lu mumps'"
            assert tail.count(names) == tail.count(values) == 1
            tail = tail.replace(names, "  petsc_options_iname = '-snes_type -ksp_type -ksp_rtol -ksp_atol -ksp_max_it -ksp_gmres_restart -ksp_norm_type -ksp_pc_side'")
            tail = tail.replace(values, "  petsc_options_value = 'vinewtonrsls fgmres 1e-11 1e-16 1000 100 unpreconditioned right'")
            monitor = "  petsc_options = '-snes_linesearch_monitor'"
            assert tail.count(monitor) == 1
            tail = tail.replace(monitor, monitor[:-1]+" -ksp_monitor_true_residual -ksp_converged_reason -ksp_error_if_not_converged'")
            assert '[Preconditioning]' not in tail and 'Preconditioning' not in parts
            tail += SPLIT
        return old_render(parts, tail)

    def run(app, deck, base, runtime, name, parameters):
        source = Path(__file__).resolve()
        loading = parameters['stage'] == 'coupled_loading'
        params = dict(parameters,
                      preceding_schur_entrypoint=parameters['mpi_entrypoint_source'],
                      mpi_entrypoint_source=str(source),
                      mpi_entrypoint_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                      linear_solver='FGMRES pressure Schur selfp, global block MUMPS' if loading else 'unchanged preparation',
                      solver_control_scope=__doc__,
                      true_linear_residual_monitored=loading,
                      ksp_rtol=1e-11 if loading else None,
                      ksp_atol=1e-16 if loading else None,
                      physical_equations_and_nonlinear_tolerances_changed=False,
                      refined_flow_verification_established=False)
        return old_run(app, deck, base, runtime, name, params)

    workflow.render, mpi_case_runner.run = render, run
    entry.main()


if __name__ == '__main__':
    main()
