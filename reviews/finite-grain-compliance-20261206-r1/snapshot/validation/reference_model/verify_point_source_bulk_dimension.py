"""Point mass must count bulk cells, excluding auxiliary boundary elements.

Traces: eq:active-eg-point-source and sec:active-normal-flow-boundary.
This synthetic mass/entropy fixture tests source allocation, not material law.
"""
from pathlib import Path
import argparse,csv,hashlib,json,os,re,subprocess
from verify_point_mass_source import generate,audit
from input_file import block,section

p=argparse.ArgumentParser(description=__doc__);p.add_argument('--name',required=True)
p.add_argument('--app',default='moose_app/four_phase_fracture-opt')
p.add_argument('--expect-defect',action='store_true');p.add_argument('--ranks',type=int,choices=[1,2],default=1);a=p.parse_args()
runtime=Path('.agent-runtime/reference-model')/a.name;out=Path('build/reference-model')/a.name
receipt=Path('validation/evidence/reference-model')/(a.name+'.json')
assert not runtime.exists() and not out.exists() and not receipt.exists();runtime.mkdir(parents=True);out.mkdir(parents=True)
app=Path(a.app).resolve();lib=app.parent/'lib/libfour_phase_fracture-opt.so.0';sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest();before=sha(lib)
records=[];paths=[Path(__file__),Path(__file__).with_name('verify_point_mass_source.py'),Path(__file__).with_name('input_file.py'),app,lib]
for trace in ['arithmetic','legacy_single_owner']:
 for label,point in [('corner',[0.,0.,0.]),('edge_vertex',[0.,.5,0.]),('interior',[.2,.3,0.])]:
  case=trace+'-'+label;deck=runtime/(case+'.i');base=out/case
  generate(deck,point,True,trace)
  text=deck.read_text()
  text=re.sub(r'^\[Mesh\]\n.*?^\[\]\n',section('Mesh',[
      block('bulk',dict(type='GeneratedMeshGenerator',dim=2,nx=2,ny=2,elem_type='QUAD9')),
      block('faces',dict(type='LowerDBlockFromSidesetGenerator',input='bulk',sidesets="'left right bottom top'",new_block_id=10,new_block_name='BOUNDARY_SIDE_LOWERD_SUBDOMAIN_NORMAL_FLOW'))]),text,flags=re.M|re.S)
  for title in ['Variables','AuxVariables','Materials','Kernels','AuxKernels','DiracKernels','Postprocessors']:
   pattern=r'^\['+title+r'\]\n(.*?)^\[\]\n';m=re.search(pattern,text,re.M|re.S);assert m
   body=m[1]
   def restrict(match):
    name,content=match[1],match[2]
    if 'family = SCALAR' in content:return match[0]
    return '  ['+name+']\n    block = 0\n'+content+'  []\n'
   body=re.sub(r'^  \[([^\]]+)\]\n(.*?)^  \[\]\n',restrict,body,flags=re.M|re.S)
   text=text[:m.start(1)]+body+text[m.end(1):]
  # This material only satisfies the lower-dimensional block bookkeeping.
  text=text.replace('[Materials]\n','[Materials]\n'+block('marker',dict(type='GenericConstantMaterial',block=10,prop_names='unused_boundary_marker',prop_values=0))+'\n')
  text=text.replace('  [jumps]\n','  [jumps]\n    block = 0\n')
  deck.write_text(text);log=deck.with_suffix('.log')
  command=[str(app),'--n-threads=1','-i',str(deck),'Outputs/file_base='+str(base)]
  if a.ranks>1:command=['mpiexec','--bind-to','none','-n',str(a.ranks),'env','LD_PRELOAD='+str(lib),*command]
  environment=dict(os.environ)
  if a.ranks>1:environment.pop('LD_PRELOAD',None)
  else:environment['LD_PRELOAD']=str(lib)
  with log.open('w') as stream:
   result=subprocess.run(command,env=environment,stdout=stream,stderr=subprocess.STDOUT)
  actual=None;defect=None
  if result.returncode==0:
   rows=list(csv.DictReader(base.with_suffix('.csv').open()));actual=float(rows[-1]['mass'])-float(rows[0]['mass'])
   exact=2*(float(rows[-1]['time'])-float(rows[0]['time']));defect=abs(actual-exact)
  local_audit=audit(base,point,True,trace) if result.returncode==0 and not a.expect_defect else None
  records.append(dict(mpi_ranks=a.ranks,independent_cell_sensor_audit=local_audit,trace=trace,point=point,case=label,exit_code=result.returncode,mass_increment=actual,expected_mass_increment=.4,mass_defect=defect))
  paths += [deck,log]
  if base.with_suffix('.csv').exists():paths.append(base.with_suffix('.csv'))
  print(records[-1],flush=True)
assert sha(lib)==before
failed=[r for r in records if r['exit_code']!=0 or r['mass_defect']>1e-10]
controls_pass=all(r['exit_code']==0 and r['mass_defect']<1e-10 for r in records if r['trace']=='legacy_single_owner' or r['case']=='interior')
completed_boundary_defect=any(r['exit_code']==0 and r['mass_defect']>1e-10 for r in records if r['trace']=='arithmetic' and r['case']!='interior')
receipt.write_text(json.dumps(dict(scope=__doc__,passed=not failed,expected_old_defect_demonstrated=bool(controls_pass and completed_boundary_defect) if a.expect_defect else False,cases=records,bindings={str(p):sha(p) for p in paths}),indent=2)+'\n')
if a.expect_defect:
 assert all(r['exit_code']==0 and r['mass_defect']<1e-10 for r in records if r['trace']=='legacy_single_owner' or r['case']=='interior'), 'Control setup must pass before attributing a source defect'
 assert any(r['exit_code']==0 and r['mass_defect']>1e-10 for r in records if r['trace']=='arithmetic' and r['case']!='interior'), 'No completed boundary-source defect was demonstrated'
else:assert not failed,failed
print(receipt)
