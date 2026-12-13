"""Same-field on/off reference-face initialization control on a thin QUAD9 mesh.

The old equilibrium supplies prescribed test fields, not verification of a new
library's physical history. Both controls initialize fresh phase inventories.
The material damage/porosity guards and physical coefficients are unchanged.
"""
from pathlib import Path
import argparse,csv,hashlib,json,os,subprocess,time


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--name',required=True)
    parser.add_argument('--app',default='.agent-runtime/conforming-reference-face-cohort-r1/moose_app/four_phase_fracture-opt');args=parser.parse_args()
    E=Path('validation/evidence/reference-model');summary=E/(args.name+'.json');assert not summary.exists()
    old_case='one-solid-prepared-intrinsic-water-nested-target8-exact-seed-six-step-r1'
    old_receipt=E/(old_case+'.json');old=json.loads(old_receipt.read_text());source=Path('.agent-runtime/reference-model')/old_case/'flow.i'
    assert old['exit_code']!=0 and old['input_sha256']==sha(source)
    fixture_case=old['parameters']['prepared_from'];fixture_receipt=E/(fixture_case+'.json');fixture=Path('build/reference-model')/(fixture_case+'.e')
    assert json.loads(fixture_receipt.read_text())['bindings'][str(fixture)]==sha(fixture)
    app=Path(args.app).resolve();library=(app.parent/'lib/libfour_phase_fracture-opt.so.0').resolve();library_hash=sha(library)
    environment=dict(os.environ,OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1');environment.pop('LD_PRELOAD',None)
    records=[];paths=[Path(__file__),old_receipt,source,fixture_receipt,fixture,app,library]
    for enabled in [False,True]:
        case=args.name+('-on' if enabled else '-off');receipt=E/(case+'.json');assert not receipt.exists()
        runtime=Path('.agent-runtime/reference-model')/case;runtime.mkdir(exist_ok=False)
        text=source.read_text();assert text.count('  type = FractureProblem\n')==1
        text=text.replace('  type = FractureProblem\n','  type = FractureProblem\n  project_conforming_reference_faces = '+str(enabled).lower()+'\n')
        assert text.count('  end_time = 0.06\n')==1;text=text.replace('  end_time = 0.06\n','  end_time = 0.01\n')
        deck=runtime/'flow.i';deck.write_text(text);base=Path('build/reference-model')/case;log=runtime/'flow.log';observed={}
        with log.open('w') as f:
            child=subprocess.Popen([str(app),'--n-threads=1','-i',str(deck),'Outputs/file_base='+str(base)],stdout=f,stderr=subprocess.STDOUT,env=environment)
            (runtime/'handle.json').write_text(json.dumps(dict(pid=child.pid),indent=2)+'\n')
            while child.poll() is None:
                proc=Path('/proc')/str(child.pid)
                try:
                    mapped={str(Path(v.split()[-1]).resolve()) for v in (proc/'maps').read_text().splitlines() if 'libfour_phase_fracture-opt.so' in v}
                    if mapped and not observed:
                        stat=(proc/'stat').read_text().rsplit(')',1)[1].split()
                        observed=dict(pid=child.pid,birth_ticks=int(stat[19]),libraries={p:sha(p) for p in mapped})
                except (FileNotFoundError,ProcessLookupError):pass
                time.sleep(.05)
        rows=list(csv.DictReader(base.with_suffix('.csv').open())) if base.with_suffix('.csv').exists() else []
        parameters=dict(old['parameters'],name=case,end=.01,app=str(app),stage='initialization_control',reference_face_projection=enabled,
                        fixed_fields_are_test_fixture_not_newlibrary_equilibrium=True)
        bound=[*paths,deck,log]+[base.with_suffix(s) for s in ['.e','.csv'] if base.with_suffix(s).exists()]
        result=dict(scope=__doc__,parameters=parameters,exit_code=child.returncode,history=rows,observed_process=observed,
            library_sha256=library_hash,library_unchanged=sha(library)==library_hash,input_sha256=sha(deck),bindings={str(p):sha(p) for p in bound})
        receipt.write_text(json.dumps(result,indent=2)+'\n')
        loaded=bool(observed) and set(observed['libraries'].values())=={library_hash}
        failure_cause='admissible damage/saturation' in log.read_text() and 'd-1=' in log.read_text()
        records.append(dict(case=case,enabled=enabled,exit_code=child.returncode,states=len(rows),actual_library_verified=loaded,damage_domain_failure=failure_cause))
        paths.append(receipt);print(case,child.returncode,len(rows),flush=True)
    passed=all(r['actual_library_verified'] for r in records) and records[0]['exit_code']!=0 and records[0]['damage_domain_failure'] and records[1]['exit_code']==0 and records[1]['states']>=2
    summary.write_text(json.dumps(dict(scope=__doc__,passed=passed,records=records,constitutive_guard_changed=False,
        physical_viscosity_or_propagation_verified=False,bindings={str(p):sha(p) for p in paths}),indent=2)+'\n')
    print(summary,passed);assert passed,'Preserve the failed ablation; do not loosen state guards.'


if __name__=='__main__':main()
