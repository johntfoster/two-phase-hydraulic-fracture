"""Independent uniform-pressure/remote-stress lift for the circular exterior.

Linear exterior mathematics only; no substitute finite-solid implementation
and no source-figure adoption. All boundary geometry is reconstructed.
"""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
import sympy as sp
from circular_mesh import quarter_disk,shape


def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def remote(G,K,B,p,sxx,syy):
    lam=K-2*G/3
    mean=(sxx+syy+2*B*p)/(4*(lam+G));diff=(sxx-syy)/(4*G)
    return np.diag([mean+diff,mean-diff]),np.diag([sxx,syy])


def stiffness(G,K,R,modes):
    lam=K-2*G/3;kappa=(lam+3*G)/(lam+G)
    D=np.zeros((1+2*modes,1+2*modes));D[0,0]=2*G/R
    for h in range(modes):
        n=2*(h+1);a=n+1+(n-1)/kappa;b=n+1-(n-1)/kappa
        D[1+2*h:3+2*h,1+2*h:3+2*h]=G/R*np.array([[a,b],[b,a]])
    L=np.full(1+2*modes,np.pi*R/4);L[0]*=2
    return D,L


def matrices(points,cells,boundary,G,K,B,p,sxx,syy,R,modes):
    E,stress=remote(G,K,B,p,sxx,syy);n=len(points);M=np.zeros((1+2*modes,2*n));load=np.zeros(2*n);bulk=np.zeros(2*n)
    q,w=np.polynomial.legendre.leggauss(5)
    for ids in cells:
        for i,xi in enumerate(q):
            for j,eta in enumerate(q):
                N,dN=shape(xi,eta);mapping=points[ids].T@dN;gradient=dN@np.linalg.inv(mapping)
                force=gradient@stress.T*w[i]*w[j]*np.linalg.det(mapping)
                for a,idx in enumerate(ids):bulk[2*idx:2*idx+2]+=force[a]
    for tag,ids1 in boundary:
        # Total remote traction acts on all actual exterior faces. Symmetry
        # reactions have zero work only on their constrained components.
        ids=np.array(ids1)-1;xy=points[ids]
        for z,weight in zip(q,w):
            N=np.array([z*(z-1)/2,z*(z+1)/2,1-z*z]);tangent=np.array([z-.5,z+.5,-2*z])@xy
            ds=np.linalg.norm(tangent);normal=np.array([tangent[1],-tangent[0]])/ds;pos=N@xy
            if tag!=4:continue
            r=np.linalg.norm(pos);er=pos/r;et=np.array([-er[1],er[0]]);theta=np.arctan2(pos[1],pos[0])
            basis=np.zeros((2,1+2*modes));basis[:,0]=er
            for h in range(modes):
                k=2*(h+1);basis[:,1+2*h]=er*np.cos(k*theta);basis[:,2+2*h]=et*np.sin(k*theta)
            circle=R*np.dot(pos,normal)/(r*r)
            for a,idx in enumerate(ids):
                M[:,2*idx:2*idx+2]+=weight*ds*circle*N[a]*basis.T
                load[2*idx:2*idx+2]+=weight*ds*N[a]*(stress@normal)
    constrained=np.zeros(2*n,dtype=bool);constrained[0::2]=abs(points[:,0])<1e-10;constrained[1::2]=abs(points[:,1])<1e-10
    return E,M,load,bulk,constrained


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--name',required=True);args=parser.parse_args()
    target=Path('validation/evidence/reference-model')/(args.name+'.json');runtime=Path('.agent-runtime/reference-model/wilson-landis')/args.name
    assert not target.exists() and not runtime.exists();runtime.mkdir(parents=True)
    G,lam,B,p,sx,sy=sp.symbols('G lambda B p sx sy',real=True)
    em=(sx+sy+2*B*p)/(4*(lam+G));ed=(sx-sy)/(4*G)
    assert sp.simplify(2*G*(em+ed)+2*lam*em-B*p-sx)==0
    assert sp.simplify(2*G*(em-ed)+2*lam*em-B*p-sy)==0
    rng=np.random.default_rng(4107);records=[];negative=[];bindings={}
    for subdivisions in [2,4,8]:
        mesh=runtime/f'n{subdivisions}.msh';points,cells,boundary=quarter_disk(mesh,cells=subdivisions,radial_cells=2*subdivisions);bindings[str(mesh)]=sha(mesh)
        for gi,ki,bi in [(.375,.625,.01),(2.,5.,.82)]:
            for pi,sxx,syy in [(1e-3,0.,0.),(1e-3,2e-4,-1e-4),(-1e-3,-2e-4,1e-4)]:
                E,M,load,bulk,constrained=matrices(points,cells,boundary,gi,ki,bi,pi,sxx,syy,16.,4)
                D,L=stiffness(gi,ki,16.,4);far=(points@E.T).ravel();bfar=M@far
                # The affine field is exactly representable on the actual
                # Q2 geometry, so the modal perturbation is identically zero.
                patch=bulk-load;scale=max(np.linalg.norm(bulk[~constrained]),abs(bi*pi)*16,1e-20)
                patch_error=float(np.linalg.norm(patch[~constrained])/scale);assert patch_error<2e-12,patch_error
                trace=far+1e-3*np.column_stack([np.sin(points[:,0]/16),np.sin(points[:,1]/16)]).ravel()
                amplitudes=(M@(trace-far))/L
                perturbation_energy=.5*amplitudes@(L*(D@amplitudes))
                assert perturbation_energy>=0
                direction=rng.normal(size=len(trace))*1e-3;direction[constrained]=0
                dc=rng.normal(size=len(amplitudes))*1e-4;c=amplitudes+dc
                def potential(u,coeff):return coeff@D@(M@u-bfar)-.5*coeff@(L*(D@coeff))-u@load
                predicted=direction@(M.T@D@c-load)+dc@D@(M@trace-bfar-L*c)
                eps=1e-5;observed=(potential(trace+eps*direction,c+eps*dc)-potential(trace-eps*direction,c-eps*dc))/(2*eps)
                fd_error=float(abs(observed-predicted)/max(abs(predicted),1e-12));assert fd_error<2e-8,fd_error
                E_rate,_=remote(gi,ki,bi,2e-3,-1e-4,3e-4);far_rate=(points@E_rate.T).ravel()
                velocity=far_rate+direction;cdot=(M@(velocity-far_rate))/L
                power=velocity@(M.T@D@amplitudes-load)
                expected=amplitudes@(L*(D@cdot))+amplitudes@D@(M@far_rate)-velocity@load
                work_error=float(abs(power-expected)/max(abs(power),1e-12));assert work_error<2e-12,work_error
                omitted_pressure_lift=np.linalg.norm((M.T@D@(bfar/L))[~constrained])/scale
                omitted_remote_stress=np.linalg.norm(bulk[~constrained])/scale
                if sxx==syy==0:negative.append(float(omitted_pressure_lift));assert omitted_pressure_lift>1e-3
                records.append(dict(core_subdivisions=subdivisions,cells=len(cells),G=gi,K=ki,B=bi,pressure=pi,stress_xx=sxx,stress_yy=syy,
                    affine_patch_relative_defect=patch_error,potential_gradient_FD_relative_defect=fd_error,
                    loaded_power_relative_defect=work_error,perturbation_energy=float(perturbation_energy),
                    omitted_particular_field_patch_defect=float(omitted_pressure_lift),omitted_remote_total_traction_patch_defect=float(omitted_remote_stress)))
    bindings[str(Path(__file__))]=sha(__file__);bindings[str(Path(__file__).with_name('circular_mesh.py'))]=sha(Path(__file__).with_name('circular_mesh.py'))
    target.write_text(json.dumps(dict(scope=__doc__,symbolic_plane_stress_relation_exact=True,records=records,
        minimum_omitted_uniform_pressure_lift_defect=min(negative),passed=True,
        limitations=['Independent exterior reference only.','No compiled finite interior, fluid mass, nonlinear propagation or source-data selection is verified.'],bindings=bindings),indent=2)+'\n')
    print(target,max(r['potential_gradient_FD_relative_defect'] for r in records))


if __name__=='__main__':main()
