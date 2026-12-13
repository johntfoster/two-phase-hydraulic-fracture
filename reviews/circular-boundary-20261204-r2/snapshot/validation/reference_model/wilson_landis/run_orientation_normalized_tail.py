"""Finish the prescribed aperture range after explicit binary-load qualification."""
from pathlib import Path
import datetime
import hashlib
import json
import os
import subprocess
import time
import numpy as np
from netCDF4 import Dataset,chartostring


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    E=Path('validation/evidence/reference-model');plan_path=E/'orientation-binary-tail-v1-staging.json'
    plan=json.loads(plan_path.read_text());folder=Path(plan['cohort']);manifest=json.loads((folder/'manifest.json').read_text())
    def verify():
        assert sha(folder/'manifest.json')==plan['cohort_manifest_sha256']
        assert all(sha(folder/p)==h for p,h in manifest['files'].items())
        assert all(sha(p)==h for p,h in plan['prerequisites'].items())
    verify();app=Path(plan['app']);library=app.parent/'lib/libfour_phase_fracture-opt.so.0'
    assert sha(library)==plan['library_sha256']
    state=Path('.agent-runtime/orientation-binary-tail-v1-study-state.json');assert not state.exists()
    completed=[]
    def record(status,**extra):
        state.write_text(json.dumps(dict(status=status,pid=os.getpid(),completed=completed,
            plan_sha256=sha(plan_path),updated_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),**extra),indent=2)+'\n')
    def audit_case(case):
        name=case['name'];run=json.loads((E/(name+'.json')).read_text())
        assert run['exit_code']==0 and run['library_sha256']==plan['library_sha256'] and run['library_unchanged_during_run']
        p=run['parameters'];assert abs(p['nominal_pressure_gradient'])==plan['gradient']
        assert p['scaled_nonlinear_absolute_tolerance']==plan['gradient']*1e-11
        assert p['opening']==case['opening'] and p['lattice_p']==case['p'] and p['lattice_q']==case['q']
        mass_path=E/(name+'-batched-mass-work.json');mass=json.loads(mass_path.read_text())
        assert mass['receipt_sha256']==sha(E/(name+'.json'))
        assert mass['maximum_cell_mass_rate_defect']<3e-11 and mass['relative_energy_balance_defect']<1e-5
        base=Path('build/reference-model/wilson-landis/orientation')/name;assert mass['exodus_sha256']==sha(base.with_suffix('.e'))
        geometry=json.loads((E/(name+'-geometry.json')).read_text())['cases'][0]
        assert abs(geometry['volume_equivalent_band_opening']-case['opening'])<1e-11
        assert all(sha(p)==h for p,h in geometry['bindings'].items())
        maps=json.loads((Path('.agent-runtime')/(name+'-actual-loader.json')).read_text());assert len(maps)==1
        assert all(h==plan['library_sha256'] for m in maps.values() for h in m['libraries'].values())
        if case['source_case']==plan['failed_source_case']:
            def fields(case_name):
                path=Path('build/reference-model/wilson-landis/orientation')/(case_name+'.e')
                with Dataset(path) as e:
                    nod={str(n):np.asarray(e[f'vals_nod_var{i+1}'][-1]) for i,n in enumerate(chartostring(e['name_nod_var'][:]))}
                    en=list(chartostring(e['name_elem_var'][:]));pc=np.asarray(e[f'vals_elem_var{en.index("pressure_cell")+1}eb1'][-1])
                    return nod,pc,np.asarray(e['connect1'][:])
            old,oldpc,oldc=fields(case['source_case']);new,newpc,newc=fields(name);assert np.array_equal(oldc,newc)
            errors={n:float(np.max(abs(new[n]/plan['gradient']-old[n]))/max(1.,np.max(abs(old[n])))) for n in ['qx','qy','pw']}
            errors['pressure_cell']=float(np.max(abs(newpc/plan['gradient']-oldpc))/max(1.,np.max(abs(oldpc))))
            assert max(errors.values())<1e-8,errors
            report=E/(name+'-homogeneity.json');assert not report.exists()
            report.write_text(json.dumps(dict(scope='First failed-aperture replay passes actual loader, unchanged hard ledgers/geometry and full1e-8 field homogeneity before tail advance. Original unit-load audit remains failed.',
                source_case=case['source_case'],relative_field_errors=errors,
                bindings={str(p):sha(p) for p in [E/(name+'.json'),E/(case['source_case']+'.json'),base.with_suffix('.e')]}),indent=2)+'\n')
    def execute(command,name,phase,bind=False):
        log_path=Path('.agent-runtime')/(name+'-'+phase+'.log');assert not log_path.exists();maps={}
        with log_path.open('w') as log:
            child=subprocess.Popen(command,stdout=log,stderr=subprocess.STDOUT,env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1'))
            record('running_'+phase,case=name,child_pid=child.pid,command=command,log=str(log_path))
            while child.poll() is None:
                if bind:
                    for proc in Path('/proc').glob('[0-9]*'):
                        try:
                            args=proc.joinpath('cmdline').read_bytes().decode().split('\0')
                            if args[0]!=str(app) or 'Outputs/file_base=build/reference-model/wilson-landis/orientation/'+name not in args:continue
                            s=proc.joinpath('stat').read_text().split(') ',1)[1].split()
                            paths={l.split()[-1] for l in proc.joinpath('maps').read_text().splitlines() if 'libfour_phase_fracture-opt.so' in l}
                            if paths:
                                assert paths=={str(library)};maps[proc.name]={'birth':s[19],'state':s[0],'libraries':{p:sha(p) for p in paths}}
                                (Path('.agent-runtime')/(name+'-actual-loader.json')).write_text(json.dumps(maps,indent=2)+'\n')
                        except (FileNotFoundError,PermissionError,ProcessLookupError):pass
                time.sleep(.2)
        verify()
        if child.returncode or (bind and len(maps)!=1):
            record('terminal_'+phase+'_gate_failure',case=name,exit_code=child.returncode,captured_mappings=len(maps));return False
        return True
    scripts=folder/'validation/reference_model/wilson_landis'
    for case in plan['cases']:
        name=case['name']
        if case.get('qualified_preflight'):
            audit_case(case);completed.append(case['source_case']);continue
        assert not (E/(name+'.json')).exists()
        while True:
            active=[]
            for proc in Path('/proc').glob('[0-9]*'):
                try:
                    args=proc.joinpath('cmdline').read_bytes().decode().split('\0');s=proc.joinpath('stat').read_text().split(') ',1)[1].split()
                    if args[0].endswith('/four_phase_fracture-opt') and s[0] not in ['Z','T']:active.append({'pid':proc.name,'birth':s[19]})
                except (FileNotFoundError,PermissionError,ProcessLookupError):pass
            if len(active)+1<=16:break
            record('verified_wait_for_one_worker',actual_app_workers=active,case=name);time.sleep(10)
        command=['.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh','run','--','python3',str(scripts/'orientation.py'),
            '--name',name,'--p',str(case['p']),'--q',str(case['q']),'--opening',str(case['opening']),
            '--spacing','.25','--half-width','4','--repeat',str(case['repeat']),'--printed-trace',
            '--pressure-gradient',str(plan['gradient']),'--app',str(app)]
        if not execute(command,name,'flow',True):return
        if not execute(['python3',str(scripts/'verify_orientation_batched.py'),name,'--evidence-name',name+'-batched-mass-work'],name,'mass-work'):return
        if not execute(['python3',str(scripts/'measure_orientation_opening.py'),name,'--name',name+'-geometry'],name,'geometry'):return
        audit_case(case);completed.append(case['source_case'])
    record('completed_14_normalized_tail_cases',scope=plan['scope'])


if __name__=='__main__':
    try:main()
    except Exception as error:
        p=Path('.agent-runtime/orientation-binary-tail-v1-study-state.json')
        if p.exists():
            d=json.loads(p.read_text());d.update(status='terminal_integrity_gate_failure',error=repr(error))
            p.write_text(json.dumps(d,indent=2)+'\n')
        raise
