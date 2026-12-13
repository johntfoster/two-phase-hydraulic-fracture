"""Execute an MPI rank with separate unbuffered OS-level output capture."""
from pathlib import Path
import os
import sys


def main():
    folder = Path(sys.argv[1])
    rank = int(os.environ['OMPI_COMM_WORLD_RANK'])
    folder.mkdir(parents=True, exist_ok=True)
    with (folder/('rank'+str(rank)+'.log')).open('x') as stream:
        os.dup2(stream.fileno(), 1)
        os.dup2(stream.fileno(), 2)
        os.execv(sys.argv[2], sys.argv[2:])


if __name__ == '__main__':
    main()
