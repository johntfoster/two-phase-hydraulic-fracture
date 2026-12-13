"""Weighted EG point traces: MPI, detector, conservation and numbering tests."""
from pathlib import Path
import hashlib
import json
import os
import subprocess

import numpy as np
from netCDF4 import Dataset,chartostring
from verify_point_mass_source import generate,audit


def fields(base):
    with Dataset(base.with_suffix('.e')) as mesh:
        nn=list(chartostring(mesh['name_nod_var'][:]));en=list(chartostring(mesh['name_elem_var'][:]))
        xy=np.array([mesh['coordx'][:],mesh['coordy'][:]]).T
        conn=np.asarray(mesh['connect1'][:])-1;centers=xy[conn[:,:4]].mean(axis=1)
        c=np.asarray(mesh[f'vals_nod_var{nn.index("c")+1}'][-1])
        cell=np.asarray(mesh[f'vals_elem_var{en.index("cell")+1}eb1'][-1])
    return dict(c={tuple(np.round(x,10)):v for x,v in zip(xy,c)},
                cell={tuple(np.round(x,10)):v for x,v in zip(centers,cell)})


def main():
    runtime=Path('.agent-runtime/reference-model/arithmetic-point-source')
    output=Path('build/reference-model/arithmetic-point-source')
    runtime.mkdir(parents=True,exist_ok=True);output.mkdir(parents=True,exist_ok=True)
    app=Path('moose_app/four_phase_fracture-opt').resolve()
    library=app.parent/'lib/libfour_phase_fracture-opt.so.0'
    before=hashlib.sha256(library.read_bytes()).hexdigest();records=[];numbering={}
    for trace in ['arithmetic','legacy_single_owner']:
        for ranks in [1,2]:
            for name,point,include,reverse in [('interior',[.2,.3,0],True,False),
                ('face',[.5,.3,0],True,False),('vertex',[.5,.5,0],True,False),
                ('omitted_source',[.5,.5,0],False,False),('reversed_vertex',[.5,.5,0],True,True)]:
                label=f'{trace}-{name}-mpi{ranks}';path=runtime/(label+'.i');base=output/label
                generate(path,point,include,trace,reverse)
                command=[str(app),'--n-threads=1','-i',str(path),'Outputs/file_base='+str(base)]
                env=dict(os.environ)
                if ranks>1:
                    command=['mpiexec','--bind-to','none','-n',str(ranks),'env','LD_PRELOAD='+str(library)]+command
                    env.pop('LD_PRELOAD',None)
                else:env['LD_PRELOAD']=str(library)
                log=runtime/(label+'.log')
                with log.open('w') as stream:
                    subprocess.run(command,env=env,
                        stdout=stream,stderr=subprocess.STDOUT,check=True)
                record=dict(trace_form=trace,case=name,mpi_ranks=ranks,
                    input_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                    log_sha256=hashlib.sha256(log.read_bytes()).hexdigest(),**audit(base,point,include,trace))
                records.append(record);print(record,flush=True)
                if name in ['vertex','reversed_vertex']:
                    numbering[trace,ranks,name]=fields(base)
    comparisons=[]
    for trace in ['arithmetic','legacy_single_owner']:
        for ranks in [1,2]:
            original=numbering[trace,ranks,'vertex'];reversed_=numbering[trace,ranks,'reversed_vertex']
            defect=max(abs(original[field][x]-reversed_[field][x])
                for field in original for x in original[field])
            if trace=='arithmetic':assert defect<1e-11,defect
            else:assert defect>.1,defect
            comparisons.append(dict(trace_form=trace,mpi_ranks=ranks,maximum_field_numbering_defect=float(defect)))
    for ranks in [1,2]:
        original=numbering['arithmetic',1,'vertex'];other=numbering['arithmetic',ranks,'vertex']
        assert max(abs(original[f][x]-other[f][x]) for f in original for x in original[f])<1e-11
    assert before==hashlib.sha256(library.read_bytes()).hexdigest()
    Path('validation/evidence/reference-model/arithmetic-point-mass-source.json').write_text(json.dumps({
        'scope':'Arithmetic and preserved legacy point traces; full cell inventories and independently reconstructed entropy source on one/two MPI ranks; reversed element placement changes numbering at fixed geometry',
        'cases':records,'numbering_tests':comparisons,'library_sha256':before,
        'driver_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'helper_sha256':hashlib.sha256(Path('validation/reference_model/verify_point_mass_source.py').read_bytes()).hexdigest()},indent=2)+'\n')


if __name__=='__main__':main()
