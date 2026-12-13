"""Independent Q2 strip operator for the named legacy flow benchmark.

At fixed one-dimensional deformation the reference residual is the integral
of J*(1-d)^4*q*test/kappa + d^2*mu_app*q_X*test_X/J - J*test.
Assemble it independently, with the executed three-point quadrature, and
compare integrated current flux and exported point profiles. This verifies
fixed-state flow, not coupled mechanics or propagation.
"""
from pathlib import Path
import argparse,hashlib,json
import numpy as np
from scipy.sparse import coo_matrix,diags
from scipy.sparse.linalg import spsolve


def reference(row,order=3):
    h,a,kappa,cutoff=[row[k] for k in ['h','opening','permeability','critical_stretch']]
    left=100-h/2;right=100+h/2;fine=8.;far=left-fine
    sizes=[far,fine,h,fine,far];counts=[20,round(fine/h),1,round(fine/h),20]
    edges=[0.]
    for width,count in zip(sizes,counts):edges.extend(np.linspace(edges[-1],edges[-1]+width,count+1)[1:])
    edges=np.asarray(edges);ne=len(edges)-1;nn=2*ne+1
    damage=np.exp(-np.maximum(abs(edges-100)-h/2,0)/2)
    rr=[];cc=[];vv=[];b=np.zeros(nn);J=np.ones(ne);J[(edges[:-1]>=left-1e-12)&(edges[1:]<=right+1e-12)]=1+a/h
    for e,(lo,hi) in enumerate(zip(edges[:-1],edges[1:])):
        he=hi-lo;ids=np.array([2*e,2*e+2,2*e+1]);A=np.zeros((3,3));rhs=np.zeros(3)
        stretch=max(J[e],cutoff);scale=stretch/(stretch-1)
        if J[e]>1:
            opening=J[e]-1;critical=cutoff-1
            scale=(opening**2+4*cutoff*critical)/(opening**2+4*critical**2) if opening<2*critical else J[e]/opening
        mu=scale**3 if row['scaled'] else 1.
        for z,w in zip(*np.polynomial.legendre.leggauss(order)):
            N=np.array([z*(z-1)/2,z*(z+1)/2,1-z*z]);G=2/he*np.array([z-.5,z+.5,-2*z])
            d=((1-z)*damage[e]+(1+z)*damage[e+1])/2
            A+=w*he/2*(J[e]*(1-d)**4/kappa*np.outer(N,N)+d*d*mu/J[e]*np.outer(G,G))
            rhs+=w*he/2*J[e]*N
        rr.extend(np.repeat(ids,3));cc.extend(np.tile(ids,3));vv.extend(A.ravel());b[ids]+=rhs
    A=coo_matrix((vv,(rr,cc)),shape=(nn,nn)).tocsr();boundary=np.array([0,nn-1]);free=np.arange(1,nn-1)
    reduced=A[free][:,free];rhs=b[free]-A[free][:,boundary]@np.full(2,kappa)
    scaling=diags(1/np.sqrt(reduced.diagonal()));solution=spsolve((scaling@reduced@scaling).tocsc(),scaling@rhs)
    q=np.full(nn,kappa);q[free]=scaling@solution
    flux=np.sum(J*np.diff(edges)*(q[0:-2:2]+4*q[1:-1:2]+q[2::2])/6)
    return dict(edges=edges,q=q,J=J,flux=float(flux))


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cases',nargs='+',required=True);p.add_argument('--name',required=True);a=p.parse_args()
    E=Path('validation/evidence/reference-model');out=E/(a.name+'.json');assert not out.exists()
    sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest();paths=[Path(__file__)];records=[]
    for case in a.cases:
        path=E/(case+'.json');run=json.loads(path.read_text());assert run['passed'];paths.append(path)
        for source,digest in run['bindings'].items():assert sha(source)==digest,source
        for row in run['records']:
            assert row['beta_s']==0 and row['material_interface']=='one_solid_s_g_w'
            ref=reference(row);flux_error=abs(row['volume_flow']/ref['flux']-1)
            samplepath=Path(row['output_base']+'_profile_0001.csv');samples=np.genfromtxt(samplepath,delimiter=',',names=True)
            edge=ref['edges'];cells=np.clip(np.searchsorted(edge,samples['x'],side='right')-1,0,len(edge)-2)
            z=2*(samples['x']-edge[cells])/(edge[cells+1]-edge[cells])-1
            N=np.column_stack([z*(z-1)/2,z*(z+1)/2,1-z*z]);ids=np.column_stack([2*cells,2*cells+2,2*cells+1])
            predicted=np.sum(N*ref['q'][ids],axis=1)
            profile_error=float(np.max(abs(samples['q']-predicted)))/max(float(np.max(abs(predicted))),np.finfo(float).tiny)
            records.append(dict(case=case,h=row['h'],opening=row['opening'],scaled=row['scaled'],permeability=row['permeability'],compiled_flow=row['volume_flow'],independent_flow=ref['flux'],relative_flux_error=float(flux_error),relative_maximum_profile_error=profile_error,passed=bool(flux_error<1e-8 and profile_error<1e-8)))
    result=dict(scope=__doc__,passed=all(r['passed'] for r in records),records=records,
                relative_flux_and_profile_gate=1e-8,quadrature_order=3,
                equation='eq:legacy-eg-flux-rate',fixed_state_only=True,
                published_figure_agreement_established=False,coupled_propagation_verified=False,
                bindings={str(p):sha(p) for p in paths})
    out.write_text(json.dumps(result,indent=2)+'\n');print(out,result['passed'],max(r['relative_flux_error'] for r in records),max(r['relative_maximum_profile_error'] for r in records),flush=True)
    assert result['passed'],'Preserve failed fixed-strip operator evidence.'


if __name__=='__main__':main()
