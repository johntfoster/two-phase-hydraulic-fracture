"""Run the unchanged six-stage KGD audit on one assigned postprocessing CPU."""
from pathlib import Path
import argparse
import os
import subprocess
import sys
import types


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case')
    parser.add_argument('--cpu', type=int, required=True)
    args = parser.parse_args()
    original = Path(__file__).with_name('audit_kgd_replay_with_constraint_work_r2.py')
    namespace = dict(__name__='kgd_audit_resource_wrapper', __file__=str(original))
    exec(compile(original.read_text(), str(original), 'exec'), namespace)
    run = subprocess.run

    def assigned(command, **kwargs):
        assert command[0] == sys.executable and Path(command[1]).is_file()
        wrapped = [sys.executable, 'validation/reference_model/run_audit_on_assigned_cpu.py',
                   '--cpu', str(args.cpu), command[1], *command[2:]]
        environment = dict(kwargs.get('env', os.environ))
        directory = str(Path(command[1]).resolve().parent)
        environment.update(PYTHONPATH=directory+os.pathsep+environment.get('PYTHONPATH', ''),
                           OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1')
        kwargs['env'] = environment
        return run(wrapped, **kwargs)

    namespace['subprocess'] = types.SimpleNamespace(run=assigned)
    sys.argv = [str(original), args.case]
    namespace['main']()


if __name__ == '__main__':
    main()
