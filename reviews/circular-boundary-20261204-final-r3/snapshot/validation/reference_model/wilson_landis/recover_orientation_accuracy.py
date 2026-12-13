"""Fresh same-load orientation solve with tighter stopping/refinement.

Retain the failed case and all auditor tolerances. The original frozen
generator, auditors and application remain unchanged.
"""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import os
import subprocess
import sys
import time

COHORT=Path('.agent-runtime/orientation-fullrange-cohort-v1')
sys.path.insert(0,str((COHORT/'validation/reference_model').resolve()))
sys.path.insert(0,str((COHORT/'validation/reference_model/wilson_landis').resolve()))
from orientation import generate


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--name',required=True)
    parser.add_argument('--source-case',default='orientation-fullrange-v1-k21-p2q1')
    parser.add_argument('--opening',type=float)
    parser.add_argument('--method',choices=['refine','fgmres'],default='refine');args=parser.parse_args()
    evidence=Path('validation/evidence/reference-model');receipt=evidence/(args.name+'.json')
    assert not receipt.exists()
    manifest=json.loads((COHORT/'manifest.json').read_text());assert all(sha(COHORT/p)==h for p,h in manifest['files'].items())
    source_path=evidence/(args.source_case+'.json');source=json.loads(source_path.read_text());old=source['parameters']
    deck=Path('.agent-runtime/reference-model/wilson-landis/orientation')/(args.name+'.i');assert not deck.exists()
    opening=old['opening'] if args.opening is None else args.opening
    p=generate(deck,p=old['lattice_p'],q=old['lattice_q'],opening=opening,spacing=old['spacing'],
               half_width=old['half_width'],repeat=old['repeat'],pressure_penalty=old['pressure_penalty'],printed_trace=True)
    p['printed_trace']=True
    if args.opening is None:
        assert p==old
        assert sha(deck.with_suffix('.msh'))==source['mesh_sha256']
    text=deck.read_text().replace('  nl_abs_tol = 1e-11','  nl_abs_tol = 1e-12\n  nl_max_its = 8')
    text=text.replace('  nl_rel_tol = 1e-10','  nl_rel_tol = 1e-14')
    text=text.replace('-mat_mumps_icntl_14\'', '-mat_mumps_icntl_14 -mat_mumps_icntl_10\'')
    text=text.replace("preonly lu mumps 400'", "preonly lu mumps 400 10'")
    if args.method=='fgmres':
        text=text.replace('-mat_mumps_icntl_10\'', '-mat_mumps_icntl_10 -ksp_rtol -ksp_max_it\'')
        text=text.replace("preonly lu mumps 400 10'", "fgmres lu mumps 400 10 1e-12 30'")
    deck.write_text(text);p['accuracy_recovery']=dict(method=args.method,nl_abs_tol=1e-12,nl_rel_tol=1e-14,
        maximum_iterations=8,mumps_refinement_steps=10,source_case=args.source_case,source_receipt_sha256=sha(source_path))
    app=Path('.agent-runtime/wide-storage-cohort/moose_app/four_phase_fracture-opt').resolve()
    library=app.parent/'lib/libfour_phase_fracture-opt.so.0';assert sha(library)==source['library_sha256']
    base=Path('build/reference-model/wilson-landis/orientation')/args.name;log_path=deck.with_suffix('.log')
    command=[str(app),'--n-threads=1','-i',str(deck),'Outputs/file_base='+str(base)]
    env=dict(os.environ,LD_PRELOAD=str(library),OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1');maps={}
    with log_path.open('w') as log:
        child=subprocess.Popen(command,env=env,stdout=log,stderr=subprocess.STDOUT)
        while child.poll() is None:
            try:lines=Path(f'/proc/{child.pid}/maps').read_text().splitlines()
            except FileNotFoundError:lines=[]
            found={l.split()[-1] for l in lines if 'libfour_phase_fracture-opt.so' in l}
            if found:
                assert found=={str(library)};maps[str(child.pid)]={p:sha(p) for p in found}
            time.sleep(.1)
    rows=[]
    if base.with_suffix('.csv').exists():
        with base.with_suffix('.csv').open() as f:rows=list(csv.DictReader(f))
    result=dict(scope='Fresh accuracy-recovery attempt with unchanged forcing, finite material, geometry and hard audit tolerances; no success claim before all gates.',
        parameters=p,exit_code=child.returncode,history=rows,input_sha256=sha(deck),mesh_sha256=sha(deck.with_suffix('.msh')),
        library_sha256=sha(library),library_unchanged_during_run=sha(library)==source['library_sha256'],
        actual_library_bindings=maps,driver_sha256=sha(__file__),source_receipt_sha256=sha(source_path),command=command)
    if rows:result['mean_reference_flow']=float(rows[-1]['flow'])/p['length']
    receipt.write_text(json.dumps(result,indent=2)+'\n');assert len(maps)==1
    assert child.returncode==0,(args.name,child.returncode,str(log_path))
    for script,extra in [('verify_orientation_batched.py',['--evidence-name',args.name+'-batched-mass-work']),
                         ('measure_orientation_opening.py',['--name',args.name+'-geometry'])]:
        audit_log=Path('.agent-runtime')/(args.name+'-'+script+'.log')
        with audit_log.open('w') as f:
            outcome=subprocess.run([sys.executable,str(COHORT/'validation/reference_model/wilson_landis'/script),args.name,*extra],stdout=f,stderr=subprocess.STDOUT,
                                   env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1'))
        assert outcome.returncode==0,(script,audit_log)
    print(args.name,'passed unchanged mass/work/geometry gates',flush=True)


if __name__=='__main__':main()
