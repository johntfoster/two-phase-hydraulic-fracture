"""Fresh two-phase EG/EV Buckley--Leverett flood on the current finite material.

Use explicit physical beta_s and direct P0 pressure jumps. At fixed intact
damage this is the same analytic reduction. Reuse the independent entropy,
coefficient and phase-ledger audits without changing their gates.
"""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from threading import Lock
import argparse
import hashlib
import json
import os
import subprocess
import time

from core_flood import deck
from verify_core_flood import audit, CoreFlood
from input_file import block


def current_deck(cells):
    text=deck(cells,1.,.2/cells,True,0)
    marker='    type = ADReferenceDamageEnergy\n';assert text.count(marker)==1
    text=text.replace(marker,marker+'    beta_s = 1e-14\n')
    start=text.index('[DGKernels]\n');end=text.index('\n[]\n',start)
    physical=text[start:end];count=0
    for phase in ['g','w']:
        token='    pressure = fracture_pressure_'+phase+'\n';count+=physical.count(token)
        physical=physical.replace(token,'    pressure = eg_pressure_enrichment\n')
    assert count==3
    text=text[:start]+physical+text[end:]
    start=text.index('[Materials]\n');end=text.index('\n[]\n',start)
    material=block('eg_pressure_enrichment',dict(type='ADParsedMaterial',property_name='eg_pressure_enrichment',
                                               coupled_variables='pressure_cell',expression='pressure_cell'))
    return text[:end]+'\n'+material+text[end:]


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--name',required=True)
    p.add_argument('--app',required=True);p.add_argument('--cells',nargs='+',type=int,default=[16,32,64]);a=p.parse_args()
    E=Path('validation/evidence/reference-model');out=E/(a.name+'.json');assert not out.exists()
    runtime=Path('.agent-runtime/reference-model')/a.name;runtime.mkdir(parents=True,exist_ok=False)
    app=Path(a.app).resolve();lib=(app.parent/'lib/libfour_phase_fracture-opt.so.0').resolve()
    sha=lambda path:hashlib.sha256(Path(path).read_bytes()).hexdigest();digest=sha(lib)
    reference=CoreFlood();lock=Lock();environment=dict(os.environ,OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1');environment.pop('LD_PRELOAD',None)
    def run(cells):
        label=a.name+'-'+str(cells);path=runtime/(label+'.i');base=Path('build/reference-model')/label;log=runtime/(label+'.log')
        assert not base.with_suffix('.e').exists();path.write_text(current_deck(cells));observed=None
        with log.open('w') as stream:
            child=subprocess.Popen([str(app),'--n-threads=1','-i',str(path),'Outputs/file_base='+str(base)],stdout=stream,stderr=subprocess.STDOUT,env=environment)
            (runtime/(label+'-handle.json')).write_text(json.dumps(dict(pid=child.pid,command=child.args),indent=2)+'\n')
            while child.poll() is None:
                if observed is None:
                    try:
                        proc=Path('/proc',str(child.pid));maps={str(Path(v.split()[-1]).resolve()) for v in (proc/'maps').read_text().splitlines() if 'libfour_phase_fracture-opt.so' in v}
                        if maps:observed=dict(pid=child.pid,birth_ticks=int((proc/'stat').read_text().rsplit(')',1)[1].split()[19]),libraries={s:sha(s) for s in maps})
                    except FileNotFoundError:pass
                time.sleep(.02)
        execution=dict(cells=cells,exit_code=child.returncode,observed_process=observed)
        (runtime/(label+'-execution.json')).write_text(json.dumps(execution,indent=2)+'\n')
        assert child.returncode==0 and observed and observed['libraries']=={str(lib):digest},str(log)
        with lock:
            result=audit(base,path,reference)
            assert 'shared_maximum' in result['coefficient_reconstruction_errors']
        result.update(execution)
        result['bindings']={str(s):sha(s) for s in [path,log,base.with_suffix('.e'),base.with_suffix('.csv'),runtime/(label+'-execution.json')]}
        print(cells,result['saturation_L1_at_half_time'],result['breakthrough_error'],flush=True)
        return result
    with ThreadPoolExecutor(max_workers=2) as pool:records=list(pool.map(run,a.cells))
    records.sort(key=lambda r:r['cells'])
    if len(records)>1:
        assert all(b['saturation_L1_at_half_time']<x['saturation_L1_at_half_time'] for x,b in zip(records,records[1:]))
        assert records[-1]['breakthrough_error']<records[0]['breakthrough_error']
    assert sha(lib)==digest
    paths=[Path(__file__),Path(__file__).with_name('verify_core_flood.py'),Path(__file__).with_name('core_flood.py'),Path(__file__).with_name('buckley_leverett.py'),Path(__file__).with_name('phase_entropy.py'),app,lib]
    out.write_text(json.dumps(dict(scope=__doc__,passed=True,explicit_beta_s=1e-14,K_s=1e14,fixed_damage=0,
                                   pressure_jump='direct shared P0 enrichment; zero capillary pressure',reference_breakthrough=reference.breakthrough,
                                   records=records,library_sha256=digest,bindings={str(s):sha(s) for s in paths}),indent=2)+'\n')
    print(out,True,flush=True)


if __name__=='__main__':main()
