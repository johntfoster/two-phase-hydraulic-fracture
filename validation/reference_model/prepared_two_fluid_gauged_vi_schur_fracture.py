"""Capillary gas-water control including both EG representation gauges.

Group both intrinsic phase velocities with displacement and damage. Pressure
and saturation, including both EG cell enrichments and the pressure gauge,
form the other block. Retain the same physical equations and separate phase
ledgers. Use explicit true-residual convergence and the water control's
unchanged tolerances, reorthogonalization and restart length.
"""
from pathlib import Path
import hashlib
import sys
import mpi_case_runner
import prepared_intrinsic_fracture as workflow
import prepared_checkpointed_compliant_fracture as entry
from prepared_schur_compliant_fracture import SPLIT


def main():
    old_render, old_run = workflow.render, mpi_case_runner.run
    manifest = Path('.agent-runtime/vi-field-split-cohort-r3/source-manifest-r1.json')

    def render(parts, tail):
        if 'pw' in parts['Variables']:
            assert all(name in parts['Variables'] for name in ['vgx', 'vgy', 'sg', 'saturation_cell', 'saturation_gauge'])
            names = "  petsc_options_iname = '-snes_type -ksp_type -pc_type -pc_factor_mat_solver_type'"
            values = "  petsc_options_value = 'vinewtonrsls preonly lu mumps'"
            assert tail.count(names) == tail.count(values) == 1
            tail = tail.replace(names, "  petsc_options_iname = '-snes_type -ksp_type -ksp_rtol -ksp_atol -ksp_max_it -ksp_gmres_restart -ksp_norm_type -ksp_pc_side -ksp_gmres_cgs_refinement_type'")
            tail = tail.replace(values, "  petsc_options_value = 'vinewtonrsls fgmres 1e-11 1e-16 1000 10 unpreconditioned right refine_always'")
            monitor = "  petsc_options = '-snes_linesearch_monitor'"
            assert tail.count(monitor) == 1
            tail = tail.replace(monitor, monitor[:-1]+" -ksp_monitor_true_residual -ksp_converged_reason -ksp_error_if_not_converged'")
            assert '[Preconditioning]' not in tail and 'Preconditioning' not in parts
            split = SPLIT.replace('    type = FSP\n', '    type = VIReducedFieldSplitPreconditioner\n    enforce_true_linear_residual = true\n')
            split = split.replace("vars = 'ux uy vwx vwy d'", "vars = 'ux uy vgx vgy vwx vwy d'")
            split = split.replace("vars = 'pw pressure_cell pressure_gauge'", "vars = 'pw pressure_cell pressure_gauge sg saturation_cell saturation_gauge'")
            tail += split
        return old_render(parts, tail)

    def run(app, deck, base, runtime, name, parameters):
        source = Path(__file__).resolve()
        loading = parameters['stage'] == 'coupled_loading'
        params = dict(parameters,
                      preceding_two_fluid_split_entrypoint=parameters['mpi_entrypoint_source'],
                      mpi_entrypoint_source=str(source),
                      mpi_entrypoint_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                      two_fluid_split_scope=__doc__,
                      vi_field_split_cohort_manifest=str(manifest),
                      vi_field_split_cohort_manifest_sha256=hashlib.sha256(manifest.read_bytes()).hexdigest(),
                      linear_solver='True-residual FGMRES with capillary pressure-saturation Schur block' if loading else 'unchanged preparation',
                      enforce_true_linear_residual=loading,
                      ksp_rtol=1e-11 if loading else None,
                      ksp_atol=1e-16 if loading else None,
                      krylov_restart=10 if loading else None,
                      physical_equations_and_nonlinear_tolerances_changed=False,
                      refined_flow_verification_established=False)
        return old_run(app, deck, base, runtime, name, params)

    workflow.render, mpi_case_runner.run = render, run
    if '--app' not in sys.argv:
        sys.argv += ['--app', '.agent-runtime/vi-field-split-cohort-r3/moose_app/four_phase_fracture-opt']
    entry.main()


if __name__ == '__main__':
    main()
