"""Apply irreversible uniform-pressure loading after finite crack preparation."""
from pathlib import Path
import argparse
import json
import os
import re
import subprocess
import time
from circular_fixed_crack import sha
from input_file import block


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('prepared_case');p.add_argument('--name',required=True)
    p.add_argument('--dt',type=float,default=.01)
    p.add_argument('--end',type=float,default=1.02)
    p.add_argument('--pressure-rate',type=float,default=.0004)
    args = p.parse_args()
    E = Path('validation/evidence/reference-model')
    parent_path = E/(args.prepared_case+'.json');parent = json.loads(parent_path.read_text())
    assert parent['exit_code']==0 and all(sha(p)==h for p,h in parent['bindings'].items())
    assert args.end>1 and args.dt>0 and args.pressure_rate>0
    runtime = Path('.agent-runtime/reference-model/wilson-landis')/args.name
    output = Path('build/reference-model/wilson-landis')/args.name;receipt = E/(args.name+'.json')
    assert not runtime.exists() and not receipt.exists() and not output.with_suffix('.e').exists()
    runtime.mkdir(parents=True)
    original = next(Path(p) for p in parent['bindings'] if p.endswith('/solid.i'))
    original_mesh = next(Path(p) for p in parent['bindings'] if p.endswith('/disk.msh'))
    checkpoint_dir = Path('build/reference-model/wilson-landis')/(args.prepared_case+'_cp')
    checkpoint = (checkpoint_dir/'0001').resolve()
    assert Path(str(checkpoint)+'-mesh.cpa.gz').is_dir()
    assert parent['checkpoint_files'] and all(sha(p)==parent['bindings'][p] for p in parent['checkpoint_files'])
    text = original.read_text()
    text,count = re.subn(r'^\[Mesh\]\n.*?^\[\]\n',f'[Mesh]\n  file = {checkpoint}-mesh.cpa.gz\n[]\n',text,flags=re.M|re.S)
    assert count==1
    text,count = re.subn(r'^\[ICs\]\n.*?^\[\]\n','',text,flags=re.M|re.S);assert count==1
    text = re.sub(r'^    initial_condition = .*\n','',text,flags=re.M)
    text = f'[Problem]\n  restart_file_base = {checkpoint}\n[]\n'+text
    start = text.index('  [remote_p]\n');stop = text.index('  []',start)+4
    function = block('remote_p',dict(type='ParsedFunction',expression=f"'{args.pressure_rate}*max(t-1,0)'"))
    text = text[:start]+function+text[stop:]
    lower = text.index('  [lower]\n');stop = text.index('  []',lower)
    entry = text[lower:stop].replace('type = ConstantBounds','type = VariableOldValueBounds')
    entry = re.sub(r'^    bound_value = .*\n','',entry,flags=re.M)
    text = text[:lower]+entry+text[stop:]
    text += '[AuxKernels]\n'+block('uniform_pressure',dict(type='FunctionAux',variable='pw',function='remote_p',execute_on="'INITIAL TIMESTEP_BEGIN'"))+'\n[]\n'
    text = text.replace('  type = Steady\n',f'  type = Transient\n  scheme = implicit-euler\n  start_time = 1\n  dt = {args.dt}\n  dtmin = {args.dt/128}\n  end_time = {args.end}\n')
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
    assert sha(library)==before
    parameters = dict(parent['parameters'],name=args.name,pressure=args.pressure_rate*(args.end-1),dt=args.dt,end=args.end,pressure_rate=args.pressure_rate)
    paths = [Path(__file__),parent_path,original,original_mesh,deck,log]
    paths += [Path(p) for p in parent['checkpoint_files']]
    paths += [Path(p) for p in parent['bindings'] if p.endswith('.py')]
    paths += [output.with_suffix(s) for s in ['.e','.csv'] if output.with_suffix(s).exists()]
    receipt.write_text(json.dumps(dict(scope=__doc__,parameters=parameters,exit_code=child.returncode,
        reference_coefficients=parent['reference_coefficients'],remote_total_stress=0.,
        prepared_case=args.prepared_case,restart_time=1.,command=command,library_sha256=before,
        observed_process=observed,authority=['eq:ct-damage','eq:active-constituent-damage-force','eq:active-exterior-loaded-functional'],
        limitations=['Prescribed pressure; no phase transport, mass-conservation or source-figure claim.',
                     'Native restart and irreversible history require saved-field verification.'],
        bindings={str(path):sha(path) for path in paths}),indent=2)+'\n')
    assert child.returncode==0 and observed and set(observed['libraries'].values())=={before},(receipt,child.returncode)
    print(receipt,flush=True)


if __name__=='__main__':
    main()
