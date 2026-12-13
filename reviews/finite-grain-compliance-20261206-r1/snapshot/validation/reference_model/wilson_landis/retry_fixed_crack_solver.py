"""Retry a terminal fixed-crack failure with a larger iteration budget."""
from pathlib import Path
import argparse
import json
import os
import shutil
import subprocess
import time
from circular_fixed_crack import sha


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('case')
    p.add_argument('--name',required=True)
    p.add_argument('--iterations',type=int,default=80)
    args = p.parse_args()
    E = Path('validation/evidence/reference-model')
    source_path = E/(args.case+'.json')
    source = json.loads(source_path.read_text())
    assert source['exit_code'] != 0, 'Only retry a confirmed terminal failure'
    assert all(sha(p)==h for p,h in source['bindings'].items())
    previous = source['observed_process']
    proc = Path('/proc')/str(previous['pid'])
    if proc.exists():
        assert (proc/'stat').read_text().split(') ',1)[1].split()[19] != previous['birth'], 'Original process is still live'
    assert args.iterations > 16
    runtime = Path('.agent-runtime/reference-model/wilson-landis')/args.name
    output = Path('build/reference-model/wilson-landis')/args.name
    receipt = E/(args.name+'.json')
    assert not runtime.exists() and not receipt.exists() and not output.with_suffix('.e').exists()
    runtime.mkdir(parents=True)
    original_deck = next(Path(p) for p in source['bindings'] if p.endswith('/solid.i'))
    original_mesh = next(Path(p) for p in source['bindings'] if p.endswith('/disk.msh'))
    mesh,deck = runtime/'disk.msh',runtime/'solid.i'
    shutil.copy2(original_mesh,mesh)
    text = original_deck.read_text().replace(str(original_mesh.resolve()),str(mesh.resolve()))
    assert '  nl_max_its = 16\n' in text
    text = text.replace('  nl_max_its = 16\n',f'  nl_max_its = {args.iterations}\n')
    text = text.replace('  solve_type = NEWTON\n',"  solve_type = NEWTON\n  petsc_options = '-snes_linesearch_monitor -snes_converged_reason'\n")
    deck.write_text(text)
    app = Path(source['parameters']['app']).resolve()
    library = (app.parent/'lib/libfour_phase_fracture-opt.so.0').resolve()
    library_hash = sha(library)
    assert library_hash == source['library_sha256']
    command = [str(app),'--n-threads=1','-i',str(deck),'Outputs/file_base='+str(output)]
    env = dict(os.environ,LD_PRELOAD=str(library),OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1')
    log,observed = runtime/'solid.log',{}
    with log.open('w') as stream:
        child = subprocess.Popen(command,env=env,stdout=stream,stderr=subprocess.STDOUT)
        while child.poll() is None:
            proc = Path('/proc')/str(child.pid)
            try:
                paths = {str(Path(line.split()[-1]).resolve()) for line in (proc/'maps').read_text().splitlines() if 'libfour_phase_fracture-opt.so' in line}
                if paths:
                    observed = dict(pid=child.pid,birth=(proc/'stat').read_text().split(') ',1)[1].split()[19],libraries={path:sha(path) for path in paths})
            except (FileNotFoundError,ProcessLookupError):
                pass
            time.sleep(.05)
    assert sha(library) == library_hash
    parameters = dict(source['parameters'],name=args.name,maximum_nonlinear_iterations=args.iterations)
    paths = [Path(__file__),source_path,original_deck,original_mesh,mesh,deck,log]
    paths += [Path(path) for path in source['bindings'] if path.endswith('.py')]
    paths += [output.with_suffix(s) for s in ['.e','.csv'] if output.with_suffix(s).exists()]
    result = dict(source,parameters=parameters,exit_code=child.returncode,command=command,
                  observed_process=observed,solver_retry=dict(parent=args.case,from_same_zero_initial_state=True,
                  physical_equations_and_tolerances_unchanged=True,old_iterations=16,new_iterations=args.iterations,
                  diagnostics='PETSc line search and convergence reason'),bindings={str(p):sha(p) for p in paths})
    receipt.write_text(json.dumps(result,indent=2)+'\n')
    assert child.returncode == 0 and observed and set(observed['libraries'].values()) == {library_hash},(receipt,child.returncode)
    print(receipt,flush=True)


if __name__ == '__main__':
    main()
