"""Two-rank replay of the independently verified circular boundary fixture."""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import os
import re
import subprocess
import time

import numpy as np
from netCDF4 import Dataset, chartostring


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def workers():
    records=[]
    for p in Path('/proc').iterdir():
        if not p.name.isdigit():continue
        try:
            args=(p/'cmdline').read_bytes().split(b'\0');stat=(p/'stat').read_text().split(') ',1)[1].split()
        except (FileNotFoundError,PermissionError,ProcessLookupError):continue
        if args and args[0].endswith(b'/four_phase_fracture-opt') and b'four-phase-compressible-fracture' in args[0] and stat[0]!='Z':
            records.append(dict(pid=int(p.name),birth=stat[19],state=stat[0],args=[a.decode() for a in args if a]))
    return records


def fields(base):
    with Dataset(str(base)+'.e') as e:
        xy=np.array([e['coordx'][:],e['coordy'][:]]).T;names=list(chartostring(e['name_nod_var'][:]))
        values=np.array([e[f'vals_nod_var{names.index(v)+1}'][-1] for v in ['ux','uy']]).T
    order=np.lexsort((xy[:,1],xy[:,0]))
    with Path(str(base)+'.csv').open() as f:row=list(csv.DictReader(f))[-1]
    return xy[order],values[order],np.array([float(row['modal_'+str(i)]) for i in range(9)])


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--name',default='circular-boundary-mpi2-r1')
    parser.add_argument('--serial-receipt',default='validation/evidence/reference-model/circular-boundary-discrete-r2.json')
    args=parser.parse_args()
    evidence=Path('validation/evidence/reference-model')/(args.name+'.json')
    state_path=Path('.agent-runtime')/(args.name+'-state.json')
    log_path=Path('.agent-runtime')/(args.name+'.log')
    assert not evidence.exists() and not state_path.exists() and not log_path.exists()
    serial_path=Path(args.serial_receipt)
    serial=json.loads(serial_path.read_text());case=next(c for c in serial['cases'] if c['case']=='n4-m4')
    assert all(sha(p)==h for p,h in case['bindings'].items())
    app=Path(serial['app']);library=Path(serial['library']);assert sha(library)==serial['library_sha256']
    deck=next(Path(p) for p in case['bindings'] if p.endswith('.i'))
    old_base=next(Path(p).with_suffix('') for p in case['bindings'] if p.endswith('.e'))
    base=Path('build/reference-model/wilson-landis')/args.name
    assert not base.with_suffix('.e').exists()
    while True:
        active=workers();reserved=0
        fine=Path('.agent-runtime/kgd-printed-viscosity-R40-h0p2-L7-recovered-fields-storagewide-t0p001-state.json')
        d=json.loads(fine.read_text());controller=Path('/proc')/str(d['pid'])
        if controller.exists() and d['status']=='verified_wait_for_four_workers':reserved=5
        if len(active)+2+reserved<=16:break
        state_path.write_text(json.dumps(dict(status='verified_wait_for_two_workers',pid=os.getpid(),
            active_app_workers=active,reserved_for_existing_fine_restart=reserved,required=2),indent=2)+'\n')
        time.sleep(10)
    command=['mpiexec','-n','2','env','LD_PRELOAD='+str(library),str(app),'--n-threads=1','-i',str(deck),'Outputs/file_base='+str(base)]
    state_path.write_text(json.dumps(dict(status='launching_mpi_fixture',pid=os.getpid(),command=command),indent=2)+'\n')
    observed={}
    env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1');env.pop('LD_PRELOAD',None)
    with log_path.open('w') as log:
        child=subprocess.Popen(command,env=env,stdout=log,stderr=subprocess.STDOUT)
        while child.poll() is None:
            if len(observed)<2:
                for rank in workers():
                    if str(base) not in ' '.join(rank['args']):continue
                    try:lines=Path(f"/proc/{rank['pid']}/maps").read_text().splitlines()
                    except FileNotFoundError:continue
                    libraries={str(Path(l.split()[-1]).resolve()) for l in lines if 'libfour_phase_fracture-opt.so' in l}
                    if libraries:
                        assert libraries=={str(library)},libraries
                        rank['actual_libraries']={p:sha(p) for p in libraries};observed[str(rank['pid'])]=rank
            time.sleep(.1)
    assert child.returncode==0,(child.returncode,log_path);assert len(observed)==2,observed
    x,u,q=fields(base);xs,us,qs=fields(old_base)
    np.testing.assert_allclose(x,xs,rtol=0,atol=1e-12)
    defect=float(max(np.max(abs(u-us)),np.max(abs(q-qs))))
    assert defect<2e-10,defect
    ratios=[float(v) for v in re.findall(r'\|\|J - Jfd\|\|_F/\|\|J\|\|_F\s*=\s*([0-9.eE+-]+)',log_path.read_text())]
    assert ratios and max(ratios)<2e-6,ratios
    assert sha(library)==serial['library_sha256']
    evidence.write_text(json.dumps(dict(scope='Two-rank boundary-only replay of the independently assembled algebraic fixture; not a physical solid/flow/fracture result.',
        serial_receipt=str(serial_path),serial_receipt_sha256=sha(serial_path),command=command,exit_code=child.returncode,
        actual_rank_bindings=observed,library_sha256=serial['library_sha256'],maximum_serial_mpi_field_difference=defect,
        jacobian_frobenius_defects=ratios,driver_sha256=sha(__file__),
        bindings={str(p):sha(p) for p in [deck,log_path,base.with_suffix('.csv'),base.with_suffix('.e')]}),indent=2)+'\n')
    state_path.write_text(json.dumps(dict(status='completed_mpi_boundary_gate',pid=os.getpid(),evidence=str(evidence),evidence_sha256=sha(evidence)),indent=2)+'\n')
    print(evidence,defect,flush=True)


if __name__=='__main__':main()
