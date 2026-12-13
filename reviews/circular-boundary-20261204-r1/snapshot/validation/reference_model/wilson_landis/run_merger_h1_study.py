"""Run the pending h1 merger stages with verified storage arithmetic and two ranks."""
from pathlib import Path
import datetime,hashlib,json,os,subprocess,time
cohort=Path('.agent-runtime/wide-storage-cohort');folder=cohort/'validation/reference_model/wilson_landis';evidence=Path('validation/evidence/reference-model');state=Path('.agent-runtime/merger-h1-storagewide-study-state.json');completed=[]
audit_folder=Path('.agent-runtime/batched-transport-audit-cohort/validation/reference_model/wilson_landis')
env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
def read(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
controller_hash=sha(__file__)
def record(status,**kw):state.write_text(json.dumps(dict(status=status,pid=os.getpid(),controller_sha256=controller_hash,updated_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),completed=completed,**kw),indent=2)+'\n')
def run(command,phase,case):
 log=Path('.agent-runtime')/(case+'-'+phase+'-h1-queue.log')
 with log.open('x') as f:
  child=subprocess.Popen(command,stdout=f,stderr=subprocess.STDOUT,env=env);record('running_'+phase,case=case,child_pid=child.pid,command=command,log=str(log));code=child.wait()
 assert sha(__file__)==controller_hash
 return code
manifest=read(cohort/'manifest.json');assert all(sha(cohort/p)==h for p,h in manifest['files'].items())
audit_cohort=audit_folder.parents[2]
audit_manifest=read(audit_cohort/'manifest.json');assert all(sha(audit_cohort/p)==h for p,h in audit_manifest['files'].items())
library=cohort/'moose_app/lib/libfour_phase_fracture-opt.so.0'
assert sha(library)=='df539b2694599d2e9e86768cb66706a312788ba6d34ac079d92846e50b3034fa'
prior=read(evidence/'merger-fixed-seed-three-mesh-startup.json');assert prior['library_sha256']==sha(library)
assert len(prior['cases'])==3 and all(c['minimum_sampled_pore_fraction']>0 for c in prior['cases'])
parents={};failed={}
for suffix,dt,end in [('preflight','.001','.01'),('t0p1','.005','.1')]:
 for unit in ['Eprime','sigma0']:
  if unit in failed:continue
  while True:
   live=[]
   for p in Path('/proc').iterdir():
    if not p.name.isdigit():continue
    try:
     status=p.joinpath('stat').read_text().split(') ',1)[1].split()[0]
     if p.joinpath('cmdline').read_bytes().decode().split('\0')[0].endswith('/four_phase_fracture-opt') and status not in ['T','Z']:live.append(int(p.name))
    except FileNotFoundError:pass
   if len(live)+2<=16:break
   record('verified_wait_for_live_worker_capacity',live_application_pids=live);time.sleep(20)
  case=f'merger-printed-storagewide-h1-{unit}-mpi2-'+suffix
  assert not (evidence/(case+'.json')).exists()
  command=['python3',str(folder/'merger.py'),'--name',case,'--spacing','1','--dt',dt,'--end',end,'--compressibility-unit',unit,'--ranks','2','--printed-trace','--nl-rel-tol','1e-10','--nl-abs-tol','1e-12','--app',str((cohort/'moose_app/four_phase_fracture-opt').resolve())]
  if unit in parents:command+=['--restart-from',parents[unit]]
  simulation=run(command,'simulation',case);receipt=evidence/(case+'.json')
  if not receipt.exists():failed[unit]='missing execution receipt';continue
  r=read(receipt);assert r['all_rank_library_bindings_validated'] and r['library_unchanged_during_run'] and r['driver_unchanged_during_run']
  assert r['parameters']['nl_rel_tol']==1e-10 and r['parameters']['nl_abs_tol']==1e-12 and r['parameters']['printed_trace']
  audit=run(['python3',str(audit_folder/'verify_kgd_transport_batched.py'),case,'--power','--evidence-name',case+'-mass-power'],'mass_work_audit',case)
  diagnostic=run(['python3',str(audit_folder/'diagnose_kgd_admissibility.py'),case,'--all-states'],'all_state_pore_audit',case)
  minimum=None
  if not diagnostic:
   c=read(evidence/(case+'-admissibility-all-states.json'));assert c['all_accepted_states_included'];minimum=min(v['pore_fraction'] for f in c['history'] for v in f['minimum_pore_by_entity'].values())
  if simulation or audit or diagnostic or minimum is None or minimum<=0:
   failed[unit]=dict(case=case,simulation=simulation,audit=audit,diagnostic=diagnostic,minimum_pore_fraction=minimum);record('unit_stopped_other_unit_may_continue',failed=failed);continue
  assert abs(float(r['history'][-1]['time'])-float(end))<1e-10
  parents[unit]=case;completed.append(case)
record('completed_requested_stages' if not failed else 'terminal_partial_studies',failed=failed,parents=parents,scope='Fresh h1 compared with h2 prefixes; seed half-width scales with h/2, so this is a coupled mesh/seed-width control, not isolated mesh error. Source h.5 and full propagation still require verification')
