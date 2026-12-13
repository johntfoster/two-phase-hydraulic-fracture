"""Wait for four workers, verify zero-step continuity, then advance staged KGD.

The original interrupted prefix keeps its null exit and missing terminal
loader receipt. This run initializes fresh numerical material history.
"""
from pathlib import Path
import csv
import datetime
import hashlib
import json
import os
import subprocess
import time
import numpy as np
from netCDF4 import Dataset, chartostring

COHORT=Path('.agent-runtime/recovered-r40-runner-cohort')
EVIDENCE=Path('validation/evidence/reference-model')


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    manifest=json.loads((COHORT/'manifest.json').read_text())
    def verify():
        assert all(digest(COHORT/p)==h for p,h in manifest['files'].items())
    verify()
    staging=EVIDENCE/'recovery-ready-r40-physical-restart-staging.json'
    plan=json.loads(staging.read_text());name=plan['case'];p=plan['parameters']
    bindings={str(COHORT/f) if f.endswith('.py') and (COHORT/f).exists() else f:h
              for f,h in plan['bindings'].items()}
    def bound():
        assert all(digest(f)==h for f,h in bindings.items())
        assert digest(plan['library'])==plan['library_sha256']
    bound()
    app=Path(plan['app']);library=Path(plan['library'])
    source_fields=Path(plan['source_fields']);inputfile=Path(plan['input'])
    state=Path('.agent-runtime')/(name+'-state.json')
    helper=COHORT/'validation/reference_model/wilson_landis'
    env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
    def record(status,**extra):
        state.write_text(json.dumps(dict(status=status,pid=os.getpid(),case=name,
            updated_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),staging_sha256=digest(staging),**extra),indent=2)+'\n')
    def allocation():
        while True:
            active=[]
            for proc in Path('/proc').glob('[0-9]*'):
                try:
                    cmd=proc.joinpath('cmdline').read_bytes().decode().split('\0')
                    stat=proc.joinpath('stat').read_text().split(') ',1)[1].split()
                    if cmd[0].endswith('/four_phase_fracture-opt') and stat[0]!='Z':
                        active.append(dict(pid=int(proc.name),state=stat[0],birth=stat[19]))
                except (OSError,UnicodeError):pass
            # Reserve one worker for the existing serial orientation study.
            if len(active)+4<=16:return
            record('verified_wait_for_four_workers',actual_app_workers=active,
                   required_workers=4,reserved_orientation_worker=1)
            time.sleep(10)
    def execute(command,phase,bind=False):
        maps={};log=Path('.agent-runtime')/(name+'-'+phase+'.log')
        with log.open('x') as stream:
            child=subprocess.Popen(command,stdout=stream,stderr=subprocess.STDOUT,env=env)
            record('running_'+phase,child_pid=child.pid,command=command,log=str(log))
            while child.poll() is None:
                if bind:
                    for proc in Path('/proc').glob('[0-9]*'):
                        try:
                            cmd=proc.joinpath('cmdline').read_bytes().decode().split('\0')
                            if cmd[0]!=str(app) or command[-1] not in cmd:continue
                            loaded={row.split()[-1] for row in proc.joinpath('maps').read_text().splitlines() if 'libfour_phase_fracture-opt.so' in row}
                            if loaded:
                                assert loaded=={str(library)}
                                maps[proc.name]={f:digest(f) for f in loaded}
                                (Path('.agent-runtime')/(name+'-'+phase+'-actual-loader.json')).write_text(json.dumps(maps,indent=2)+'\n')
                        except (OSError,UnicodeError):pass
                time.sleep(.3)
        verify();bound()
        return child.returncode,maps,log
    def command(base,probe=False):
        result=['.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh','run','--',
            'mpiexec','--bind-to','none','-n','4','env','LD_PRELOAD='+str(library),str(app),
            '--n-threads=1','-i',str(inputfile)]
        if probe:result+=['Executioner/num_steps=0']
        return result+['Outputs/file_base='+str(base)]
    def continuity(fields):
        maximum=0.
        with Dataset(source_fields) as a,Dataset(fields) as b:
            assert len(b['time_whole'])>=1 and float(b['time_whole'][0])==p['initialization_time']
            assert np.array_equal(a['connect1'][:],b['connect1'][:])
            assert np.array_equal(a['coordx'][:],b['coordx'][:]) and np.array_equal(a['coordy'][:],b['coordy'][:])
            for kind,variables,suffix in [('nod',['ux','uy','qx','qy','d','pw'],''),('elem',['pressure_cell','water_mass_cell'],'eb1')]:
                na,nb=[list(chartostring(f[f'name_{kind}_var'][:])) for f in [a,b]]
                for v in variables:
                    va=np.asarray(a[f'vals_{kind}_var{na.index(v)+1}{suffix}'][-1])
                    vb=np.asarray(b[f'vals_{kind}_var{nb.index(v)+1}{suffix}'][0])
                    maximum=max(maximum,float(np.max(abs(va-vb))))
            na,nb=[list(chartostring(f['name_glo_var'][:])) for f in [a,b]]
            maximum=max(maximum,abs(float(a['vals_glo_var'][-1,na.index('pressure_gauge')])-float(b['vals_glo_var'][0,nb.index('pressure_gauge')])))
        assert maximum<1e-10,maximum
        return maximum
    base=Path('build/reference-model/wilson-landis')/name
    assert not (EVIDENCE/(name+'.json')).exists()
    allocation()
    probe=Path(str(base)+'-zero-step-probe')
    code,maps,log=execute(command(probe,True),'zero-step-probe',True)
    if code or len(maps)!=4:
        record('terminal_zero_step_execution_or_binding_failure',exit_code=code,captured_mappings=len(maps));return
    with Dataset(probe.with_suffix('.e')) as f:assert len(f['time_whole'])==1
    defect=continuity(probe.with_suffix('.e'))
    gate=EVIDENCE/(name+'-zero-step-continuity.json')
    with gate.open('x') as stream:
        stream.write(json.dumps(dict(scope='Four-rank initial physical-field and compiled inventory continuity only; no old numerical-history preservation or coupled advance claim',
            exit_code=code,maximum_physical_and_compiled_inventory_defect=defect,actual_loader=maps,
            bindings={str(f):digest(f) for f in [staging,inputfile,source_fields,probe.with_suffix('.e'),log,Path(__file__)]}),indent=2)+'\n')
    allocation()
    code,maps,log=execute(command(base),'coupled-advance',True)
    fields=base.with_suffix('.e')
    result=dict(scope='Same-theory physical-field continuation from independently audited interrupted prefix, with fresh numerical material history. Not a zero-start run or native old-history restart.',
        parameters=p,exit_code=code,history=list(csv.DictReader(base.with_suffix('.csv').open())) if base.with_suffix('.csv').exists() else [],
        input_sha256=digest(inputfile),library_sha256=digest(library),library_unchanged_during_run=True,
        driver_sha256=digest(__file__),driver_unchanged_during_run=True,all_rank_library_bindings_validated=len(maps)==4,
        rank_library_bindings=maps,source_sha256=bindings,zero_step_gate_sha256=digest(gate),log_sha256=digest(log))
    target=EVIDENCE/(name+'.json')
    with target.open('x') as stream:stream.write(json.dumps(result,indent=2)+'\n')
    if not fields.exists():record('terminal_missing_output',exit_code=code);return
    defect=continuity(fields)
    audit_codes={}
    for label,cmd in [('mass-work',['python3',str(helper/'verify_kgd_transport_batched.py'),name,'--power','--evidence-name',name+'-mass-power']),
        ('physical-margin',['python3',str(helper/'diagnose_kgd_admissibility.py'),name,'--all-states'])]:
        audit_codes[label]=execute(cmd,label)[0]
    minimum=None
    if not audit_codes['physical-margin']:
        check=json.loads((EVIDENCE/(name+'-admissibility-all-states.json')).read_text())
        minimum=min(v['pore_fraction'] for row in check['history'] for v in row['minimum_pore_by_entity'].values())
    success=code==0 and len(maps)==4 and not any(audit_codes.values()) and minimum is not None and minimum>0
    if success:assert abs(float(result['history'][-1]['time'])-p['end'])<1e-12
    record('completed_staged_continuation_and_audits' if success else 'terminal_execution_or_audit_failure',
        exit_code=code,captured_mappings=len(maps),audit_exit_codes=audit_codes,minimum_sampled_pore_fraction=minimum,
        maximum_initial_continuity_defect=defect,receipt=str(target))


if __name__=='__main__':
    main()
