"""Replay an immutable evolving-damage gas/water fixture with lazy elasticity."""
from pathlib import Path
import csv
import hashlib
import json
import os
import subprocess
import time
import numpy as np
from netCDF4 import Dataset,chartostring
from model import Data
from verify_configured_finite_well_transport import audit


def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    E=Path('validation/evidence/reference-model');source='transient-growing-solid-reduction-r2-gas-water-AB'
    name='active-property-transient-gas-water-r1';old_path=E/(source+'.json');old=json.loads(old_path.read_text())
    inputfile=Path('.agent-runtime/reference-model')/(source+'.i');assert digest(inputfile)==old['input_sha256'] and old['exit_code']==0
    app=Path('moose_app/four_phase_fracture-opt').resolve();library=(app.parent/'lib/libfour_phase_fracture-opt.so.0').resolve()
    library_sha=digest(library);old_fields=Path('build/reference-model')/(source+'.e');source_sha=digest(old_fields)
    base=Path('build/reference-model')/name;receipt=E/(name+'.json');assert not receipt.exists()
    env=dict(os.environ,LD_PRELOAD=str(library),OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
    command=[str(app),'--n-threads=1','-i',str(inputfile),'Outputs/file_base='+str(base)]
    maps={};log=Path('.agent-runtime')/(name+'.log')
    with log.open('x') as stream:
        child=subprocess.Popen(command,stdout=stream,stderr=subprocess.STDOUT,env=env)
        while child.poll() is None:
            proc=Path('/proc',str(child.pid))
            try:
                cmd=proc.joinpath('cmdline').read_bytes().decode().split('\0')
                if cmd[0]==str(app):
                    files={str(Path(row.split()[-1]).resolve()) for row in proc.joinpath('maps').read_text().splitlines() if 'libfour_phase_fracture-opt.so' in row}
                    if files:maps.setdefault(str(child.pid),{}).update({f:digest(f) for f in files})
            except OSError:pass
            time.sleep(.1)
    result=dict(scope='Identical immutable input; same finite theory with active-property optimization',parameters=old['parameters'],exit_code=child.returncode,
        history=list(csv.DictReader(base.with_suffix('.csv').open())) if base.with_suffix('.csv').exists() else [],
        library_sha256=library_sha,library_unchanged_during_run=digest(library)==library_sha,input_sha256=digest(inputfile),actual_loader=maps)
    with receipt.open('x') as stream:stream.write(json.dumps(result,indent=2)+'\n')
    assert child.returncode==0 and len(maps)==1 and all(set(m)=={str(library)} for m in maps.values())
    assert all(h==library_sha for m in maps.values() for h in m.values())
    assert digest(old_fields)==source_sha and digest(inputfile)==old['input_sha256']
    differences={}
    with Dataset(old_fields) as a,Dataset(base.with_suffix('.e')) as b:
        assert np.array_equal(a['time_whole'][:],b['time_whole'][:]) and np.array_equal(a['connect1'][:],b['connect1'][:])
        for kind,suffix in [('nod',''),('elem','eb1'),('glo','')]:
            na,nb=[list(chartostring(f[f'name_{kind}_var'][:])) for f in [a,b]];assert na==nb
            if kind=='glo':fields={'globals':(np.asarray(a['vals_glo_var'][:]),np.asarray(b['vals_glo_var'][:]))}
            else:fields={n:(np.asarray(a[f'vals_{kind}_var{i+1}{suffix}'][:]),np.asarray(b[f'vals_{kind}_var{i+1}{suffix}'][:])) for i,n in enumerate(na)}
            for n,(x,y) in fields.items():
                delta=float(np.max(abs(x-y)));scale=max(float(np.max(abs(x))),float(np.max(abs(y))))
                assert delta<1e-11+1e-8*scale,(kind,n,delta,scale)
                differences[kind+':'+n]=delta
    data=Data(G=np.array([.3,.3]),K=np.array([.6,.6]),Ks=np.array([3.,3.]),phi0=np.array([.4,.4]),rho0=np.ones(4),fluid_bulk=np.array([1.,5.]),Gc=np.array([.000025,.000025]),ell=np.array([.5,.5]),shape=np.array([1.01,1.01]),capillary_offset=0,capillary_curvature=.02)
    ledger=audit(name,data)
    target=E/'active-property-transient-gas-water-comparison-r1.json';assert not target.exists()
    files=[Path(__file__),old_path,inputfile,old_fields,base.with_suffix('.e'),receipt,log,Path('validation/reference_model/verify_configured_finite_well_transport.py')]
    target.write_text(json.dumps(dict(scope='Same-input evolving-damage two-solid/two-fluid replay, full saved-field comparison and actual-material independent phase/cell ledgers; no source-figure convergence claim',maximum_saved_field_difference=max(differences.values()),differences=differences,ledger=ledger,bindings={str(p):digest(p) for p in files}),indent=2)+'\n')
    print(max(differences.values()),ledger['maximum_element_phase_mass_rate_defects'])


if __name__=='__main__':main()
