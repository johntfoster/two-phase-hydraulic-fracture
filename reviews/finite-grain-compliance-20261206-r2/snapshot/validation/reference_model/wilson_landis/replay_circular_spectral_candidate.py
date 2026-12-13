"""Fixed-grid circular regression for the shifted-spectrum finite material.

The saved preparation is retained as prescribed regression input, not relabeled
as a new-library equilibrium certificate. No source-figure adoption follows.
The published apparent-viscosity correction remains unchanged. Disabling the
new conforming-face projection retains the older circular cohort's handling
and isolates the spectral evaluation change from that separate correction.
"""
from pathlib import Path
import argparse,hashlib,json,re,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import mpi_case_runner


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('source');p.add_argument('--name',required=True)
    p.add_argument('--app',required=True);p.add_argument('--ranks',type=int,default=4)
    p.add_argument('--nl-abs-tol',type=float,default=1e-14);p.add_argument('--nl-rel-tol',type=float,default=1e-13)
    a=p.parse_args();assert a.ranks>0 and a.nl_abs_tol>0 and a.nl_rel_tol>0
    sha=lambda path:hashlib.sha256(Path(path).read_bytes()).hexdigest()
    E=Path('validation/evidence/reference-model');source=E/(a.source+'.json');old=json.loads(source.read_text())
    assert old['exit_code']==0 and old['parameters']['stage']=='coupled_loading'
    original=next(Path(path) for path in old['bindings'] if path.endswith('/flow.i'))
    assert sha(original)==old['bindings'][str(original)]
    mesh=next(Path(path) for path in old['bindings'] if path.endswith('/disk.msh'))
    assert sha(mesh)==old['bindings'][str(mesh)]
    app=Path(a.app).resolve()
    assert sha(app.parent/'src/materials/ADReferenceDamageEnergy.C')==sha('moose_app/src/materials/ADReferenceDamageEnergy.C')
    runtime=Path('.agent-runtime/reference-model/wilson-landis')/a.name;runtime.mkdir(parents=True,exist_ok=False)
    text=original.read_text();assert text.count('[Problem]\n')==1
    text=text.replace('[Problem]\n','[Problem]\n  project_conforming_reference_faces = false\n')
    for key,value in [('nl_abs_tol',a.nl_abs_tol),('nl_rel_tol',a.nl_rel_tol)]:
        text,count=re.subn(r'^  '+key+r' = [^\n]+$',f'  {key} = {value}',text,flags=re.M);assert count==1
    text=text.replace('[Executioner]\n','[Executioner]\n  abort_on_solve_fail = true\n')
    text+='\n[Debug]\n  show_var_residual_norms = true\n[]\n'
    deck=runtime/'flow.i';deck.write_text(text)
    parameters=dict(old['parameters'],candidate_source_case=a.source,original_input_sha256=sha(original),
        candidate_source_receipt_sha256=sha(source),reference_mesh_runtime_path=str(mesh),
        mpi_entrypoint_source=str(Path(__file__).resolve()),project_conforming_reference_faces=False,
        nl_abs_tol=a.nl_abs_tol,nl_rel_tol=a.nl_rel_tol,fixed_grid_spectral_regression=True,
        inherited_preparation_is_not_a_new_library_equilibrium_certificate=True)
    mpi_case_runner.RANKS=a.ranks
    mpi_case_runner.run(app,deck,Path('build/reference-model/wilson-landis')/a.name,runtime,a.name,parameters)


if __name__=='__main__':main()
