"""Check transfer, periodicity, finite energy and first variations after relaxation."""
from pathlib import Path
import argparse,hashlib,json,re,sys
import numpy as np
from netCDF4 import Dataset,chartostring
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from model import elastic
from verify_fracture_transport import shapes
from verify_orientation import boundary_tags


def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def fields(path):
    with Dataset(path) as f:
        names=list(chartostring(f['name_nod_var'][:]))
        return np.array([f['coordx'][:],f['coordy'][:]]).T,np.asarray(f['connect1'][:])-1,{key:np.asarray(f[f'vals_nod_var{i+1}'][:]) for i,key in enumerate(names)}


def main():
    parser=argparse.ArgumentParser();parser.add_argument('case');args=parser.parse_args();evidence=Path('validation/evidence/reference-model')
    rp=evidence/(args.case+'.json');run=json.loads(rp.read_text());assert run['exit_code']==0 and run['library_unchanged_during_run'] and run['driver_unchanged_during_run']
    out=Path('build/reference-model/wilson-landis/orientation');path=out/(args.case+'.e');source=out/(run['source_case']+'.e');assert digest(source)==run['source_exodus_sha256']
    xy,conn,nod=fields(path);oldxy,oldconn,old=fields(source);assert np.array_equal(xy,oldxy) and np.array_equal(conn,oldconn)
    transfer=max(float(np.max(abs(nod['ux'][0]-old['zero'][-1]))),float(np.max(abs(nod['uy'][0]-old['uy'][-1]))));assert transfer<1e-12
    np.testing.assert_allclose(nod['d'],np.broadcast_to(old['d'][-1],nod['d'].shape),rtol=0,atol=1e-12);assert np.max(abs(nod['pressure']))==0
    tags=boundary_tags(Path('.agent-runtime/reference-model/wilson-landis/orientation')/(run['source_case']+'.msh'))
    ends={11:set(),12:set()};far=set()
    for cell in conn:
        for side,indices in enumerate(((0,4,1),(1,5,2),(2,6,3),(3,7,0))):
            key=tuple(sorted(tuple(np.round(xy[cell[i]],10)) for i in (side,(side+1)%4)));tag=tags.get(key)
            if tag in ends:ends[tag].update(int(cell[i]) for i in indices)
            if tag==13:far.update(int(cell[i]) for i in indices)
    primary={tuple(np.round(xy[i],10)):i for i in ends[11]};pairs=[]
    for i in ends[12]:pairs.append((i,primary[tuple(np.round(xy[i]-[run['parameters']['length'],0],10))]))
    final=np.stack([nod['ux'][-1],nod['uy'][-1]],axis=-1);initial=np.stack([nod['ux'][0],nod['uy'][0]],axis=-1)
    periodic=max(float(np.max(abs(final[a]-final[b]))) for a,b in pairs);assert periodic<1e-12
    boundary=float(np.max(abs(final[sorted(far)]-initial[sorted(far)])));assert boundary<1e-12
    nodes,weights=np.polynomial.legendre.leggauss(3);gradients=[];factors=[];damage=[]
    for e,cell in enumerate(conn):
        for x,wx in zip(nodes,weights):
            for y,wy in zip(nodes,weights):
                N,G,L,B=shapes(x,y,2.);reference=xy[cell].T@G
                gradients.append((e,G@np.linalg.inv(reference)));factors.append(wx*wy*np.linalg.det(reference));damage.append(L@nod['d'][-1,cell[:4]])
    def energy(u):
        values=[];minimum=1e100
        local=u[conn]
        for (e,G),d in zip(gradients,damage):
            F=np.eye(3);F[:2,:2]+=local[e].T@G;minimum=min(minimum,float(np.linalg.det(F)))
            values.append(elastic(F,d,.375,.625,1.01))
        return float(np.dot(factors,values)),minimum
    before,J0=energy(initial);after,J1=energy(final)
    reported=[float(row['energy']) for row in run['history']]
    error=max(abs(before-reported[0]),abs(after-reported[-1]));assert error<3e-12,error
    assert min(J0,J1)>0 and after<=before+1e-12
    rng=np.random.default_rng(20261204);directions=[]
    for _ in range(2):
        v=rng.normal(size=final.shape);v[sorted(far)]=0
        for a,b in pairs:v[a]=v[b]
        v/=np.linalg.norm(v)
        derivatives=[]
        for step in (1e-7,5e-8):
            derivatives.append((energy(final+step*v)[0]-energy(final-step*v)[0])/(2*step))
        assert max(abs(value) for value in derivatives)<3e-7,derivatives
        directions.append(derivatives)
    log=Path('.agent-runtime/reference-model/wilson-landis/orientation')/(args.case+'.log');text=re.sub(r'\x1b\[[0-9;]*m','',log.read_text())
    residuals=[float(v) for v in re.findall(r'\d+ Nonlinear \|R\| =\s*([0-9.eE+-]+)',text)];assert residuals and 'Solve Converged!' in text
    assert residuals[-1]<max(1e-10,1e-8*residuals[0])*1.01
    result=dict(scope='Static prescribed-damage zero-pressure mechanical relaxation, not a coupled flow or phase-mass history test',case=args.case,
        initial_transfer_defect=transfer,periodic_displacement_defect=periodic,far_boundary_change=boundary,
        reference_initial_energy=before,reference_final_energy=after,compiled_energy_defect=error,minimum_sampled_J=min(J0,J1),
        independent_free_direction_energy_derivatives=directions,nonlinear_residuals=residuals,
        bindings={str(rp):digest(rp),str(path):digest(path),str(source):digest(source),str(log):digest(log)},
        driver_sha256=digest(Path(__file__)),reference_model_sha256=digest(Path('validation/reference_model/model.py')))
    (evidence/(args.case+'-verification.json')).write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))


if __name__=='__main__':main()
