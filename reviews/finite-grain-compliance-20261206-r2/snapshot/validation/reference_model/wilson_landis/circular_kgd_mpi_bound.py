"""Circular KGD MPI entry with generated mesh and recipe source bindings.

Uses the unchanged finite-material circular recipe. This separate entry avoids
editing the first MPI entry while its producer is live. Execution receipts
include the mesh needed by subsequent exact preparation-reuse checks.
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
        entry = Path(__file__).resolve(); recipe = Path(workflow.__file__).resolve()
        params = dict(parameters, reference_mesh_runtime_path=str(runtime/'disk.msh'),
            mpi_entrypoint_source=str(entry),
            mpi_entrypoint_sha256=hashlib.sha256(entry.read_bytes()).hexdigest(),
            circular_recipe_source=str(recipe),
            circular_recipe_sha256=hashlib.sha256(recipe.read_bytes()).hexdigest())
        return mpi_case_runner.run(app, deck, base, runtime, name, params)

    workflow.run_stage = run
    sys.argv = [sys.argv[0], *remaining]
    workflow.main()


if __name__ == '__main__':
    main()
