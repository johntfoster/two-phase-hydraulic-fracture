"""MPI entry point for the unchanged prepared physical fracture recipe."""
from pathlib import Path
import argparse,hashlib,sys
import mpi_case_runner
import prepared_intrinsic_fracture as workflow
import prepared_physical_fracture as physical


def main():
    p=argparse.ArgumentParser(description=__doc__,add_help=False);p.add_argument('--mpi-ranks',type=int,default=4);p.add_argument('--match-input-case');a,remaining=p.parse_known_args();assert a.mpi_ranks>0
    mpi_case_runner.RANKS=a.mpi_ranks
    def run(app,deck,base,runtime,name,parameters):
        entry=Path(__file__)
        params=dict(parameters,mpi_entrypoint_source=str(entry),mpi_entrypoint_sha256=hashlib.sha256(entry.read_bytes()).hexdigest())
        if a.match_input_case and parameters['stage']=='coupled_loading':
            reference=Path('.agent-runtime/reference-model')/a.match_input_case/'flow.i'
            assert deck.read_bytes()==reference.read_bytes(),'MPI comparison requires exact physical input bytes.'
            params.update(mpi_match_input_case=a.match_input_case,mpi_matching_input_sha256=hashlib.sha256(reference.read_bytes()).hexdigest())
        return mpi_case_runner.run(app,deck,base,runtime,name,params)
    workflow.run=run
    sys.argv=[sys.argv[0],*remaining]
    physical.main()


if __name__=='__main__':main()
