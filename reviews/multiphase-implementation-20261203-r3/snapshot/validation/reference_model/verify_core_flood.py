"""Compiled EG core-flood convergence, entropy comparison and phase conservation."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import argparse,csv,hashlib,json,re,subprocess
from threading import Lock
from netCDF4 import Dataset,chartostring
import numpy as np
from core_flood import deck,POROSITY,TOTAL_FLUX,INITIAL_SATURATION,INLET_SATURATION,fractional_flow
from buckley_leverett import CoreFlood


def read(base):
    with Dataset(base.with_suffix('.e')) as mesh:
        nodes=list(chartostring(mesh['name_nod_var'][:]));elements=list(chartostring(mesh['name_elem_var'][:]))
        conn=np.asarray(mesh['connect1'][:])-1;x=np.asarray(mesh['coordx'][:])[conn]
        order=np.argsort(x.min(axis=1));ends=np.column_stack((x.argmin(axis=1),x.argmax(axis=1)))
        corners=np.take_along_axis(conn,ends,axis=1)[order];edges=np.take_along_axis(x,ends,axis=1)[order]
        def field(name):return np.asarray(mesh[f'vals_nod_var{nodes.index(name)+1}'][:])[:,corners]
        def elemental(name):return np.asarray(mesh[f'vals_elem_var{elements.index(name)+1}eb1'][:])[:,order]
        S=field('saturation')+elemental('saturation_cell')[:,:,None]
        P=field('pressure')+elemental('pressure_cell')[:,:,None]
        mass={f:elemental(f+'_mass_cell')*np.diff(edges,axis=1).ravel() for f in ('gas','water')}
        flux={f:field('q'+f) for f in ('g','w')}
        times=np.asarray(mesh['time_whole'][:])
    rows=np.genfromtxt(base.with_suffix('.csv'),names=True,delimiter=',')
    np.testing.assert_allclose(times,rows['time'],rtol=0,atol=1e-12)
    return times,edges,S,P,mass,flux,rows


def audit(base,input_path,reference):
    times,edges,S,P,mass,flux,rows=read(base)
    widths=np.diff(edges,axis=1).ravel();inlet_g=TOTAL_FLUX*fractional_flow(INLET_SATURATION)
    penalty=re.search(r'(?ms)^  \[saturation_jump\]\n.*?^    sigma = ([^\n]+)',input_path.read_text())
    numerical_flux=float(penalty[1])/widths[:-1]*(S[1:,:-1,1]-S[1:,1:,0]) if penalty else 0
    defects={}
    for phase,kind,inlet in (('g','gas',inlet_g),('w','water',TOTAL_FLUX-inlet_g)):
        values=mass[kind];np.testing.assert_allclose(values.sum(axis=1),rows['mass_'+kind],rtol=0,atol=1e-12)
        net=np.cumsum(np.diff(times)*(inlet-rows['outlet_'+phase][1:]))
        global_defect=float(np.max(np.abs(values[1:].sum(axis=1)-values[0].sum()-net)))
        q=flux[phase][1:];np.testing.assert_allclose(q[:,1:,0],q[:,:-1,1],rtol=0,atol=1e-12)
        face=np.column_stack((np.full(len(q),inlet),q[:,:,1]));face[:,1:-1]+=numerical_flux if phase=='g' else -numerical_flux
        local=np.diff(values,axis=0)/np.diff(times)[:,None]+np.diff(face,axis=1)
        defects[kind]={'global':global_defect,'elemental_rate':float(np.max(np.abs(local)))}
        assert global_defect<1e-9 and defects[kind]['elemental_rate']<5e-8,defects
    assert float(S.min())>=-1e-10 and float(S.max())<=1+1e-10
    compare_time=.5;index=int(np.argmin(abs(times-compare_time)));assert abs(times[index]-compare_time)<1e-10
    exact=np.array([reference.integral(lambda value:value,*edge,compare_time)/width for edge,width in zip(edges,widths)])
    L1=float(np.sum(widths*np.abs(S[index].mean(axis=1)-exact)))
    exactp=np.array([[reference.pressure(float(x),compare_time) for x in edge] for edge in edges])
    pressure=float(np.max(np.abs(P[index]-exactp)))
    threshold=TOTAL_FLUX*(fractional_flow(INITIAL_SATURATION)+fractional_flow(reference.shock_saturation))/2
    crossings=np.flatnonzero((rows['outlet_g'][1:]>=threshold)&(rows['outlet_g'][:-1]<threshold))
    assert len(crossings)>0
    k=int(crossings[0]);breakthrough=float(np.interp(threshold,rows['outlet_g'][k:k+2],times[k:k+2]))
    return {'cells':len(widths),'steps':len(times)-1,'dt':float(np.max(np.diff(times))),
            'saturation_bounds':[float(S.min()),float(S.max())],'saturation_L1_at_half_time':L1,
            'pressure_max_error_at_half_time':pressure,'breakthrough':breakthrough,
            'breakthrough_error':abs(breakthrough-reference.breakthrough),'phase_mass_defects':defects,
            'input':str(input_path),'input_sha256':hashlib.sha256(input_path.read_bytes()).hexdigest()}


def main():
    p=argparse.ArgumentParser();p.add_argument('--cells',type=int,nargs='+',default=[16,32,64]);p.add_argument('--reuse',action='store_true');args=p.parse_args()
    app=Path('moose_app/four_phase_fracture-opt').resolve();runtime=Path('.agent-runtime/reference-model');runtime.mkdir(exist_ok=True)
    reference=CoreFlood();audit_lock=Lock()
    def run(cells):
        input_path=runtime/f'core-flood-{cells}.i';base=Path('build/reference-model')/f'core-flood-{cells}'
        if not args.reuse or not base.with_suffix('.csv').exists():
            input_path.write_text(deck(cells,1,.2/cells,True,.15))
            with (runtime/f'core-flood-{cells}.log').open('w') as log:
                subprocess.run([str(app),'--n-threads=1','-i',str(input_path),'Outputs/file_base='+str(base)],stdout=log,stderr=subprocess.STDOUT,check=True)
        with audit_lock:
            result=audit(base,input_path,reference)
        print(cells,result['saturation_L1_at_half_time'],result['phase_mass_defects'],flush=True);return result
    with ThreadPoolExecutor(max_workers=2) as pool:results=list(pool.map(run,args.cells))
    results.sort(key=lambda r:r['cells'])
    if len(results)>1:
        assert all(b['saturation_L1_at_half_time']<a['saturation_L1_at_half_time'] for a,b in zip(results,results[1:]))
        assert results[-1]['breakthrough_error']<results[0]['breakthrough_error']
    out=Path('validation/evidence/reference-model/core-flood.json')
    record={'scope':'active finite constituent law in rigid/incompressible Buckley–Leverett reduction, EG pressure/saturation and quadratic displacement/flux',
            'rigid_limit_mineral_bulk':1e14,'vanishing_saturation_diffusivity':'.15/cells','reference_breakthrough':reference.breakthrough,'cases':results,
            'app_sha256':hashlib.sha256(app.read_bytes()).hexdigest(),'library_sha256':hashlib.sha256(Path('moose_app/lib/libfour_phase_fracture-opt.so.0').read_bytes()).hexdigest(),
            'source_sha256':{str(f):hashlib.sha256(f.read_bytes()).hexdigest() for f in Path('validation/reference_model').glob('*.py')}}
    out.write_text(json.dumps(record,indent=2)+'\n');print('Passed core flood entropy convergence and separate global/element phase balances.')

if __name__=='__main__':main()
