"""Observed MPI execution of the circular finite-material KGD recipe.

Creates a fresh same-library preparation unless explicitly reusing one through
the recipe's existing exact-material/mesh/library checks. Retains the published
flow correction and production conforming-face geometry. This entry point
changes execution only; circular_kgd owns all physical and solver parameters.
"""
from pathlib import Path
import argparse
import hashlib
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import mpi_case_runner
import circular_kgd as workflow


def main():
    parser = argparse.ArgumentParser(description=__doc__, add_help=False)
    parser.add_argument('--mpi-ranks', type=int, default=4)
    args, remaining = parser.parse_known_args(); assert args.mpi_ranks > 0
    mpi_case_runner.RANKS = args.mpi_ranks

    def run(app, deck, base, runtime, name, parameters):
        entry = Path(__file__).resolve()
        params = dict(parameters, mpi_entrypoint_source=str(entry),
                      mpi_entrypoint_sha256=hashlib.sha256(entry.read_bytes()).hexdigest())
        return mpi_case_runner.run(app, deck, base, runtime, name, params)

    workflow.run_stage = run
    sys.argv = [sys.argv[0], *remaining]
    workflow.main()


if __name__ == '__main__':
    main()
