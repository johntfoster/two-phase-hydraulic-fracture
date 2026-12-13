"""Same-library native state restart for an explicit-compliance crack.

The source checkpoint must be terminal and fully bound. Mesh, fields and
material history come from it; essential data, physics and solver controls
remain in the source input. Only start/end times and output base change.
"""
from pathlib import Path
import argparse
import copy
import hashlib
import json
import re
import mpi_case_runner


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('source');p.add_argument('--name',required=True);p.add_argument('--end',type=float,required=True);a=p.parse_args()
    E=Path('validation/evidence/reference-model');source=E/(a.source+'.json');r=json.loads(source.read_text());params=copy.deepcopy(r['parameters'])
    assert r['exit_code']==0 and r['all_ranks_library_verified'] and params['native_checkpoint_output']
    assert params['grain_compliance_choice']=='physical' and params['beta_s']==1/params['material']['K_s']
    sha=lambda path:hashlib.sha256(Path(path).read_bytes()).hexdigest()
    for path,digest in r['bindings'].items():assert sha(path)==digest,path
    app=Path(params['app']).resolve();assert sha(app.parent/'lib/libfour_phase_fracture-opt.so.0')==r['library_sha256']
    base=Path('build/reference-model')/a.source;cpdir=Path(str(base)+'_cp')
    steps=sorted((int(q.name.split('-mesh')[0]),q) for q in cpdir.glob('*-mesh.cpa.gz'));assert steps
    step,mesh=steps[-1];checkpoint=Path(str(mesh).removesuffix('-mesh.cpa.gz')).resolve()
    old_end=float(r['history'][-1]['time']);assert a.end>old_end
    checkpoint_hashes={str(q):sha(q) for q in cpdir.rglob('*') if q.is_file()}
    original=Path('.agent-runtime/reference-model')/a.source/'flow.i';assert sha(original)==r['input_sha256'];text=original.read_text()
    runtime=Path('.agent-runtime/reference-model')/a.name;runtime.mkdir(exist_ok=False)
    text,n=re.subn(r'^\[Mesh\]\n.*?^\[\]\n',f'[Mesh]\n  file = {mesh.resolve()}\n[]\n',text,flags=re.M|re.S);assert n==1
    text,n=re.subn(r'^\[ICs\]\n.*?^\[\]\n','',text,flags=re.M|re.S);assert n==1
    text=re.sub(r'^[ \t]+initial_condition[ \t]*=.*\n','',text,flags=re.M)
    assert text.count('[Problem]\n')==1;text=text.replace('[Problem]\n',f'[Problem]\n  restart_file_base = {checkpoint}\n')
    assert text.count('[Executioner]\n')==1;text=text.replace('[Executioner]\n',f'[Executioner]\n  start_time = {old_end:.17g}\n')
    text,n=re.subn(r'^  end_time = .*$',f'  end_time = {a.end:.17g}',text,flags=re.M);assert n==1
    deck=runtime/'flow.i';deck.write_text(text)
    params.update(name=a.name,end=a.end,start_time=old_end,native_restart_from=a.source,native_restart_receipt_sha256=sha(source),native_checkpoint_base=str(checkpoint),native_checkpoint_files_sha256=checkpoint_hashes,native_restart_source=str(Path(__file__).resolve()),mpi_entrypoint_source=str(Path(__file__).resolve()))
    mpi_case_runner.RANKS=params['mpi_ranks']
    mpi_case_runner.run(app,deck,Path('build/reference-model')/a.name,runtime,a.name,params)
    assert all(sha(q)==h for q,h in checkpoint_hashes.items())


if __name__=='__main__':main()
