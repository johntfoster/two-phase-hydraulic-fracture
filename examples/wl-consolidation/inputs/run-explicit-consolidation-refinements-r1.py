from pathlib import Path
import json,hashlib,subprocess,time,traceback,sys,os
D=Path('.agent-runtime/detached-launches');E=Path('validation/evidence/reference-model');name='explicit-grain-WL-consolidation-refinements-r1';state=D/(name+'-state.json');out=E/(name+'-execution.json');assert not state.exists() and not out.exists()
entry=Path('validation/reference_model/wilson_landis/consolidation_explicit_grain.py');audit=entry.with_name('verify_explicit_consolidation_fields.py');sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest();paths=[Path(__file__),entry,audit];status=dict(stage='starting',started_unix=time.time(),records=[],bindings={str(p):sha(p) for p in paths})
def save():
 status['observed_unix']=time.time();temp=state.with_suffix('.tmp');temp.write_text(json.dumps(status,indent=2)+'\n');temp.replace(state)
def run(label,cmd,receipt):
 assert not receipt.exists();status['stage']=label
 with (D/(label+'.log')).open('x') as log:child=subprocess.Popen(cmd,stdout=log,stderr=subprocess.STDOUT,env=dict(os.environ,OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1'))
 status['active_child']=dict(pid=child.pid,birth_ticks=int(Path('/proc',str(child.pid),'stat').read_text().rsplit(')',1)[1].split()[19]),command=cmd);save();code=child.wait();status.pop('active_child');status['records'].append(dict(stage=label,exit_code=code,receipt=str(receipt)));save();assert code==0 and receipt.exists();r=json.loads(receipt.read_text());assert r['passed']
 for p,h in r['bindings'].items():assert sha(p)==h,p
save()
try:
 for cells,steps in [(100,40),(200,80),(400,160)]:
  case=f'explicit-grain-WL-consolidation-n{cells}-t{steps}-r1'
  run(case,[sys.executable,str(entry),'--name',case,'--cells',str(cells),'--steps',str(steps)],E/(case+'-series.json'))
  run(case+'-fields',[sys.executable,str(audit),case,'--name',case+'-fields'],E/(case+'-fields.json'))
 status.update(stage='all_execution_and_field_gates_passed',passed=True)
except Exception as error:status.update(stage='stopped_for_inspection',passed=False,error=repr(error),traceback=traceback.format_exc())
finally:save();out.write_text(json.dumps(status,indent=2)+'\n')
