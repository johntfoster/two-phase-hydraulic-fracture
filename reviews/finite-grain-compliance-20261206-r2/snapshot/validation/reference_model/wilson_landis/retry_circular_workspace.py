"""Retry a preserved circular deck after demonstrated factorization workspace failure.

Only MUMPS ICNTL(14), the percentage workspace allowance, changes. Equations,
mesh, preparation, physical parameters and nonlinear stopping gates are retained.
"""
from pathlib import Path
import argparse
import hashlib
import json
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import mpi_case_runner


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('source');p.add_argument('--name',required=True)
    p.add_argument('--workspace-percent',type=int,default=400);a=p.parse_args();assert a.workspace_percent>0
    E=Path('validation/evidence/reference-model');source=E/(a.source+'.json');old=json.loads(source.read_text())
    assert old['exit_code']!=0 and old['all_ranks_library_verified']
    original=next(Path(k) for k in old['bindings'] if k.endswith('/flow.i'))
    log=next(Path(k) for k in old['bindings'] if k.endswith('/'+a.source+'.log'))
    assert sha(original)==old['bindings'][str(original)] and sha(log)==old['bindings'][str(log)]
    assert 'FACTOR_OUTMEMORY' in log.read_text(errors='replace')
    text=original.read_text();assert '-mat_mumps_icntl_14' not in text
    assert text.count("-snes_linesearch_type'")==1 and text.count("1e-14 bt'")==1
    text=text.replace("-snes_linesearch_type'","-mat_mumps_icntl_14 -snes_linesearch_type'")
    text=text.replace("1e-14 bt'",f"1e-14 {a.workspace_percent} bt'")
    # Check that the allowance is the entire textual change.
    assert text.replace('-mat_mumps_icntl_14 ','').replace(f'1e-14 {a.workspace_percent} bt', '1e-14 bt')==original.read_text()
    runtime=Path('.agent-runtime/reference-model/wilson-landis')/a.name;runtime.mkdir(parents=True,exist_ok=False)
    deck=runtime/'flow.i';deck.write_text(text)
    app=next(Path(k) for k in old['bindings'] if Path(k).name=='four_phase_fracture-opt')
    assert sha(app.parent/'lib/libfour_phase_fracture-opt.so.0')==old['library_sha256']
    parameters=dict(old['parameters'],workspace_retry_source=a.source,source_receipt_sha256=sha(source),
        original_input_sha256=sha(original),mumps_workspace_percent=a.workspace_percent,
        workspace_allowance_only_change=True,mpi_entrypoint_source=str(Path(__file__).resolve()))
    mpi_case_runner.RANKS=old['parameters']['mpi_ranks']
    mpi_case_runner.run(app,deck,Path('build/reference-model/wilson-landis')/a.name,runtime,a.name,parameters)


if __name__=='__main__':
    main()
