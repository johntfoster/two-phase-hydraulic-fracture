"""Compare requested properties and prescribed flows before/after lazy elasticity."""
from pathlib import Path
import csv
import hashlib
import json
import os
import resource
import subprocess
import sys
import time
import numpy as np
from netCDF4 import Dataset,chartostring

sys.path.insert(0,str(Path(__file__).resolve().parent/'wilson_landis'))
from orientation import generate
from verify_orientation_batched import audit
from input_file import block


def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    E=Path('validation/evidence/reference-model');target=E/'active-property-flow-comparison-r4.json';assert not target.exists()
    apps=[Path('.agent-runtime/entropy-restart-cohort/moose_app/four_phase_fracture-opt').resolve(),Path('moose_app/four_phase_fracture-opt').resolve()]
    hashes=[digest(p.parent/'lib/libfour_phase_fracture-opt.so.0') for p in apps]
    assert hashes[0]=='9e02c91a7ef6b58d54ad990141b363f37bd6f8049a18937ad7f1ce1b39a4e8a1' and hashes[0]!=hashes[1]
    bindings={str(Path(__file__)):digest(__file__)};records=[];deltas=[]
    for mask in ['none','energy','damage','component','tensor','full_flow']:
        pairs=[]
        for index,app in enumerate(apps):
            name=f'active-property-r4-{mask}-'+('old' if index==0 else 'new')
            runtime=Path('.agent-runtime/reference-model/wilson-landis/orientation')/(name+'.i')
            base=Path('build/reference-model/wilson-landis/orientation')/name
            assert not runtime.exists() and not (E/(name+'.json')).exists()
            full=mask=='full_flow'
            p=generate(runtime,p=2 if full else 1,q=1 if full else 0,opening=.01024,
                       spacing=.25,half_width=4 if full else 2,repeat=48 if full else 4,printed_trace=True)
            p['printed_trace']=True
            text=runtime.read_text()
            if mask in ['energy','damage','component']:
                property_={'energy':'fracture_reference_energy','damage':'fracture_damage_force','component':'fracture_P00'}[mask]
                text=text.replace('[Postprocessors]\n','[Postprocessors]\n'+block('requested',dict(type='ADElementAverageMaterialProperty',mat_prop=property_,execute_on="'INITIAL TIMESTEP_END'")),1)
            if mask=='tensor':
                text=text.replace('[AuxVariables]\n','[AuxVariables]\n'+block('requested_tensor',dict(family='MONOMIAL',order='CONSTANT')),1)
                text=text.replace('[AuxKernels]\n','[AuxKernels]\n'+block('requested_tensor',dict(type='ADMaterialRankTwoTensorAux',variable='requested_tensor',property='fracture_solid_pressure_piola',i=0,j=0,execute_on="'INITIAL TIMESTEP_END'")),1)
            runtime.write_text(text)
            library=(app.parent/'lib/libfour_phase_fracture-opt.so.0').resolve()
            env=dict(os.environ,LD_PRELOAD=str(library),OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
            command=[str(app),'--n-threads=1','-i',str(runtime),'Outputs/file_base='+str(base)]
            log=runtime.with_suffix('.log');maps={};cpu0=resource.getrusage(resource.RUSAGE_CHILDREN);start=time.monotonic()
            with log.open('x') as output:
                child=subprocess.Popen(command,stdout=output,stderr=subprocess.STDOUT,env=env)
                while child.poll() is None:
                    proc=Path('/proc',str(child.pid))
                    try:
                        cmd=proc.joinpath('cmdline').read_bytes().decode().split('\0')
                        if cmd[0]==str(app):
                            loaded={str(Path(row.split()[-1]).resolve()) for row in proc.joinpath('maps').read_text().splitlines() if 'libfour_phase_fracture-opt.so' in row}
                            if loaded:
                                maps.setdefault(str(child.pid),{}).update({f:digest(f) for f in loaded})
                    except OSError:pass
                    time.sleep(.1)
            elapsed=time.monotonic()-start;cpu1=resource.getrusage(resource.RUSAGE_CHILDREN)
            cpu=(cpu1.ru_utime+cpu1.ru_stime)-(cpu0.ru_utime+cpu0.ru_stime)
            rows=list(csv.DictReader(base.with_suffix('.csv').open())) if base.with_suffix('.csv').exists() else []
            result=dict(scope='Prescribed-flow old/new active-property comparison; no source-figure agreement or general speedup claim',
                parameters=p,exit_code=child.returncode,history=rows,library_sha256=hashes[index],
                library_unchanged_during_run=digest(library)==hashes[index],input_sha256=digest(runtime),mesh_sha256=digest(runtime.with_suffix('.msh')),
                actual_loader=maps,wall_seconds=elapsed,child_cpu_seconds=cpu)
            if rows:result['mean_reference_flow']=float(rows[-1]['flow'])/p['length']
            receipt=E/(name+'.json');receipt.write_text(json.dumps(result,indent=2)+'\n')
            assert child.returncode==0 and len(maps)==1 and result['library_unchanged_during_run'],str(log)
            assert all(set(m)=={str(library)} and all(h==hashes[index] for h in m.values()) for m in maps.values()),maps
            work=audit(name)
            with Dataset(base.with_suffix('.e')) as f:
                nn,en=list(chartostring(f['name_nod_var'][:])),list(chartostring(f['name_elem_var'][:]))
                fields={n:np.asarray(f[f'vals_nod_var{nn.index(n)+1}'][:]) for n in nn}
                fields.update({n:np.asarray(f[f'vals_elem_var{en.index(n)+1}eb1'][:]) for n in en})
            pairs.append((result,fields));records.append(dict(case=name,consumer=mask,run=result,audit=work))
            for f in [runtime,runtime.with_suffix('.msh'),log,base.with_suffix('.e'),receipt]:bindings[str(f)]=digest(f)
            print(name,elapsed,cpu,flush=True)
        a,b=pairs;assert a[1].keys()==b[1].keys()
        field_difference={n:float(np.max(abs(a[1][n]-b[1][n]))) for n in a[1]}
        assert max(field_difference.values())<1e-11,(mask,field_difference)
        global_difference={n:abs(float(a[0]['history'][-1][n])-float(b[0]['history'][-1][n])) for n in a[0]['history'][-1] if n!='time'}
        assert max(global_difference.values())<1e-11,(mask,global_difference)
        deltas.append(dict(consumer=mask,maximum_field_difference=max(field_difference.values()),maximum_global_difference=max(global_difference.values()),
            new_over_old_child_cpu=b[0]['child_cpu_seconds']/a[0]['child_cpu_seconds'],new_over_old_wall=b[0]['wall_seconds']/a[0]['wall_seconds']))
    for relative in ['moose_app/src/materials/ADReferenceDamageEnergy.C','moose_app/include/materials/ADReferenceDamageEnergy.h',
        'validation/reference_model/wilson_landis/orientation.py','validation/reference_model/wilson_landis/verify_orientation_batched.py']:
        bindings[relative]=digest(relative)
    target.write_text(json.dumps(dict(scope='Same-law active-property evaluation only; all requested fields and flow/mass/work checks. Timings are one pair per case on a loaded host, not a general performance guarantee.',libraries=hashes,records=records,comparisons=deltas,bindings=bindings),indent=2)+'\n')


if __name__=='__main__':main()
