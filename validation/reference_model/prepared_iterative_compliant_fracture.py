"""FGMRES/Schwarz control on the unchanged explicit-compliance EG equations.

Use exact local MUMPS factors as a preconditioner rather than a global factor.
Check the true linear residual and retain the physical nonlinear tolerances.
The small matched field and independent balance controls must pass before a
refined replay; this adapter does not alter a flux or constitutive equation.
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
    parser.add_argument('--ksp-rtol',type=float,default=1e-11)
    parser.add_argument('--local-factor-cap-mb',type=int,default=2048)
    own,remaining = parser.parse_known_args()
    assert 0<own.ksp_rtol<=1e-10 and 128<=own.local_factor_cap_mb<=4096
    old_render,old_run = workflow.render,mpi_case_runner.run

    def render(parts,tail):
        if 'pw' in parts['Variables']:
            names = "  petsc_options_iname = '-snes_type -ksp_type -pc_type -pc_factor_mat_solver_type'"
            values = "  petsc_options_value = 'vinewtonrsls preonly lu mumps'"
            assert tail.count(names)==tail.count(values)==1
            new_names = ['-snes_type','-ksp_type','-ksp_rtol','-ksp_atol','-ksp_max_it',
                         '-ksp_gmres_restart','-ksp_norm_type','-ksp_pc_side','-pc_type','-pc_asm_overlap',
                         '-sub_ksp_type','-sub_pc_type','-sub_pc_factor_mat_solver_type',
                         '-sub_mat_mumps_icntl_14','-sub_mat_mumps_icntl_23','-sub_mat_mumps_icntl_4']
            new_values = ['vinewtonrsls','fgmres',f'{own.ksp_rtol:.17g}','1e-16','1000',
                          '100','unpreconditioned','right','asm','1','preonly','lu','mumps',
                          '100',str(own.local_factor_cap_mb),'2']
            assert len(new_names)==len(new_values)
            tail = tail.replace(names,"  petsc_options_iname = '"+' '.join(new_names)+"'")
            tail = tail.replace(values,"  petsc_options_value = '"+' '.join(new_values)+"'")
            monitor = "  petsc_options = '-snes_linesearch_monitor'"
            assert tail.count(monitor)==1
            tail = tail.replace(monitor,monitor[:-1]+" -ksp_monitor_true_residual -ksp_converged_reason -ksp_error_if_not_converged'")
        return old_render(parts,tail)

    def run(app,deck,base,runtime,name,parameters):
        source = Path(__file__).resolve()
        loading = parameters['stage']=='coupled_loading'
        updated = dict(parameters,preceding_iterative_entrypoint=parameters['mpi_entrypoint_source'],
                       mpi_entrypoint_source=str(source),
                       mpi_entrypoint_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                       linear_solver='FGMRES with overlapping Schwarz and local MUMPS' if loading else 'unchanged preparation',
                       true_linear_residual_monitored=loading,ksp_rtol=own.ksp_rtol if loading else None,
                       ksp_atol=1e-16 if loading else None,local_factor_cap_mb=own.local_factor_cap_mb if loading else None,
                       physical_equations_and_nonlinear_tolerances_changed=False,
                       refined_flow_verification_established=False)
        return old_run(app,deck,base,runtime,name,updated)

    workflow.render,mpi_case_runner.run = render,run
    sys.argv = [sys.argv[0],*remaining]
    entry.main()


if __name__=='__main__':
    main()
