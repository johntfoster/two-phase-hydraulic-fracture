"""Verify native checkpoint field continuity after an observed interruption.

The original loading run has unknown exit status. A successful zero-step probe
does not qualify its mass/work history or complete its interrupted target.
"""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import re
import sys

from netCDF4 import Dataset
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import mpi_case_runner
from verify_circular_kgd_restart import compare


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('source');p.add_argument('--name',required=True)
    p.add_argument('--preparation',required=True);p.add_argument('--app',required=True)
    p.add_argument('--ranks',type=int,default=4);a=p.parse_args()
    E=Path('validation/evidence/reference-model');obs_path=E/(a.source+'-interruption-observation-r1.json')
    obs=json.loads(obs_path.read_text());assert obs['exit_code'] is None and obs['matching_application_processes_absent']
    assert all(sha(k)==v for k,v in obs['bindings'].items())
    for proc in Path('/proc').glob('[0-9]*'):
        try:
            cmd=proc.joinpath('cmdline').read_bytes().split(b'\0')
            assert not (cmd[0].endswith(b'/four_phase_fracture-opt') and a.source.encode() in b' '.join(cmd))
        except OSError:
            pass
    prep_path=E/(a.preparation+'.json');prep=json.loads(prep_path.read_text())
    assert prep['exit_code']==0 and prep['parameters']['stage']=='mechanical_preparation'
    app=Path(a.app).resolve();assert sha(app.parent/'lib/libfour_phase_fracture-opt.so.0')==prep['library_sha256']
    runtime=Path('.agent-runtime/reference-model/wilson-landis')/a.name;runtime.mkdir(exist_ok=False,parents=True)
    root=Path('build/reference-model/wilson-landis');directory=root/(a.source+'_cp')
    step=max(int(p.name.split('-mesh')[0]) for p in directory.glob('*-mesh.cpa.gz'))
    checkpoint=(directory/f'{step:04d}').resolve()
    pieces=[Path(str(checkpoint)+'-mesh.cpa.gz'),*sorted(directory.glob(f'{step:04d}-restart-*.rd'))]
    assert len(pieces)==a.ranks+1
    files=[f for part in pieces for f in ([part] if part.is_file() else part.rglob('*')) if f.is_file()]
    hashes={str(f):sha(f) for f in files}
    rows=list(csv.DictReader((root/(a.source+'.csv')).open()));assert step<len(rows)
    start=float(rows[step]['time']);parent=root/(a.source+'.e')
    with Dataset(parent) as f:
        matches=np.flatnonzero(abs(np.asarray(f['time_whole'][:])-start)<1e-10)
    assert len(matches)==1;frame=int(matches[0])
    original=Path('.agent-runtime/reference-model/wilson-landis')/a.source/'flow.i'
    text=original.read_text()
    text,n=re.subn(r'^\[Mesh\]\n.*?^\[\]\n',f'[Mesh]\n  file = {checkpoint}-mesh.cpa.gz\n[]\n',text,flags=re.M|re.S);assert n==1
    text,n=re.subn(r'^\[ICs\]\n.*?^\[\]\n','',text,flags=re.M|re.S);assert n==1
    text=text.replace('[Problem]\n',f'[Problem]\n  restart_file_base = {checkpoint}\n',1)
    text=text.replace('[Executioner]\n',f'[Executioner]\n  start_time = {start:.17g}\n  num_steps = 0\n',1)
    deck=runtime/'probe.i';deck.write_text(text)
    parameters=dict(prep['parameters'],stage='native_checkpoint_probe',source_case=a.source,
        source_interruption_observation_sha256=sha(obs_path),native_checkpoint_sha256=hashes,
        checkpoint_step=step,start_time=start,reference_mesh_runtime_path=str(original.parent/'disk.msh'),
        mpi_entrypoint_source=str(Path(__file__).resolve()))
    mpi_case_runner.RANKS=a.ranks
    run=mpi_case_runner.run(app,deck,root/a.name,runtime,a.name,parameters)
    differences=compare(root/(a.name+'.e'),0,parent,frame)
    maximum=max(differences.values());passed=maximum<2e-11
    assert all(sha(f)==h for f,h in hashes.items())
    paths=[Path(__file__),obs_path,prep_path,parent,original,deck,E/(a.name+'.json'),root/(a.name+'.e'),
           Path(__file__).with_name('verify_circular_kgd_restart.py')]
    output=E/(a.name+'-continuity.json');assert not output.exists()
    output.write_text(json.dumps(dict(scope=__doc__,passed=passed,source_case=a.source,
        source_execution_exit_code=None,checkpoint_step=step,parent_frame=frame,time=start,
        maximum_saved_field_difference=maximum,gate=2e-11,differences=differences,
        all_rank_libraries_verified=run['all_ranks_library_verified'],checkpoint_files_unchanged=True,
        source_prefix_mass_work_or_propagation_accepted=False,
        bindings={str(f):sha(f) for f in paths}),indent=2)+'\n')
    print(output,passed,maximum,flush=True);assert passed


if __name__=='__main__':
    main()
