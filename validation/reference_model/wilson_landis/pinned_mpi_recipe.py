"""Run an existing benchmark recipe with pinned MPI and inherited CPU placement.

Only the process launch changes: explicit pinned MPI, no MPI rebinding and
one assigned CPU. The recipe, finite material, residuals and gates remain
unchanged. Execution controls and physical acceptance retain separate scopes.
"""
from pathlib import Path
import argparse
import hashlib
import importlib
import json
import os
import resource
import shutil
import subprocess
import sys
import types

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import mpi_case_runner


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cpu', type=int, required=True)
    parser.add_argument('driver', choices=['circular_explicit_grain_mpi','circular_pressure_row_control'])
    a, remaining = parser.parse_known_args()
    launcher = Path(sys.prefix)/'bin/mpiexec'
    assert launcher.exists() and 'Open MPI) 5.0.8' in subprocess.check_output([str(launcher),'--version'],text=True)
    assert shutil.disk_usage('.').free > 2*1024**3
    resource.setrlimit(resource.RLIMIT_AS,(12*1024**3,12*1024**3))
    os.sched_setaffinity(0,{a.cpu})
    sha = lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    entry = importlib.import_module(a.driver)
    controls = []

    def launch(command, **kwargs):
        assert command[0] == 'mpiexec' and '--bind-to' not in command
        command[:] = [str(launcher),'--bind-to','none',*command[1:]]
        runtime = Path(command[command.index('-i')+1]).parent
        child = subprocess.Popen(command,**kwargs)
        path = runtime/'pinned-mpi-launch.json'; assert not path.exists()
        path.write_text(json.dumps(dict(scope=__doc__,pid=child.pid,
            birth_ticks=int(Path('/proc',str(child.pid),'stat').read_text().rsplit(')',1)[1].split()[19]),
            command=command,parent_cpu_affinity=sorted(os.sched_getaffinity(0)),
            address_space_cap_bytes=12*1024**3,source=str(Path(__file__)),source_sha256=sha(__file__)),indent=2)+'\n')
        controls.append(path)
        return child

    original = mpi_case_runner.run
    def run(app,deck,base,runtime,name,p):
        result = original(app,deck,base,runtime,name,dict(p,pinned_mpi_recipe_source=str(Path(__file__).resolve()),
            pinned_mpi_recipe_sha256=sha(__file__),requested_worker_cpu=a.cpu))
        assert len(controls) == 1
        result['bindings'].update({str(path):sha(path) for path in [Path(__file__),launcher,*controls]})
        result['explicit_pinned_MPI_and_no_rebinding'] = True
        receipt = Path('validation/evidence/reference-model')/(name+'.json')
        receipt.write_text(json.dumps(result,indent=2)+'\n')
        return result
    mpi_case_runner.subprocess = types.SimpleNamespace(Popen=launch,STDOUT=subprocess.STDOUT)
    mpi_case_runner.run = run
    sys.argv = [sys.argv[0],*remaining]
    entry.main()


if __name__ == '__main__': main()
