"""Exact-deck observed MPI replay of a completed circular KGD stage.

Preserves the original mesh, preparation, finite material, published flow
correction and frozen library. This is an execution comparison, not a new
propagation or source-figure verification.
"""
from pathlib import Path
import argparse,hashlib,json,re,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import mpi_case_runner


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('source')
    p.add_argument('--name',required=True);p.add_argument('--ranks',type=int,default=4)
    p.add_argument('--nl-abs-tol',type=float);p.add_argument('--nl-rel-tol',type=float)
    a=p.parse_args();assert a.ranks>0
    E=Path('validation/evidence/reference-model');source=E/(a.source+'.json')
    old=json.loads(source.read_text());assert old['exit_code']==0
    sha=lambda path:hashlib.sha256(Path(path).read_bytes()).hexdigest()
    original=next(Path(path) for path in old['bindings'] if path.endswith('/flow.i'))
    assert sha(original)==old['bindings'][str(original)]
    mesh=next(Path(path) for path in old['bindings'] if path.endswith('/disk.msh'))
    assert sha(mesh)==old['bindings'][str(mesh)]
    runtime=Path('.agent-runtime/reference-model/wilson-landis')/a.name
    assert not (E/(a.name+'.json')).exists();runtime.mkdir(exist_ok=False,parents=True)
    deck=runtime/'flow.i';text=original.read_text()
    assert (a.nl_abs_tol is None)==(a.nl_rel_tol is None),'Select both tolerances for a paired solver control.'
    if a.nl_abs_tol is not None:
        assert a.nl_abs_tol>0 and a.nl_rel_tol>0
        for key,value in [('nl_abs_tol',a.nl_abs_tol),('nl_rel_tol',a.nl_rel_tol)]:
            text,count=re.subn(r'^  '+key+r' = [^\n]+$',f'  {key} = {value}',text,flags=re.M)
            assert count==1
    deck.write_text(text)
    # The exact deck points at the original immutable mesh and preparation.
    app=next(Path(path) for path in old['bindings'] if Path(path).name=='four_phase_fracture-opt')
    assert sha(app.parent/'lib/libfour_phase_fracture-opt.so.0')==old['library_sha256']
    parameters=dict(old['parameters'],mpi_replay_source_case=a.source,
        mpi_replay_source_receipt_sha256=sha(source),reference_mesh_runtime_path=str(mesh),
        mpi_entrypoint_source=str(Path(__file__).resolve()))
    if a.nl_abs_tol is not None:
        parameters.update(nl_abs_tol=a.nl_abs_tol,nl_rel_tol=a.nl_rel_tol,
            original_input_sha256=sha(original),solver_tolerances_only_control=True)
    mpi_case_runner.RANKS=a.ranks
    mpi_case_runner.run(app,deck,Path('build/reference-model/wilson-landis')/a.name,
        runtime,a.name,parameters)


if __name__=='__main__':main()
