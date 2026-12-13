"""Strip reference for source-parameter sensitivity of the named WL benchmark.

This extends the preserved independent Q2 assembly only by the Darcy exponent
in Wilson–Landis Eq2.62. It does not select a production flow closure or change
any material. Exponent4 must replay the qualified reference exactly before use.
"""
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
            A+=w*he/2*(J[e]*(1-d)**row.get('darcy_exponent',4)/kappa*np.outer(N,N)+d*d*mu/J[e]*np.outer(G,G))
            rhs+=w*he/2*J[e]*N
        rr.extend(np.repeat(ids,3));cc.extend(np.tile(ids,3));vv.extend(A.ravel());b[ids]+=rhs
    A=coo_matrix((vv,(rr,cc)),shape=(nn,nn)).tocsr();boundary=np.array([0,nn-1]);free=np.arange(1,nn-1)
    reduced=A[free][:,free];rhs=b[free]-A[free][:,boundary]@np.full(2,kappa)
    scaling=diags(1/np.sqrt(reduced.diagonal()));solution=spsolve((scaling@reduced@scaling).tocsc(),scaling@rhs)
    q=np.full(nn,kappa);q[free]=scaling@solution
    flux=np.sum(J*np.diff(edges)*(q[0:-2:2]+4*q[1:-1:2]+q[2::2])/6)
    return dict(edges=edges,q=q,J=J,flux=float(flux))

