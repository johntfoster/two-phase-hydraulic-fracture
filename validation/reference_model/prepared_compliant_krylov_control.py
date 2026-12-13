"""Change linear accuracy only in a source-matched physical fracture deck.

Use right-preconditioned FGMRES with the same LU/MUMPS factors, explicit
unpreconditioned convergence and true-residual monitoring. Keep the source
finite material, EG/EV, loads, timesteps and nonlinear gates exactly.
Preparation remains the original passed equilibrium.
"""
from pathlib import Path
import argparse
import hashlib
import json
import sys

import mpi_case_runner
import prepared_intrinsic_fracture as workflow
import prepared_checkpointed_compliant_fracture as entry


def main():
    parser=argparse.ArgumentParser(description=__doc__,add_help=False)
    parser.add_argument('--linear-baseline-case',required=True)
    own,remaining=parser.parse_known_args()
    E=Path('validation/evidence/reference-model');source=E/(own.linear_baseline_case+'.json')
    baseline=json.loads(source.read_text());assert baseline['all_ranks_library_verified']
    original=Path('.agent-runtime/reference-model')/own.linear_baseline_case/'flow.i'
    sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    assert sha(original)==baseline['input_sha256']
    for path,digest in baseline['bindings'].items():assert sha(path)==digest,path
    old_names="  petsc_options_iname = '-snes_type -ksp_type -pc_type -pc_factor_mat_solver_type'"
    new_names=old_names[:-1]+" -ksp_pc_side -ksp_norm_type -ksp_rtol -ksp_atol -ksp_max_it -ksp_gmres_restart'"
    old_values="  petsc_options_value = 'vinewtonrsls preonly lu mumps'"
    new_values="  petsc_options_value = 'vinewtonrsls fgmres lu mumps right unpreconditioned 1e-12 1e-20 30 30'"
    old_monitor="  petsc_options = '-snes_linesearch_monitor'"
    new_monitor="  petsc_options = '-snes_linesearch_monitor -ksp_monitor_true_residual'"
    replacements=[(old_names,new_names),(old_values,new_values),(old_monitor,new_monitor)]
    original_render=workflow.render;original_run=mpi_case_runner.run
    def render(parts,tail):
        if 'pw' in parts['Variables']:
            for old,new in replacements:
                assert tail.count(old)==1,old
                tail=tail.replace(old,new)
        return original_render(parts,tail)
    def run(app,deck,base,runtime,name,parameters):
        if parameters['stage']=='coupled_loading':
            text=deck.read_text()
            for old,new in replacements:
                assert text.count(new)==1,new
                text=text.replace(new,old)
            assert text==original.read_text(),'Linear control changed a non-solver input.'
            assert parameters.get('mpi_ranks',mpi_case_runner.RANKS)==1
            assert parameters['material']==baseline['parameters']['material']
            assert parameters['beta_s']==baseline['parameters']['beta_s']
            control=dict(method='fgmres',preconditioner='lu',factor_solver='mumps',pc_side='right',
                norm_type='unpreconditioned',relative_tolerance=1e-12,absolute_tolerance=1e-20,
                maximum_iterations=30,restart=30,true_residual_monitor=True,
                baseline_case=own.linear_baseline_case,nonlinear_gates_unchanged=True,
                all_non_solver_input_bytes_identical=True)
            manifest=runtime/'linear-accuracy-input-control.json'
            paths=[Path(__file__),source,original]
            manifest.write_text(json.dumps(dict(scope=__doc__,control=control,
                baseline_input_sha256=sha(original),new_input_sha256=sha(deck),
                bindings={str(p):sha(p) for p in paths}),indent=2)+'\n')
            parameters=dict(parameters,linear_solver_control=control,
                linear_solver_control_manifest=str(manifest),linear_solver_control_manifest_sha256=sha(manifest),
                preceding_linear_control_entrypoint=parameters['mpi_entrypoint_source'],
                mpi_entrypoint_source=str(Path(__file__).resolve()),mpi_entrypoint_sha256=sha(__file__))
        return original_run(app,deck,base,runtime,name,parameters)
    workflow.render=render;mpi_case_runner.run=run
    sys.argv=[sys.argv[0],*remaining];entry.main()


if __name__=='__main__':main()
