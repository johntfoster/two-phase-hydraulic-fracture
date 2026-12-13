"""Refine finite-well time steps at a fixed physical injection start time."""
from pathlib import Path
import argparse, csv, hashlib, json, os, subprocess, sys, time

parser=argparse.ArgumentParser();parser.add_argument('--cells',type=int,default=16);parser.add_argument('--end',type=float,default=3.2);parser.add_argument('--dt',type=float,default=.005);parser.add_argument('--source-start-time',type=float,default=.01);parser.add_argument('--well-half-width',type=float,default=.75);parser.add_argument('--gas',type=float,required=True);parser.add_argument('--name',required=True);parser.add_argument('--ranks',type=int,default=2);parser.add_argument('--app');parser.add_argument('--prepare-only',action='store_true');args=parser.parse_args()
assert args.dt>0 and args.source_start_time>=0
assert abs(args.source_start_time/args.dt-round(args.source_start_time/args.dt))<1e-10
snapshot=Path('.agent-runtime/finite-well-cohort').resolve();sys.path.insert(0,str(snapshot/'validation/reference_model'))
from fracture_injection import generate
name=args.name;runtime=Path('.agent-runtime/reference-model');path=runtime/(name+'.i');base=Path('build/reference-model')/name
assert not Path('validation/evidence/reference-model',name+'.json').exists()
parameters=dict(cells=args.cells,gas=args.gas,matched=False,dt=args.dt,end=args.end,rate=.01,freeze=False,water_bulk=10.,gas_source_fraction=.1 if args.gas else 0.,capillary_curvature=0.,condensed=True,limited_newton=False,well_half_width=args.well_half_width)
generate(path,**parameters)
text=path.read_text();old=f'if(t>{args.dt+1e-10},';new=f'if(t>{args.source_start_time+1e-10},'
assert text.count(old)==2
text=text.replace(old,new).replace('  exodus = true','  exodus = true\n  checkpoint = true')
path.write_text(text);parameters['source_start_time']=args.source_start_time
app=Path(args.app).resolve() if args.app else snapshot/'moose_app/four_phase_fracture-opt';library=app.parent/'lib/libfour_phase_fracture-opt.so.0';before=hashlib.sha256(library.read_bytes()).hexdigest();wrapper_hash=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
if args.prepare_only:
    prepared=runtime/(name+'-prepared.json');assert not prepared.exists()
    prepared.write_text(json.dumps(dict(scope='Prepared fixed-physical-start input only; no MOOSE execution or numerical result',parameters=parameters,input=str(path),input_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),library_sha256=before,wrapper_sha256=wrapper_hash),indent=2)+'\n')
    print(prepared);raise SystemExit(0)
command=['.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh','run','--','mpiexec','--bind-to','none','-n',str(args.ranks),'env','LD_PRELOAD='+str(library),str(app),'--n-threads=1','-i',str(path),'Outputs/file_base='+str(base)]
bindings={}
with (runtime/(name+'.log')).open('w') as log:
    child=subprocess.Popen(command,stdout=log,stderr=subprocess.STDOUT)
    (runtime/(name+'-handle.json')).write_text(json.dumps(dict(wrapper_pid=os.getpid(),launcher_pid=child.pid,ranks=args.ranks,command=command),indent=2)+'\n')
    deadline=time.monotonic()+120
    while child.poll() is None and len(bindings)<args.ranks and time.monotonic()<deadline:
        for line in subprocess.check_output(['ps','-eo','pid,args'],text=True).splitlines():
            fields=line.strip().split(None,1)
            if len(fields)!=2 or not fields[1].startswith(str(app)) or 'Outputs/file_base='+str(base) not in fields[1]:continue
            pid=int(fields[0]);maps=Path('/proc',str(pid),'maps')
            try:loaded=[q.split()[-1] for q in maps.read_text().splitlines() if 'libfour_phase_fracture-opt' in q]
            except FileNotFoundError:continue
            if loaded:
                assert all(Path(q).resolve()==library.resolve() for q in loaded),loaded
                bindings[pid]=sorted(set(loaded))
        time.sleep(.2)
    (runtime/(name+'-loader-bindings.json')).write_text(json.dumps(bindings,indent=2)+'\n')
    code=child.wait()
rows=list(csv.DictReader(base.with_suffix('.csv').open())) if base.with_suffix('.csv').exists() else []
p=dict(parameters);p['condense_solid_velocity']=p.pop('condensed');p.update(name=name,app=str(app),checkpoint=True,mpi_ranks=args.ranks)
receipt=dict(scope='Finite-size prescribed reference injection with fixed physical source start during time-step refinement; active intrinsic shear, parent centered EG/EV and Q2 displacement; same frozen library as the baseline mesh study',parameters=p,exit_code=code,history=rows,
    input_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),library_sha256=before,library_unchanged_during_run=before==hashlib.sha256(library.read_bytes()).hexdigest(),app_sha256=hashlib.sha256(app.read_bytes()).hexdigest(),
    generator_snapshot=str(snapshot),snapshot_manifest_sha256=hashlib.sha256((snapshot/'manifest.json').read_bytes()).hexdigest(),wrapper_sha256=wrapper_hash,wrapper_unchanged_during_run=wrapper_hash==hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    implementation_source_manifest_sha256=hashlib.sha256((app.parent.parent/'source-manifest.json').read_bytes()).hexdigest() if (app.parent.parent/'source-manifest.json').exists() else None,all_rank_library_bindings_validated=len(bindings)==args.ranks,loader_binding_sha256=hashlib.sha256((runtime/(name+'-loader-bindings.json')).read_bytes()).hexdigest())
Path('validation/evidence/reference-model',name+'.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(name,'exit',code,'final time',rows[-1]['time'] if rows else None,flush=True)
assert code==0 and receipt['all_rank_library_bindings_validated']
