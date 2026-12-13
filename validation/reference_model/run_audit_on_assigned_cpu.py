"""Run a local Python data auditor on the controller's assigned logical CPU."""
from pathlib import Path
import argparse
import os
import runpy
import sys


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cpu',type=int,required=True)
    parser.add_argument('script');parser.add_argument('arguments',nargs=argparse.REMAINDER)
    args=parser.parse_args()
    script=Path(args.script).resolve()
    assert script.is_file() and script.is_relative_to(Path('validation/reference_model').resolve())
    assign=os.sched_setaffinity
    def assigned(pid,requested):
        assert pid in (0,os.getpid()), 'This wrapper controls only its own audit process.'
        return assign(pid,{args.cpu})
    os.sched_setaffinity=assigned
    assigned(0,{args.cpu})
    sys.argv=[str(script),*args.arguments]
    runpy.run_path(str(script),run_name='__main__')


if __name__=='__main__':
    main()
