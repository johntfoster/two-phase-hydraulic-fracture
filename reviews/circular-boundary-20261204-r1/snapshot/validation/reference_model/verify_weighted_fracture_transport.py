"""Independent source weights, inventories and full EG phase ledgers.

Supports arithmetic/legacy point traces and analytic finite-size sources.
Older source-specific verifiers remain unchanged for their live frozen audits.
"""
from pathlib import Path
import argparse,hashlib,json
import numpy as np
from netCDF4 import Dataset,chartostring
from model import Data,evaluate


def shapes(x,y,h):
    def quadratic(t):return np.array([t*(t-1)/2,1-t*t,t*(t+1)/2]),np.array([t-.5,-2*t,t+.5])*2/h
    lx,dx=quadratic(x);ly,dy=quadratic(y)
    index=[(0,0),(2,0),(2,2),(0,2),(1,0),(2,1),(1,2),(0,1),(1,1)]
    q2=np.array([lx[i]*ly[j] for i,j in index]);g2=np.array([[dx[i]*ly[j],lx[i]*dy[j]] for i,j in index])
    q1=np.array([(1-x)*(1-y),(1+x)*(1-y),(1+x)*(1+y),(1-x)*(1+y)])/4
    g1=np.array([[-(1-y),-(1-x)],[1-y,-(1+x)],[1+y,1+x],[-(1+y),1-x]])/(2*h)
    return q2,g2,q1,g1


def audit(name,allow_partial=False):
    receipt=json.loads(Path('validation/evidence/reference-model/'+name+'.json').read_text());p=receipt['parameters']
    if receipt['exit_code']!=0 and not allow_partial:
        witness=receipt.get('completion_witness',{});log=Path('.agent-runtime/reference-model')/(name+'.log')
        assert witness.get('application_log_marks_finished') and 'Finished Executing' in log.read_text()
        assert witness['log_sha256']==hashlib.sha256(log.read_bytes()).hexdigest()
    assert not p['matched']
    base=Path('build/reference-model')/name;phases=('g','w') if p['gas'] else ('w',)
    with Dataset(base.with_suffix('.e')) as mesh:
        nodnames=list(chartostring(mesh['name_nod_var'][:]));elnames=list(chartostring(mesh['name_elem_var'][:]))
        conn=np.asarray(mesh['connect1'][:])-1;xy=np.array([mesh['coordx'][:],mesh['coordy'][:]]).T[conn]
        times=np.asarray(mesh['time_whole'][:]);ids=np.asarray(mesh['elem_num_map'][:])-1
        nod={n:np.asarray(mesh[f'vals_nod_var{nodnames.index(n)+1}'][:])[:,conn] for n in ['ux','uy','d','pw','sg']+['v'+f+a for f in phases for a in ('x','y')]}
        if not p['condense_solid_velocity']:
            for field in ['vsx','vsy']:
                nod[field]=np.asarray(mesh[f'vals_nod_var{nodnames.index(field)+1}'][:])[:,conn]
        elem={n:np.asarray(mesh[f'vals_elem_var{elnames.index(n)+1}eb1'][:]) for n in elnames}
        gn=list(chartostring(mesh['name_glo_var'][:]));gv=np.asarray(mesh['vals_glo_var'][:]);glob={n:gv[:,i] for i,n in enumerate(gn)}
    if allow_partial:
        assert isinstance(receipt['exit_code'],int) and receipt['exit_code']!=0
        assert times[-1]<p['end'] and 'timestep already at or below dtmin' in (Path('.agent-runtime/reference-model')/(name+'.log')).read_text()
    else:assert abs(times[-1]-p['end'])<1e-12
    n=p['cells'];h=6/n;volume=h*h;count=n*n
    radius=p.get('well_half_width',0.)
    if radius:
        def primitive(z):
            z=np.clip(z,-1,1)
            return 15/16*(z-2*z**3/3+z**5/5)
        a=(xy.min(axis=1)-3)/radius;b=(xy.max(axis=1)-3)/radius
        source_weights=np.prod(primitive(b)-primitive(a),axis=1)
    else:
        candidates=np.flatnonzero(np.all((np.array([3,3])>=xy.min(axis=1)-1e-11)&(np.array([3,3])<=xy.max(axis=1)+1e-11),axis=1))
        source_weights=np.zeros(count)
        if p.get('point_trace','legacy_single_owner')=='arithmetic':source_weights[candidates]=1/len(candidates)
        else:source_weights[candidates[np.argmin(ids[candidates])]]=1.
    np.testing.assert_allclose(source_weights.sum(),1.,rtol=0,atol=2e-14)
    grid={(int(round(x[:,0].min()/h)),int(round(x[:,1].min()/h))):e for e,x in enumerate(xy)}
    data=Data(G=np.array([.3,.3]),K=np.array([.6,.6]),Ks=np.array([3.,3.]),phi0=np.array([.4,.4]),rho0=np.ones(4),
        fluid_bulk=np.array([1,p['water_bulk']]),Gc=np.array([.0025,.0025]),ell=np.array([.5,.5]),shape=np.array([1.01,1.01]),capillary_offset=0,capillary_curvature=p['capillary_curvature'])
    rates={};max_mass_error=0.;pressure_work=0.;max_local=0.;global_defects={};start=p.get('source_start_time',p['dt'])
    if start is None:start=p['dt']
    for f in phases:
        kind='gas' if f=='g' else 'water';share=p['gas_source_fraction'] if f=='g' else 1-p['gas_source_fraction']
        mass=elem[kind+'_mass_cell']*volume
        expected=p['rate']*share*np.r_[0,np.cumsum(np.diff(times)*(times[1:]>start+1e-10))]
        defect=float(np.max(abs(mass.sum(axis=1)-mass[0].sum()-expected)))
        assert defect<2e-9,(f,defect)
        global_defects[f]=defect;rates[f]=np.diff(mass,axis=0)/np.diff(times)[:,None]
    velocity={f:np.stack([nod['v'+f+a] for a in ('x','y')],axis=-1) for f in phases}
    displacement=np.stack([nod['ux'],nod['uy']],axis=-1);solid_velocity=np.zeros_like(displacement)
    solid_velocity[1:]=np.diff(displacement,axis=0)/np.diff(times)[:,None,None,None]
    solid_kinematic_defect=0.
    if not p['condense_solid_velocity']:
        provided=np.stack([nod['vsx'],nod['vsy']],axis=-1)
        solid_kinematic_defect=float(np.max(abs(provided[1:]-solid_velocity[1:])))
        assert solid_kinematic_defect<2e-10,solid_kinematic_defect
        solid_velocity=provided
    P=np.diag([1,1,0]);eye=np.eye(3)
    def state(t,e,shape,need_mobility=True):
        q2,g2,q1,g1=shape;F=np.eye(3);F[:2,:2]+=displacement[t,e].T@g2
        d=q1@nod['d'][t,e,:4];gd=-1.01*np.expm1(np.log(.01/1.01)*(1-d)**2)
        pw=q1@nod['pw'][t,e,:4]+elem['pressure_cell'][t,e]
        S=q1@nod['sg'][t,e,:4]+(elem['saturation_cell'][t,e] if 'saturation_cell' in elem else 0)
        physical=evaluate(F,d,np.r_[g1.T@nod['d'][t,e,:4],0],pw,S,data)
        J=np.linalg.det(F);inverse=np.linalg.inv(F);G=inverse.T@P@inverse/(h*h);H=np.trace(G)*eye+G/3
        result={}
        for f in phases:
            i=0 if f=='g' else 1;phi=physical['fractions'][i];pressure=physical['pg' if f=='g' else 'pw'];rho=1+pressure/data.fluid_bulk[i] if data.fluid_bulk[i] else 1
            relative=np.r_[q2@(velocity[f][t,e]-solid_velocity[t,e]),0];W=J*rho*inverse@(phi*relative)
            M=None
            if need_mobility:
                mu=.05 if f=='g' else .2;sf=S if f=='g' else 1-S
                D=eye*(mu*gd/(1e-5*(sf*sf+1e-4)))+H*(mu*(1-gd)/phi)
                M=J*rho*inverse@np.linalg.solve(D,inverse.T)
            result[f]={'mass':physical['masses'][i],'W':W,'M':M,'p':pressure,'rho':rho}
        result['gradS']=np.r_[g1.T@nod['sg'][t,e,:4],0]
        return result
    nodes,weights=np.polynomial.legendre.leggauss(3);volume_shapes=[(shapes(x,y,h),wx*wy/4) for x,wx in zip(nodes,weights) for y,wy in zip(nodes,weights)]
    reconstructed={f:np.zeros_like(elem[('gas' if f=='g' else 'water')+'_mass_cell']) for f in phases}
    # Check reconstructed actual inventories independently of the compiled material.
    for t in range(len(times)):
        for e in range(count):
            for shape,w in volume_shapes:
                values=state(t,e,shape,False)
                for f in phases:reconstructed[f][t,e]+=w*values[f]['mass']
    for f in phases:
        target=elem[('gas' if f=='g' else 'water')+'_mass_cell'];max_mass_error=max(max_mass_error,float(np.max(abs(target-reconstructed[f]))))
    assert max_mass_error<2e-10,max_mass_error
    local={f:rates[f].copy() for f in phases};work_history=np.zeros(len(times)-1)
    for t in range(1,len(times)):
        for (i,j),left in grid.items():
            for direction,rightkey in ((0,(i+1,j)),(1,(i,j+1))):
                if rightkey not in grid:continue
                right=grid[rightkey];normal=np.eye(3)[direction]
                for point,w in zip(nodes,weights):
                    a=state(t,left,shapes(1,point,h) if direction==0 else shapes(point,1,h))
                    b=state(t,right,shapes(-1,point,h) if direction==0 else shapes(point,-1,h))
                    for f in phases:
                        jump=a[f]['p']-b[f]['p'];penalty=4/h*.5*(normal@a[f]['M']@normal+normal@b[f]['M']@normal)
                        flux=.5*(a[f]['W']+b[f]['W'])@normal+penalty*jump
                        work_history[t-1]+=h*w/2*penalty*jump*jump
                        if f=='g':
                            nu=elem['entropy_viscosity'][t-1]
                            ca=a[f]['rho']*nu[left];cb=b[f]['rho']*nu[right]
                            flux+=-.5*(ca*a['gradS']+cb*b['gradS'])@normal+4/h*.5*(ca+cb)*(elem['saturation_cell'][t,left]-elem['saturation_cell'][t,right])
                        local[f][t-1,left]+=h*w/2*flux;local[f][t-1,right]-=h*w/2*flux
        for f in phases:
            share=p['gas_source_fraction'] if f=='g' else 1-p['gas_source_fraction']
            local[f][t-1]-=source_weights*p['rate']*share*(times[t]>start+1e-10)
            gauge=glob['saturation_gauge'][t] if f=='g' else glob['pressure_gauge'][t]-(glob['saturation_gauge'][t] if 'saturation_gauge' in glob else 0)
            local[f][t-1]+=volume*gauge
    defects={f:float(np.max(abs(v))) for f,v in local.items()};assert max(defects.values())<3e-8,defects
    rawS=nod['sg']+(elem['saturation_cell'][:,:,None] if 'saturation_cell' in elem else 0)
    assert rawS.min()>=-1e-10 and rawS.max()<=1+1e-10
    return {'source_integral':float(source_weights.sum()),'nonzero_source_cells':int(np.count_nonzero(source_weights)),'case':name,'parameters':p,'steps':len(times)-1,'final_time':float(times[-1]),'run_status':'completed_prefix_of_failed_run' if allow_partial else 'completed_output','execution_exit_code':receipt['exit_code'],'wrapper_exit_code':receipt.get('wrapper_exit_code'),'raw_saturation_bounds':[float(rawS.min()),float(rawS.max())],
        **({'solid_kinematic_velocity_defect':solid_kinematic_defect} if not p['condense_solid_velocity'] else {}),
        'global_phase_mass_defects':global_defects,'maximum_element_phase_mass_rate_defects':defects,
        'independent_constitutive_mass_defect':max_mass_error,'maximum_numerical_pressure_work':float(work_history.max()),
        'time_integrated_numerical_pressure_work':float(np.diff(times)@work_history),
        'library_sha256':receipt['library_sha256'],'input_sha256':receipt['input_sha256']}


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--allow-partial',action='store_true');parser.add_argument('--evidence-name',default='weighted-fracture-eg-ev-mass');parser.add_argument('names',nargs='*',default=['finite-well-water-n8-smoke','finite-well-gas-water-n8-smoke']);args=parser.parse_args();records=[]
    for name in args.names:
        record=audit(name,args.allow_partial);records.append(record);print(json.dumps(record,indent=2),flush=True)
    Path('validation/evidence/reference-model',args.evidence_name+'.json').write_text(json.dumps({'scope':'Explicitly recorded arithmetic/legacy point traces or analytic finite-size source weights; clamped fracture cases; independent constitutive inventory and complete physical/pressure/entropy numerical phase ledgers over all saved steps; not propagation convergence or figure agreement','cases':records,'driver_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()},indent=2)+'\n')

if __name__=='__main__':main()
