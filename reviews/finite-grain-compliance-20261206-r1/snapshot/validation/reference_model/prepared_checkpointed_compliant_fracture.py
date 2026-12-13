"""Native checkpoint output for the explicit-compliance centered EG crack.

Only loading output is extended. Preparation bytes, all physical laws and
solver controls remain those of the qualified direct-enrichment recipe.
"""
from pathlib import Path
import hashlib
import mpi_case_runner
import prepared_intrinsic_fracture as workflow
import prepared_enrichment_jump_fracture as entry


def main():
    original_render=workflow.render;original_run=mpi_case_runner.run
    def render(parts,tail):
        if 'pw' in parts['Variables']:
            assert tail.count('[Outputs]\n')==1 and 'checkpoint' not in tail
            tail=tail.replace('[Outputs]\n','[Outputs]\n  checkpoint = true\n')
        return original_render(parts,tail)
    def run(app,deck,base,runtime,name,parameters):
        source=Path(__file__).resolve();digest=hashlib.sha256(source.read_bytes()).hexdigest()
        params=dict(parameters,native_checkpoint_output=parameters['stage']=='coupled_loading',
                    checkpoint_entrypoint_source=str(source),checkpoint_entrypoint_sha256=digest,
                    preceding_checkpoint_mpi_entrypoint_source=parameters['mpi_entrypoint_source'],
                    mpi_entrypoint_source=str(source),mpi_entrypoint_sha256=digest)
        return original_run(app,deck,base,runtime,name,params)
    workflow.render=render;mpi_case_runner.run=run;entry.main()


if __name__=='__main__':main()
