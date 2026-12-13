"""Explicit MUMPS workspace control for prepared or native compliant cracks.

This changes only the factorization workspace in the executed loading input.
Preparation, constitutive law, discretization, time steps and tolerances remain
unchanged. Original runs retain their inputs and factorization-failure evidence.
"""
from pathlib import Path
import argparse
import hashlib
import sys
import mpi_case_runner


def main():
    p=argparse.ArgumentParser(description=__doc__,add_help=False)
    p.add_argument('--workflow',choices=['prepared','native'],required=True)
    p.add_argument('--workspace-percent',type=int,required=True)
    a,remaining=p.parse_known_args();assert a.workspace_percent>0
    if a.workflow=='prepared':
        import prepared_checkpointed_compliant_fracture as entry
    else:
        import run_compliant_native_restart as entry
    original_run=mpi_case_runner.run
    def run(app,deck,base,runtime,name,parameters):
        params=dict(parameters)
        if params['stage']=='coupled_loading':
            path=Path(deck);text=path.read_text();assert '-mat_mumps_icntl_14' not in text
            before=hashlib.sha256(path.read_bytes()).hexdigest()
            old="'-snes_type -ksp_type -pc_type -pc_factor_mat_solver_type'"
            value="'vinewtonrsls preonly lu mumps'"
            assert text.count(old)==text.count(value)==1
            text=text.replace(old,"'-snes_type -ksp_type -pc_type -pc_factor_mat_solver_type -mat_mumps_icntl_14'")
            text=text.replace(value,f"'vinewtonrsls preonly lu mumps {a.workspace_percent}'")
            path.write_text(text)
            source=Path(__file__).resolve();previous=Path(params['mpi_entrypoint_source'])
            params.update(mumps_workspace_percent=a.workspace_percent,workspace_control_only=True,
                          input_before_workspace_sha256=before,workspace_previous_entry_source=str(previous),
                          workspace_previous_entry_sha256=hashlib.sha256(previous.read_bytes()).hexdigest(),
                          mpi_entrypoint_source=str(source),mpi_entrypoint_sha256=hashlib.sha256(source.read_bytes()).hexdigest())
        return original_run(app,deck,base,runtime,name,params)
    mpi_case_runner.run=run;sys.argv=[sys.argv[0],*remaining];entry.main()


if __name__=='__main__':main()
