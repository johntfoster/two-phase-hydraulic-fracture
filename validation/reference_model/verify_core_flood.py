"""Parent centered EG/entropy-viscosity core flood and independent inventory/sensor audits."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Lock
import argparse,csv,hashlib,json,subprocess
from netCDF4 import Dataset,chartostring
import numpy as np
from scipy.integrate import quad
from core_flood import deck,POROSITY,TOTAL_FLUX,INITIAL_SATURATION,INLET_SATURATION,fractional_flow,PERMEABILITY_FLOOR
from buckley_leverett import CoreFlood


def read(base):
    with Dataset(base.with_suffix('.e')) as mesh:
        names=list(chartostring(mesh['name_nod_var'][:]));en=list(chartostring(mesh['name_elem_var'][:]))
        conn=np.asarray(mesh['connect1'][:])-1;x=np.asarray(mesh['coordx'][:])[conn]
        order=np.argsort(x.min(axis=1));local=np.argsort(x,axis=1)
        sorted_conn=np.take_along_axis(conn,local,axis=1)[order]
        x=np.take_along_axis(x,local,axis=1)[order];edges=x[:,[0,-1]]
        def nodal(name):return np.asarray(mesh[f'vals_nod_var{names.index(name)+1}'][:])[:,sorted_conn]
        def elem(name):return np.asarray(mesh[f'vals_elem_var{en.index(name)+1}eb1'][:])[:,order]
        state={'S':nodal('saturation')+elem('saturation_cell')[:,:,None],
               'P':nodal('pressure')+elem('pressure_cell')[:,:,None],
               'qg':nodal('qg'),'qw':nodal('qw'),'nu':elem('entropy_viscosity'),
               'R':elem('entropy_residual'),'cap':elem('linear_viscosity'),'speed':elem('transport_speed'),
               'mg':elem('gas_mass_cell'),'mw':elem('water_mass_cell')}
        if 'entropy_viscosity_g' in en or 'entropy_viscosity_w' in en:
            for key, name in [('nu_g','entropy_viscosity_g'),('nu_w','entropy_viscosity_w'),
                              ('R_w','entropy_residual_w'),('cap_w','linear_viscosity_w'),('speed_w','transport_speed_w')]:
                state[key] = elem(name)
        if 'trace_potential' in en:
            state['trace_potential'] = elem('trace_potential')
        times=np.asarray(mesh['time_whole'][:])
    rows=np.genfromtxt(base.with_suffix('.csv'),names=True,delimiter=',')
    np.testing.assert_allclose(times,rows['time'],rtol=0,atol=1e-12)
    return times,edges,state,rows


def phase_porosity(pressure):
    # Exact mineral equation expanded to roundoff for the recorded Ks=1e14,
    # J=1 and zero damage; the omitted term is O((p/Ks)^2)<1e-26 here.
    return 1-.75*np.exp(-pressure/1e14)


def sensor_audit(times,edges,state,rows):
    if 'nu_w' not in state:
        return phase_sensor_audit(times,edges,state,rows)
    gas = dict(state, nu=state['nu_g'])
    water = dict(state, S=1-state['S'], qg=state['qw'], nu=state['nu_w'],
                 R=state['R_w'], cap=state['cap_w'], speed=state['speed_w'])
    shared_error = float(np.max(abs(np.maximum(gas['nu'],water['nu'])-state['nu'])))
    assert shared_error < 1e-12, shared_error
    return {'gas':phase_sensor_audit(times,edges,gas,rows),
            'water':phase_sensor_audit(times,edges,water,rows),
            'shared_maximum':shared_error}


def phase_sensor_audit(times,edges,state,rows):
    h=edges[:,1]-edges[:,0];xi,w=np.polynomial.legendre.leggauss(3);w=w/2
    linear=np.column_stack(((1-xi)/2,(1+xi)/2))
    qshape=np.column_stack((xi*(xi-1)/2,1-xi*xi,xi*(xi+1)/2))
    S=np.einsum('qj,tcj->tcq',linear,state['S'][:,:,[0,-1]])
    P=np.einsum('qj,tcj->tcq',linear,state['P'][:,:,[0,-1]])
    q=np.einsum('qj,tcj->tcq',qshape,state['qg']);phi=phase_porosity(P)
    a=q*2*S/(S*S+PERMEABILITY_FLOOR)/phi
    entropy=-np.log(np.clip(S,0,1)*(1-np.clip(S,0,1))+1e-4)
    means=np.einsum('q,tcq->tc',w,entropy)
    spread=np.maximum(means.max(axis=1)-means.min(axis=1),1e-8)
    np.testing.assert_allclose(spread,rows['entropy_spread'],rtol=2e-9,atol=2e-12)
    # Weighted affine fit, independent NumPy least squares.
    basis=np.column_stack((np.ones(3),xi/2));weighted=np.sqrt(w)[:,None]*basis
    fit=np.linalg.lstsq(weighted,np.einsum('q,tcq->qtc',np.sqrt(w),q).reshape(3,-1),rcond=None)[0]
    divergence=fit[1].reshape(len(times),len(h))/h
    rates=np.zeros_like(S);rates[1:]=np.diff(phi*S,axis=0)/np.diff(times)[:,None,None]
    porosity_face=phase_porosity(state['P'][:,:,[0,-1]])
    speed_face=state['qg'][:,:,[0,-1]]*2*state['S'][:,:,[0,-1]]/(state['S'][:,:,[0,-1]]**2+PERMEABILITY_FLOOR)/porosity_face
    face_rate=(np.abs(state['qg'][:,:-1,-1]-state['qg'][:,1:,0])/
               np.minimum(porosity_face[:,:-1,1],porosity_face[:,1:,0])+
               np.maximum(abs(speed_face[:,:-1,1]),abs(speed_face[:,1:,0]))*
               abs(state['S'][:,:-1,-1]-state['S'][:,1:,0]))/np.minimum(h[:-1],h[1:])
    jumps=np.zeros((len(times),len(h)));jumps[:,:-1]=face_rate;jumps[:,1:]=np.maximum(jumps[:,1:],face_rate)
    Ep=np.abs((2*S-1)/(S*(1-S)+1e-4))
    residual=Ep*np.maximum(abs(rates+divergence[:,:,None])/phi,jumps[:,:,None])
    cap=2*h[None,:,None]*abs(a)
    viscosity=np.einsum('q,tcq->tc',w,np.minimum(cap,h[None,:,None]**2*residual/spread[:,None,None]))
    expected_R=np.einsum('q,tcq->tc',w,residual)
    errors={name:float(np.max(abs(value-state[key]))) for name,value,key in
        [('prepared_viscosity',viscosity,'nu'),('complete_entropy_residual',expected_R,'R'),
         ('linear_cap',np.einsum('q,tcq->tc',w,cap),'cap'),
         ('transport_speed',np.einsum('q,tcq->tc',w,abs(a)),'speed')]}
    assert errors['prepared_viscosity']<2e-7,errors
    assert errors['complete_entropy_residual']<2e-5,errors
    assert errors['linear_cap']<1e-10 and errors['transport_speed']<1e-9,errors
    return errors


def audit(base,path,reference):
    times,edges,state,rows=read(base);h=np.diff(edges,axis=1).ravel();S=state['S'];P=state['P']
    coefficient_errors=sensor_audit(times,edges,state,rows)
    sg_left=S[1:,:-1,-1];sg_right=S[1:,1:,0]
    pressure_jump=P[1:,:-1,-1]-P[1:,1:,0]
    slopes=(S[1:,:,-1]-S[1:,:,0])/h
    # The coefficient saved at t_(n-1) was frozen for the solve ending at t_n.
    nu=state['nu'][:-1]
    entropy_face=-.5*(nu[:,:-1]*slopes[:,:-1]+nu[:,1:]*slopes[:,1:])
    entropy_face+=4/np.minimum(h[:-1],h[1:])*.5*(nu[:,:-1]+nu[:,1:])*(sg_left-sg_right)
    defects={}
    for phase,kind,inlet in [('g','gas',TOTAL_FLUX*fractional_flow(INLET_SATURATION)),('w','water',TOTAL_FLUX*(1-fractional_flow(INLET_SATURATION)))]:
        mass=state['mg' if phase=='g' else 'mw']*h
        np.testing.assert_allclose(mass.sum(axis=1),rows['mass_'+kind],rtol=0,atol=1e-12)
        global_defect=float(np.max(abs(mass[1:].sum(axis=1)-mass[0].sum()-np.cumsum(np.diff(times)*(inlet-rows['outlet_'+phase][1:])))))
        phase_sg=sg_left if phase=='g' else 1-sg_left
        neighbor_sg=sg_right if phase=='g' else 1-sg_right
        penalty=4/np.minimum(h[:-1],h[1:])*.5*(phase_sg**2+neighbor_sg**2+2*PERMEABILITY_FLOOR)*pressure_jump
        q=state['q'+phase][1:]
        outlet_saturation=S[1:,-1,-1] if phase=='g' else 1-S[1:,-1,-1]
        expected_outlet=q[:,-1,-1]+4/h[-1]*(outlet_saturation**2+PERMEABILITY_FLOOR)*P[1:,-1,-1]
        np.testing.assert_allclose(expected_outlet,rows['outlet_'+phase][1:],rtol=0,atol=1e-11)
        physical=.5*(q[:,:-1,-1]+q[:,1:,0])
        numerical=physical+penalty+(entropy_face if phase=='g' else (-entropy_face if 'nu_w' in state else 0))
        face=np.column_stack((np.full(len(times)-1,inlet),numerical,rows['outlet_'+phase][1:]))
        local=np.diff(mass,axis=0)/np.diff(times)[:,None]+np.diff(face,axis=1)
        defects[kind]={'global':global_defect,'elemental_rate':float(np.max(abs(local)))}
        assert global_defect<1e-9 and defects[kind]['elemental_rate']<5e-8,defects
    assert S.min()>=-1e-10 and S.max()<=1+1e-10,(S.min(),S.max())
    index=int(np.argmin(abs(times-.5)));assert abs(times[index]-.5)<1e-10
    exact=np.array([reference.integral(lambda z:z,*edge,.5)/width for edge,width in zip(edges,h)])
    cell_average_error=float(np.sum(h*abs(S[index][:,[0,-1]].mean(axis=1)-exact)))
    L1=0.
    for e,((left,right),width) in enumerate(zip(edges,h)):
        first,last=S[index,e,[0,-1]]
        transitions=[.5*speed for speed in (reference.fan_start_speed,reference.shock_speed) if left<.5*speed<right]
        L1+=quad(lambda x:abs(first+(last-first)*(x-left)/width-reference.saturation(x,.5)),
                 left,right,points=transitions,epsabs=1e-11,epsrel=1e-10)[0]
    exactp=np.array([[reference.pressure(float(x),.5) for x in edge] for edge in edges])
    pressure=float(np.max(abs(P[index][:,[0,-1]]-exactp)))
    threshold=TOTAL_FLUX*(fractional_flow(INITIAL_SATURATION)+fractional_flow(reference.shock_saturation))/2
    crossed=np.flatnonzero((rows['outlet_g'][1:]>=threshold)&(rows['outlet_g'][:-1]<threshold));assert len(crossed)>0
    k=int(crossed[0]);breakthrough=float(np.interp(threshold,rows['outlet_g'][k:k+2],times[k:k+2]))
    return {'cells':len(h),'steps':len(times)-1,'saturation_bounds':[float(S.min()),float(S.max())],
        'saturation_L1_at_half_time':float(L1),'cell_average_saturation_error_at_half_time':cell_average_error,'pressure_max_error_at_half_time':pressure,
        'breakthrough':breakthrough,'breakthrough_error':abs(breakthrough-reference.breakthrough),
        'phase_mass_defects':defects,'coefficient_reconstruction_errors':coefficient_errors,
        'input_sha256':hashlib.sha256(path.read_bytes()).hexdigest()}


def main():
    p=argparse.ArgumentParser();p.add_argument('--cells',type=int,nargs='+',default=[16,32,64]);p.add_argument('--reuse',action='store_true');p.add_argument('--name',required=True);args=p.parse_args()
    runtime=Path('.agent-runtime/reference-model');output=Path('build/reference-model');reference=CoreFlood();lock=Lock()
    app=Path('moose_app/four_phase_fracture-opt').resolve();library=app.parent/'lib/libfour_phase_fracture-opt.so.0'
    before=hashlib.sha256(library.read_bytes()).hexdigest()
    evidence=Path('validation/evidence/reference-model')/(args.name+'.json')
    assert not evidence.exists(), 'Preserve previous evidence'
    runtime.mkdir(parents=True,exist_ok=True);output.mkdir(parents=True,exist_ok=True)
    def run(cells):
        name=f'{args.name}-{cells}';path=runtime/(name+'.i');base=output/name
        if not args.reuse:
            assert not path.exists() and not base.with_suffix('.csv').exists(), 'Use a fresh name'
        if not args.reuse or not base.with_suffix('.csv').exists():
            path.write_text(deck(cells,1,.2/cells,True,0))
            with (runtime/(name+'.log')).open('w') as log:subprocess.run([str(app),'--n-threads=1','-i',str(path),'Outputs/file_base='+str(base)],stdout=log,stderr=subprocess.STDOUT,check=True)
        with lock:record=audit(base,path,reference)
        print(cells,record['saturation_L1_at_half_time'],record['phase_mass_defects'],record['coefficient_reconstruction_errors'],flush=True)
        return record
    with ThreadPoolExecutor(max_workers=2) as pool:records=list(pool.map(run,args.cells))
    records.sort(key=lambda r:r['cells'])
    if len(records)>1:
        assert all(b['saturation_L1_at_half_time']<a['saturation_L1_at_half_time'] for a,b in zip(records,records[1:])),records
        assert records[-1]['breakthrough_error']<records[0]['breakthrough_error']
    assert before==hashlib.sha256(library.read_bytes()).hexdigest(),'Library changed during verification'
    receipt={'scope':'parent centered shared phase mass flux, pressure penalty and shared two-phase entropy viscosity on total/gas rows; one conserved solid in the rigid/incompressible reduction',
        'entropy_parameters':{'lambda_entropy':1,'lambda_linear':2,'epsilon':1e-4,'startup_floor':False,'coefficient_timing':'accepted state prepared for next solve'},
        'error_metrics':{'saturation_L1_at_half_time':'Integral of absolute raw enriched linear field error against the entropy solution, split at fan/shock transitions','cell_average_saturation_error_at_half_time':'Sum of cell widths times absolute errors of cell averages'},
        'reference_breakthrough':reference.breakthrough,'cases':records,'library_sha256':before,'app_sha256':hashlib.sha256(app.read_bytes()).hexdigest(),
        'source_sha256':{str(f):hashlib.sha256(f.read_bytes()).hexdigest() for f in [Path(__file__),Path('validation/reference_model/core_flood.py'),Path('validation/reference_model/buckley_leverett.py')]}}
    evidence.write_text(json.dumps(receipt,indent=2)+'\n')
    print('Passed parent EG/entropy-viscosity flood, independent coefficient reconstruction and both phase ledgers.')

if __name__=='__main__':main()
