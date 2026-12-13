"""Coupled growing-damage equivalence of one solid and two calibrated equal solids.

The reference-volume moduli and reference fractions add. Intrinsic solid
modulus, toughness, length, density and degradation shape remain identical.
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
from netCDF4 import Dataset,chartostring
from fracture_injection import generate
from model import Data,evaluate
from verify_fracture_transport import shapes
from verify_configured_finite_well_transport import audit


def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    E=Path('validation/evidence/reference-model')
    target=E/'transient-growing-damage-solid-reduction-r2.json';assert not target.exists()
    cohort=Path('.agent-runtime/entropy-restart-cohort')
    app=(cohort/'moose_app/four_phase_fracture-opt').resolve()
    library=app.parent/'lib/libfour_phase_fracture-opt.so.0'
    before=digest(library);assert before=='9e02c91a7ef6b58d54ad990141b363f37bd6f8049a18937ad7f1ce1b39a4e8a1'
    source_files=[Path(__file__),Path('validation/reference_model')/'fracture_injection.py',
        Path('validation/reference_model')/'input_file.py',Path('validation/reference_model')/'model.py',
        Path('validation/reference_model')/'verify_fracture_transport.py',
        Path('validation/reference_model')/'verify_configured_finite_well_transport.py']
    bindings={str(f):digest(f) for f in source_files}
    cases=[];pairs=[]
    for gas in [0.,.1]:
        pair=[]
        for split in [True,False]:
            name='transient-growing-solid-reduction-r2-'+('gas-water' if gas else 'water')+('-AB' if split else '-A')
            path=Path('.agent-runtime/reference-model')/(name+'.i')
            base=Path('build/reference-model')/name;receipt=E/(name+'.json')
            assert not path.exists() and not receipt.exists()
            p=dict(cells=4,gas=gas,matched=False,dt=.005,end=.03,rate=1.,freeze=False,water_bulk=5.,
                gas_source_fraction=.1 if gas else 0.,capillary_curvature=.02,condensed=True,
                limited_newton=False,well_half_width=1.5,point_trace='arithmetic',source_start_time=.005)
            generate(path,**p)
            text=path.read_text();assert text.count("toughness = '.0025 .0025'")==1
            path.write_text(text.replace("toughness = '.0025 .0025'","toughness = '.000025 .000025'"))
            if not split:
                text=path.read_text()
                for old,new in [("G = '.3 .3'","G = '.6 0'"),("K = '.6 .6'","K = '1.2 0'"),
                                ("reference_fraction = '.4 .4'","reference_fraction = '.8 0'")]:
                    assert text.count(old)==1;text=text.replace(old,new)
                path.write_text(text)
            parameters=dict(p,solid_toughness=.000025,condense_solid_velocity=p['condensed'],solid_reduction='equivalent AB' if split else 'single A')
            # A bounded sixteen-cell serial verification may overlap the long
            # studies. No existing simulation is stopped or relinked.
            active=[]
            for proc in Path('/proc').glob('[0-9]*'):
                try:
                    cmd=proc.joinpath('cmdline').read_bytes().decode().split('\0')
                    if cmd[0].endswith('/four_phase_fracture-opt') and proc.joinpath('stat').read_text().split(') ',1)[1].split()[0]!='Z':active.append(int(proc.name))
                except (OSError,UnicodeError):pass
            assert len(active)<=17
            available=int(next(line.split()[1] for line in Path('/proc/meminfo').read_text().splitlines() if line.startswith('MemAvailable:')))
            assert available>4*1024*1024
            env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
            env.pop('LD_PRELOAD',None)
            command=['.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh','run','--',
                'env','LD_PRELOAD='+str(library),str(app),'--n-threads=1','-i',str(path),'Outputs/file_base='+str(base)]
            maps={};log=path.with_suffix('.log');start=time.monotonic()
            with log.open('x') as stream:
                child=subprocess.Popen(command,stdout=stream,stderr=subprocess.STDOUT,env=env)
                while child.poll() is None:
                    for proc in Path('/proc').glob('[0-9]*'):
                        try:
                            cmd=proc.joinpath('cmdline').read_bytes().decode().split('\0')
                            if cmd[0]!=str(app) or command[-1] not in cmd:continue
                            loaded={s.split()[-1] for s in proc.joinpath('maps').read_text().splitlines() if 'libfour_phase_fracture-opt.so' in s}
                            if loaded:
                                assert loaded=={str(library)};maps[proc.name]={f:digest(f) for f in loaded}
                        except (OSError,UnicodeError):pass
                    time.sleep(.1)
            rows=list(csv.DictReader(base.with_suffix('.csv').open())) if base.with_suffix('.csv').exists() else []
            result=dict(scope='Bounded sixteen-cell coupled equivalent-solid reduction; same intrinsic flow, parent EG/EV and Q2 displacement',
                parameters=parameters,exit_code=child.returncode,history=rows,input_sha256=digest(path),library_sha256=before,
                library_unchanged_during_run=digest(library)==before,actual_loader=maps,elapsed_seconds=time.monotonic()-start,
                preexisting_app_workers=active,temporary_serial_worker_limit=18,resource_note='One short sixteen-cell serial regression alongside existing studies; no existing app stopped or library changed')
            with receipt.open('x') as stream:stream.write(json.dumps(result,indent=2)+'\n')
            assert child.returncode==0 and len(maps)==1 and result['library_unchanged_during_run'],str(log)
            assert abs(float(rows[-1]['time'])-.03)<1e-13
            data=Data(G=np.array([.3,.3]) if split else np.array([.6,0.]),
                K=np.array([.6,.6]) if split else np.array([1.2,0.]),Ks=np.array([3.,3.]),
                phi0=np.array([.4,.4]) if split else np.array([.8,0.]),rho0=np.ones(4),
                fluid_bulk=np.array([1.,5.]),Gc=np.array([.000025,.000025]),ell=np.array([.5,.5]),
                shape=np.array([1.01,1.01]),capillary_offset=0.,capillary_curvature=.02)
            ledger=audit(name,data)
            with Dataset(base.with_suffix('.e')) as f:
                nn,en,gn=[list(chartostring(f[k][:])) for k in ['name_nod_var','name_elem_var','name_glo_var']]
                conn=np.asarray(f['connect1'][:])-1;xy=np.array([f['coordx'][:],f['coordy'][:]]).T[conn]
                times=np.asarray(f['time_whole'][:])
                nod={n:np.asarray(f[f'vals_nod_var{nn.index(n)+1}'][:])[:,conn] for n in nn}
                elem={n:np.asarray(f[f'vals_elem_var{en.index(n)+1}eb1'][:]) for n in en}
                globals_=np.asarray(f['vals_glo_var'][:])
            nodes,weights=np.polynomial.legendre.leggauss(3);minimum=1.;inventory_defect=0.;minJ=1.;reference_energy=[]
            for t in range(len(times)):
                masses=np.zeros((len(conn),2));energy=0.
                for e in range(len(conn)):
                    for x,wx in zip(nodes,weights):
                        for y,wy in zip(nodes,weights):
                            _,G,L,B=shapes(x,y,2.);reference=xy[e].T@G
                            inverse=np.linalg.inv(reference);G=G@inverse;B=B@inverse
                            F=np.eye(3);F[:2,:2]+=np.stack([nod['ux'][t,e],nod['uy'][t,e]])@G
                            gradient=np.r_[nod['d'][t,e,:4]@B,0.]
                            pressure=L@nod['pw'][t,e,:4]+elem['pressure_cell'][t,e]
                            saturation=L@nod['sg'][t,e,:4]+(elem['saturation_cell'][t,e] if gas else 0.)
                            state=evaluate(F,L@nod['d'][t,e,:4],gradient,pressure,saturation,data)
                            J=np.linalg.det(F);minJ=min(minJ,float(J));minimum=min(minimum,float(state['fractions'].sum()))
                            weight=wx*wy/4;masses[e]+=weight*state['masses'];energy+=weight*np.linalg.det(reference)*4*state['energy']
                for i,phase in enumerate(['gas','water']):
                    if phase=='gas' and not gas:continue
                    inventory_defect=max(inventory_defect,float(np.max(abs(masses[:,i]-elem[phase+'_mass_cell'][t]))))
                reference_energy.append(energy)
            assert inventory_defect<2e-10 and minimum>0 and minJ>0
            growth=float(np.max(nod['d'][-1]-nod['d'][0]))
            assert growth>1e-7, ('Damage did not evolve',name,growth)
            record=dict(maximum_damage_increase=growth,case=name,split_solids=split,gas=gas,ledger=ledger,actual_constituent_scalar_inventory_defect=inventory_defect,
                minimum_volume_pore_fraction=minimum,minimum_volume_J=minJ,independent_reference_energy=reference_energy)
            cases.append(record)
            pair.append(dict(nod=nod,elem=elem,globals=globals_,times=times,conn=conn,record=record))
            for file in [receipt,path,log,base.with_suffix('.e')]:bindings[str(file)]=digest(file)
            print(name,result['elapsed_seconds'],inventory_defect,flush=True)
        a,b=pair
        assert np.array_equal(a['conn'],b['conn']) and np.array_equal(a['times'],b['times'])
        assert a['nod'].keys()==b['nod'].keys() and a['elem'].keys()==b['elem'].keys()
        differences={}
        for kind in ['nod','elem']:
            for field in a[kind]:
                first,second=a[kind][field],b[kind][field]
                delta=float(np.max(abs(first-second)));scale=max(float(np.max(abs(first))),float(np.max(abs(second))))
                assert delta<2e-11+2e-7*scale,(gas,kind,field,delta,scale)
                differences[kind+':'+field]=dict(absolute=delta,relative_to_max=delta/max(scale,1e-300))
        energy_defect=float(np.max(abs(np.array(a['record']['independent_reference_energy'])-np.array(b['record']['independent_reference_energy']))))
        assert energy_defect<1e-10
        pairs.append(dict(gas=gas,field_differences=differences,scalar_reference_energy_defect=energy_defect))
    assert all(digest(p)==h for p,h in bindings.items())
    result=dict(scope='Coupled transient one-solid versus equivalent A/B reduction with water-only and gas/water families, intrinsic shear, capillarity, EG/EV and Q2 displacement; sixteen-cell growing-damage verification, not mesh convergence or published-figure agreement',
        library_sha256=before,cases=cases,pairs=pairs,bindings=bindings,
        algebra='Each equal solid uses half the reference fraction and half the reference-volume G,K; common intrinsic K_s,rho,Gc,length and degradation shape. The mineral equation scales uniformly, so aggregate energy, stress, pore volume and fluid masses are unchanged.')
    with target.open('x') as stream:stream.write(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':main()
