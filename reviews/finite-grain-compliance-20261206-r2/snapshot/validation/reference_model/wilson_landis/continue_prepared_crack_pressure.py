"""Continue a completed prescribed-pressure history from its latest native state."""
from pathlib import Path
import argparse
import csv
import json
import os
import re
import subprocess
import time
from circular_fixed_crack import sha


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('parent');p.add_argument('--name',required=True)
    p.add_argument('--end',type=float,required=True);p.add_argument('--dt',type=float)
    args = p.parse_args();E = Path('validation/evidence/reference-model')
    parent_path = E/(args.parent+'.json');parent = json.loads(parent_path.read_text())
    assert parent['exit_code']==0 and all(sha(p)==h for p,h in parent['bindings'].items())
    base_parent = Path('build/reference-model/wilson-landis')/args.parent
    with base_parent.with_suffix('.csv').open() as f:rows = list(csv.DictReader(f))
    start = float(rows[-1]['time']);assert abs(start-parent['parameters']['end'])<1e-12
    assert args.end>start
    dt = args.dt or parent['parameters']['dt'];assert dt>0
    checkpoint_dir = base_parent.parent/(args.parent+'_cp')
    step = max(int(p.name.split('-mesh')[0]) for p in checkpoint_dir.glob('*-mesh.cpa.gz'))
    checkpoint = (checkpoint_dir/f'{step:04d}').resolve()
    pieces = [Path(str(checkpoint)+'-mesh.cpa.gz'),Path(str(checkpoint)+'-restart-0.rd')]
    files = sorted(q for piece in pieces for q in piece.rglob('*') if q.is_file())
    assert files and all(piece.is_dir() for piece in pieces)
    checkpoint_hashes = {str(q):sha(q) for q in files}
    original = Path('.agent-runtime/reference-model/wilson-landis')/args.parent/'solid.i'
    assert sha(original)==parent['bindings'][str(original)]
    runtime = original.parent.with_name(args.name)
    output = base_parent.with_name(args.name);receipt = E/(args.name+'.json')
    assert not runtime.exists() and not receipt.exists() and not output.with_suffix('.e').exists()
    runtime.mkdir(parents=True)
    text = original.read_text()
    assert 'type = VariableOldValueBounds' in text and '  type = Transient\n' in text
    text,count = re.subn(r'^  file = .*?-mesh\.cpa\.gz$',f'  file = {checkpoint}-mesh.cpa.gz',text,flags=re.M);assert count==1
    text,count = re.subn(r'^  restart_file_base = .*$',f'  restart_file_base = {checkpoint}',text,flags=re.M);assert count==1
    for key,value in [('start_time',start),('end_time',args.end),('dt',dt),('dtmin',dt/128)]:
        text,count = re.subn(r'^  '+key+r' = .*$',f'  {key} = {value:.17g}',text,flags=re.M);assert count==1,key
    deck = runtime/'solid.i';deck.write_text(text)
    app = Path(parent['parameters']['app']).resolve();library = (app.parent/'lib/libfour_phase_fracture-opt.so.0').resolve()
    before = sha(library);assert before==parent['library_sha256']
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
                    observed = dict(pid=child.pid,birth=(proc/'stat').read_text().split(') ',1)[1].split()[19],libraries={p:sha(p) for p in paths})
            except (FileNotFoundError,ProcessLookupError):
                pass
            time.sleep(.05)
    assert sha(library)==before and all(sha(p)==h for p,h in checkpoint_hashes.items())
    parameters = dict(parent['parameters'],name=args.name,end=args.end,dt=dt,
                      pressure=parent['parameters']['pressure_rate']*(args.end-1))
    paths = [Path(__file__),parent_path,original,deck,log,*files]
    paths += [Path(p) for p in parent['bindings'] if p.endswith(('.py','/disk.msh'))]
    paths += [output.with_suffix(s) for s in ['.e','.csv'] if output.with_suffix(s).exists()]
    receipt.write_text(json.dumps(dict(scope=__doc__,parameters=parameters,exit_code=child.returncode,
        reference_coefficients=parent['reference_coefficients'],remote_total_stress=parent['remote_total_stress'],
        prepared_case=parent['prepared_case'],restart_source=args.parent,restart_time=start,
        checkpoint_step=step,checkpoint_sha256=checkpoint_hashes,command=command,
        library_sha256=before,observed_process=observed,
        authority=['eq:ct-damage','eq:active-constituent-damage-force','eq:active-exterior-loaded-functional'],
        limitations=['Prescribed pressure and unchanged finite material; no fluid transport or source-figure match.',
                     'Native field/history and loaded phase/source-work audits are required.'],
        bindings={str(path):sha(path) for path in paths}),indent=2)+'\n')
    assert child.returncode==0 and observed and set(observed['libraries'].values())=={before},(receipt,child.returncode)
    print(receipt,flush=True)


if __name__=='__main__':main()
