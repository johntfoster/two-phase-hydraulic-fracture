"""Shared-vertex volume injection with nonuniform density and exact weak source work."""
from pathlib import Path
import csv
import hashlib
import json
import os
import re
import subprocess

import numpy as np
from netCDF4 import Dataset,chartostring
from input_file import block,section
from verify_volume_source import generate
from verify_fracture_transport import shapes


def main():
    runtime=Path('.agent-runtime/reference-model/arithmetic-volume-source')
    output=Path('build/reference-model/arithmetic-volume-source')
    runtime.mkdir(parents=True,exist_ok=True);output.mkdir(parents=True,exist_ok=True)
    app=Path('moose_app/four_phase_fracture-opt').resolve();library=app.parent/'lib/libfour_phase_fracture-opt.so.0'
    before=hashlib.sha256(library.read_bytes()).hexdigest();records=[]
    for trace in ['arithmetic','legacy_single_owner']:
        path=runtime/(trace+'.i');base=output/trace;generate(path,True,True)
        text=path.read_text().replace('  nx = 1','  nx = 2').replace('  ny = 1','  ny = 2')
        text=text.replace('    function = .1\n','    function = .01\n')
        text=text.replace('    type = ReferenceEGPointMassSource',
            '    type = ReferenceEGPointMassSource\n    point_trace = '+trace)
        text+=section('Functions',[block('initial_cell',{'type':'ParsedFunction','expression':"'.4*(x-.5)+.2*(y-.5)'"})])
        text+=section('ICs',[block('initial_cell',{'type':'FunctionIC','variable':'cell','function':'initial_cell'})])
        path.write_text(text);log=runtime/(trace+'.log')
        with log.open('w') as stream:
            subprocess.run([str(app),'--n-threads=1','-i',str(path),'Outputs/file_base='+str(base)],
                env=dict(os.environ,LD_PRELOAD=str(library)),stdout=stream,stderr=subprocess.STDOUT,check=True)
        jac=[float(v) for v in re.findall(r'\|\|J - Jfd\|\|_F/\|\|J\|\|_F\s*=\s*([0-9.eE+-]+)',log.read_text())]
        assert jac and max(jac)<2e-6,jac
        with Dataset(base.with_suffix('.e')) as mesh:
            nn=list(chartostring(mesh['name_nod_var'][:]));en=list(chartostring(mesh['name_elem_var'][:]))
            conn=np.asarray(mesh['connect1'][:])-1;xy=np.array([mesh['coordx'][:],mesh['coordy'][:]]).T[conn]
            times=np.asarray(mesh['time_whole'][:]);ids=np.asarray(mesh['elem_num_map'][:])-1
            pressure=np.asarray(mesh[f'vals_nod_var{nn.index("pw")+1}'][:])[:,conn]
            cell=np.asarray(mesh[f'vals_elem_var{en.index("cell")+1}eb1'][:])
        count=len(conn);weights=np.full(count,1/count) if trace=='arithmetic' else np.zeros(count)
        if trace!='arithmetic':weights[np.argmin(ids)]=1.
        nodes,qweights=np.polynomial.legendre.leggauss(3)
        mass=np.zeros_like(cell);volume_pressure_work=np.zeros(len(times)-1);source_density=np.zeros_like(cell);source_pressure=np.zeros_like(cell)
        for element in range(count):
            point=2*(np.array([.5,.5])-xy[element,:4].min(axis=0))/.5-1
            _,_,linear,_=shapes(*point,.5)
            source_pressure[:,element]=pressure[:,element,:4]@linear+cell[:,element]
            source_density[:,element]=2*(1+source_pressure[:,element]/10)
            for x,wx in zip(nodes,qweights):
                for y,wy in zip(nodes,qweights):
                    _,_,linear,_=shapes(x,y,.5)
                    p=pressure[:,element,:4]@linear+cell[:,element]
                    density=2*(1+p/10);m=.25*density;factor=.25*wx*wy/4
                    mass[:,element]+=factor*m
                    volume_pressure_work+=factor*p[1:]*np.diff(m)/np.diff(times)
        supplied=.005*source_density[1:]*weights
        local=np.diff(mass,axis=0)/np.diff(times)[:,None]-supplied
        assert np.max(abs(local))<3e-11,local
        source_pressure_work=np.sum(supplied*source_pressure[1:],axis=1)
        np.testing.assert_allclose(volume_pressure_work,source_pressure_work,rtol=2e-9,atol=2e-11)
        assert np.ptp(source_density[0])>.01
        chemical_power=np.sum(supplied*5*np.log(source_density[1:]/2),axis=1)
        records.append({'trace_form':trace,'source_weights':weights.tolist(),
            'reference_density_mass_scale':.01,'prescribed_volume_rate':.005,
            'initial_source_density_range':[float(source_density[0].min()),float(source_density[0].max())],
            'maximum_cell_mass_rate_defect':float(np.max(abs(local))),
            'maximum_weak_pressure_work_defect':float(np.max(abs(volume_pressure_work-source_pressure_work))),
            'source_chemical_power':chemical_power.tolist(),
            'maximum_jacobian_defect':max(jac),'input_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
            'log_sha256':hashlib.sha256(log.read_bytes()).hexdigest()})
        print(records[-1],flush=True)
    assert before==hashlib.sha256(library.read_bytes()).hexdigest()
    result={'scope':'Four-cell prescribed-volume injection with distinct initial density traces; full finite material in fixed rigid-grain storage reduction. Cell balances, density Jacobian and EG pressure-test source work checked. Chemical power reported; no claim of an exact discrete free-energy balance.',
        'cases':records,'library_sha256':before,'driver_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    Path('validation/evidence/reference-model/arithmetic-volume-point-source.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':main()
