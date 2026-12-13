"""Existing physical MPI recipe with coupled variable-residual logging only.

The preparation deck is byte-preserved, so its exact reuse guard remains in
force. Only the coupled deck gains the framework Debug output block.
"""
from pathlib import Path
import hashlib
import prepared_intrinsic_fracture as workflow
import prepared_physical_fracture_mpi as entry
import mpi_case_runner


def main():
    original_render=workflow.render
    original_run=mpi_case_runner.run
    def render(parts,tail):
        if 'pw' in parts['Variables']:
            tail+='\n[Debug]\n  show_var_residual_norms = true\n[]\n'
        return original_render(parts,tail)
    def run(app,deck,base,runtime,name,parameters):
        source=Path(__file__).resolve();standard=Path(entry.__file__).resolve()
        sha=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
        parameters=dict(parameters,mpi_entrypoint_source=str(source),mpi_entrypoint_sha256=sha(source),
            standard_mpi_entrypoint_source=str(standard),standard_mpi_entrypoint_sha256=sha(standard),
            coupled_variable_residual_logging_only=True)
        return original_run(app,deck,base,runtime,name,parameters)
    workflow.render=render
    mpi_case_runner.run=run
    entry.main()


if __name__=='__main__':main()
