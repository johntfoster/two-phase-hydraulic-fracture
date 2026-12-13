"""Three-dimensional shared-vertex point loads and entropy-source reconstruction."""
from pathlib import Path
import hashlib
import itertools
import json
import os
import subprocess

import numpy as np
from netCDF4 import Dataset,chartostring
from verify_point_mass_source import generate


def main():
    runtime=Path('.agent-runtime/reference-model/point-source-3d')
    output=Path('build/reference-model/point-source-3d')
    runtime.mkdir(parents=True,exist_ok=True);output.mkdir(parents=True,exist_ok=True)
    app=Path('moose_app/four_phase_fracture-opt').resolve();library=app.parent/'lib/libfour_phase_fracture-opt.so.0'
    before=hashlib.sha256(library.read_bytes()).hexdigest();records=[]
    signs=np.array([[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]])
    nodes,weights=np.polynomial.legendre.leggauss(3)
    shapes=[];quadrature=[]
    for i,j,k in itertools.product(range(3),repeat=3):
        shapes.append(np.prod(1+signs*np.array([nodes[i],nodes[j],nodes[k]]),axis=1)/8)
        quadrature.append(weights[i]*weights[j]*weights[k]/8)
    shapes=np.array(shapes);quadrature=np.array(quadrature)
    for trace in ['arithmetic','legacy_single_owner']:
        for ranks in [1,2]:
            label=f'{trace}-mpi{ranks}';path=runtime/(label+'.i');base=output/label
            generate(path,[.5,.5,.5],True,trace)
            text=path.read_text().replace('  dim = 2','  dim = 3').replace('  ny = 2','  ny = 2\n  nz = 2').replace('elem_type = QUAD9','elem_type = HEX27');path.write_text(text)
            command=[str(app),'--n-threads=1','-i',str(path),'Outputs/file_base='+str(base)];env=dict(os.environ)
            if ranks>1:
                command=['mpiexec','--bind-to','none','-n',str(ranks),'env','LD_PRELOAD='+str(library)]+command
                env.pop('LD_PRELOAD',None)
            else:env['LD_PRELOAD']=str(library)
            log=runtime/(label+'.log')
            with log.open('w') as stream:subprocess.run(command,stdout=stream,stderr=subprocess.STDOUT,env=env,check=True)
            with Dataset(base.with_suffix('.e')) as mesh:
                nn=list(chartostring(mesh['name_nod_var'][:]));en=list(chartostring(mesh['name_elem_var'][:]))
                conn=np.asarray(mesh['connect1'][:])-1;ids=np.asarray(mesh['elem_num_map'][:])-1
                c=np.asarray(mesh[f'vals_nod_var{nn.index("c")+1}'][:])[:,conn]
                cell=np.asarray(mesh[f'vals_elem_var{en.index("cell")+1}eb1'][:])
                measured=np.asarray(mesh[f'vals_elem_var{en.index("R")+1}eb1'][:]);times=np.asarray(mesh['time_whole'][:])
            assert len(conn)==8
            mass=np.einsum('qj,tej->teq',shapes,c[:,:,:8])+cell[:,:,None]
            mean=mass@quadrature;Q=np.full(8,.25) if trace=='arithmetic' else np.zeros(8)
            if trace!='arithmetic':Q[np.argmin(ids)]=2.
            rates=np.zeros_like(mass);rates[1:]=np.diff(mass,axis=0)/np.diff(times)[:,None,None]
            expected=(abs(rates-Q[None,:,None]/.125)*(.5/(.25*.75+1e-4)))@quadrature
            np.testing.assert_allclose(measured,expected,rtol=2e-11,atol=4e-11)
            inventory=float(np.max(abs(mean.sum(axis=1)*.125-1-2*times)))
            local=float(np.max(abs(np.diff(mean,axis=0)*.125/np.diff(times)[:,None]-Q)))
            assert inventory<2e-12 and local<2e-11
            records.append({'trace_form':trace,'mpi_ranks':ranks,'containing_elements':8,
                'maximum_global_inventory_defect':inventory,'maximum_cell_mass_rate_defect':local,
                'maximum_sensor_reconstruction_defect':float(np.max(abs(measured-expected))),
                'input_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'log_sha256':hashlib.sha256(log.read_bytes()).hexdigest()})
            print(records[-1],flush=True)
    assert before==hashlib.sha256(library.read_bytes()).hexdigest()
    Path('validation/evidence/reference-model/point-source-3d.json').write_text(json.dumps({
        'scope':'Three-dimensional numerical EG storage/source fixture at an eight-cell vertex; not a coupled fracture simulation',
        'cases':records,'library_sha256':before,'driver_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()},indent=2)+'\n')


if __name__=='__main__':main()
