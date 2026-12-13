"""Independent prescribed-geometry Q2/Q1 flow reference; production remains EG.

Assemble the same finite-domain legacy rate potential and pressure traction
with continuous Q1 pressure. This isolates the flow discretization at fixed
geometry, not the complete published infinite/periodic boundary problem.
"""
from pathlib import Path
import argparse,hashlib,json,sys,warnings
import numpy as np
from netCDF4 import Dataset,chartostring
from scipy.sparse import coo_matrix,bmat
from scipy.sparse.linalg import spsolve,MatrixRankWarning
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from verify_fracture_transport import shapes
from verify_orientation import boundary_tags


def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def solve(name,periodic=False):
    evidence=Path('validation/evidence/reference-model');rp=evidence/(name+'.json');run=json.loads(rp.read_text());p=run['parameters']
    ap=evidence/(name+'-mass-work.json');audit=json.loads(ap.read_text())
    assert run['exit_code']==0 and audit['receipt_sha256']==digest(rp)
    assert audit['relative_energy_balance_defect']<1e-5
    path=Path('build/reference-model/wilson-landis/orientation')/(name+'.e')
    with Dataset(path) as mesh:
        conn=np.asarray(mesh['connect1'][:])-1;coords=np.array([mesh['coordx'][:],mesh['coordy'][:]]).T
        nn=list(chartostring(mesh['name_nod_var'][:]))
        nod={key:np.asarray(mesh[f'vals_nod_var{nn.index(key)+1}'][-1]) for key in ('zero','uy','d')}
    vertices=np.unique(conn[:,:4]);npres=len(vertices);nnode=len(coords)
    pressure_index={node:i for i,node in enumerate(vertices)}
    tags=boundary_tags(Path('.agent-runtime/reference-model/wilson-landis/orientation')/(name+'.msh'))
    kr=[];kc=[];kv=[];br=[];bc=[];bv=[];rhs=np.zeros(2*nnode);fixed=set();flow_vector=np.zeros(2*nnode)
    end_nodes={11:set(),12:set()}
    nodes,weights=np.polynomial.legendre.leggauss(3);eye=np.eye(3)
    def geometry(e,x,y):
        N,G,L,B=shapes(x,y,2.);xy=coords[conn[e]];reference=xy.T@G
        determinant=np.linalg.det(reference);assert determinant>0
        G=G@np.linalg.inv(reference)
        displacement=np.stack([nod['zero'][conn[e]],nod['uy'][conn[e]]],axis=-1)
        F=np.eye(3);F[:2,:2]+=displacement.T@G;J=np.linalg.det(F);assert J>0
        return N,G,L,F,J,determinant
    for e,cell in enumerate(conn):
        dofs=np.r_[cell,cell+nnode];pi=np.array([pressure_index[node] for node in cell[:4]])
        local=np.zeros((18,18));mixed=np.zeros((4,18));flow=np.zeros(18)
        corner=[np.linalg.det(geometry(e,x,y)[3]) for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))]
        stretch=.7*np.linalg.det(geometry(e,0.,0.)[3])+.3*max(corner)
        critical=p['critical_stretch'];scale=max(stretch,critical)/(max(stretch,critical)-1)
        if 1<stretch<2*critical-1:
            opening=stretch-1;scale=(opening**2+4*critical*(critical-1))/(opening**2+4*(critical-1)**2)
        viscosity=scale**3
        for x,wx in zip(nodes,weights):
            for y,wy in zip(nodes,weights):
                N,G,L,F,J,det=geometry(e,x,y);inverse=np.linalg.inv(F);weight=wx*wy*det*J
                spatial=np.c_[G,np.zeros(9)]@inverse
                gradient=np.zeros((18,3,3));gradient[:9,0,:]=spatial;gradient[9:,1,:]=spatial
                trace=np.trace(gradient,axis1=1,axis2=2)
                symmetric=(gradient+gradient.transpose(0,2,1))/2-trace[:,None,None]*eye/3
                damage=L@nod['d'][cell[:4]];drag=(1-damage)**4/1e-14;shear=damage**2*viscosity
                local+=weight*2*shear*np.einsum('iab,jab->ij',symmetric,symmetric)
                if p.get('printed_trace',False):local+=weight*shear/3*np.outer(trace,trace)
                mass=weight*drag*np.outer(N,N);local[:9,:9]+=mass;local[9:,9:]+=mass
                mixed+=weight*np.outer(L,trace)
                flow[:9]+=weight*inverse[0,0]*N;flow[9:]+=weight*inverse[0,1]*N
        kr.extend(np.repeat(dofs,18));kc.extend(np.tile(dofs,18));kv.extend(local.ravel())
        br.extend(np.repeat(pi,18));bc.extend(np.tile(dofs,4));bv.extend(mixed.ravel());flow_vector[dofs]+=flow
        xy=coords[cell]
        for side,local_nodes in enumerate(((0,4,1),(1,5,2),(2,6,3),(3,7,0))):
            a,b=xy[side],xy[(side+1)%4];key=tuple(sorted(tuple(np.round(point,10)) for point in (a,b)))
            tag=tags.get(key)
            if tag in end_nodes:end_nodes[tag].update(int(cell[i]) for i in local_nodes)
            if tag==13:
                for i in local_nodes:fixed.update((int(cell[i]),int(cell[i]+nnode)))
            if tag not in (11,12):continue
            tangent=b-a;length=np.linalg.norm(tangent);normal=np.r_[tangent[1],-tangent[0],0.]/length
            for s,w in zip(nodes,weights):
                x,y=((s,-1),(1,s),(-s,1),(-1,-s))[side]
                N,G,L,F,J,det=geometry(e,x,y);point=N@xy;area=J*np.linalg.solve(F.T,normal)
                traction=point[0]*area # minus reservoir pressure, with p_res=-X_x
                rhs[cell]+=w*length/2*traction[0]*N;rhs[cell+nnode]+=w*length/2*traction[1]*N
    K=coo_matrix((kv,(kr,kc)),shape=(2*nnode,2*nnode)).tocsr()
    B=coo_matrix((bv,(br,bc)),shape=(npres,2*nnode)).tocsr()
    matrix=bmat([[K,-B.T],[-B,None]],format='csr');load=np.r_[flow_vector if periodic else rhs,np.zeros(npres)]
    full_size=len(load);index=np.arange(full_size)
    if periodic:
        primary={tuple(np.round(coords[node],10)):node for node in end_nodes[11]}
        assert len(primary)==len(end_nodes[12])
        canonical=np.arange(full_size)
        for node in end_nodes[12]:
            point=coords[node]-np.array([p['length'],0.]);other=primary[tuple(np.round(point,10))]
            canonical[node]=other;canonical[node+nnode]=other+nnode
            if node in pressure_index:
                canonical[2*nnode+pressure_index[node]]=2*nnode+pressure_index[other]
        _,index=np.unique(canonical,return_inverse=True)
        entries=matrix.tocoo();size=int(index.max())+1
        matrix=coo_matrix((entries.data,(index[entries.row],index[entries.col])),shape=(size,size)).tocsr()
        load=np.bincount(index,weights=load,minlength=size)
        fixed=set(index[np.array(sorted(fixed))])
        fixed.add(int(index[2*nnode])) # fix the constant pressure fluctuation
    free=np.setdiff1d(np.arange(len(load)),np.array(sorted(fixed)))
    reduced_answer=np.zeros(len(load))
    with warnings.catch_warnings():
        warnings.simplefilter('error',MatrixRankWarning);reduced_answer[free]=spsolve(matrix[free][:,free].tocsc(),load[free])
    answer=reduced_answer[index];q=answer[:2*nnode];residual=matrix@reduced_answer-load
    scaled_residual=float(np.linalg.norm(residual[free])/max(np.linalg.norm(load[free]),1e-30))
    pressure_work=float((flow_vector if periodic else rhs)@q);physical=float(q@(K@q));work_defect=abs(physical-pressure_work)/max(abs(pressure_work),1e-30)
    continuity=B@q
    if periodic:continuity=np.bincount(index[2*nnode:],weights=continuity,minlength=len(load))
    mass_residual=float(np.max(abs(continuity)));flow=float(flow_vector@q)/p['length'];poiseuille=p['opening']**3/12
    assert np.isfinite(answer).all() and scaled_residual<1e-6,(scaled_residual,name)
    assert work_defect<1e-6 and mass_residual<1e-12,(work_defect,mass_residual)
    if p['lattice_q']==0:assert abs(flow/poiseuille-1)<1e-3,flow/poiseuille
    result=dict(scope='Independent finite prescribed-geometry Taylor–Hood Q2/Q1 flow reference; no production discretization or solid-law change',case=name,
        pressure_space='Continuous Q1 without constant enrichment or EG numerical flux; pressure multiplier of current divergence',
        boundary='Same closed far walls and prescribed reservoir pressure traction. Natural velocity trace supplies the continuous mass boundary term; no additional pressure-penalty boundary flux.',
        parameters=p,reference_mean_flow=flow,moose_EG_mean_flow=run['mean_reference_flow'],poiseuille=poiseuille,
        reference_relative_poiseuille_error=flow/poiseuille-1,EG_relative_reference_difference=run['mean_reference_flow']/flow-1,
        relative_algebraic_residual=scaled_residual,maximum_Q1_continuity_residual=mass_residual,
        physical_power=physical,reservoir_power=pressure_work,relative_power_defect=work_defect,
        reference_has_elementwise_mass_ledger=False,
        periodic=periodic,
        bindings={str(rp):digest(rp),str(ap):digest(ap),str(path):digest(path)},driver_sha256=digest(Path(__file__)))
    if periodic:
        result['boundary']='Periodic Q2 flux and Q1 pressure fluctuation, closed far walls; prescribed mean reference pressure gradient (-1,0), assembled as its exact Piola volume load. Constant pressure fluctuation fixed at one node.'
        result['scope']='Independent periodic prescribed-geometry Q2/Q1 flow reference; no production discretization or solid-law change'
        result['periodic_pressure_constraint']='Continuity residuals sum the identified periodic pressure test rows, including the dependent gauge row'
    target=evidence/(name+('-taylor-hood-periodic-reference.json' if periodic else '-taylor-hood-reference.json'));target.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2),flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('cases',nargs='+');parser.add_argument('--periodic',action='store_true');args=parser.parse_args()
    for name in args.cases:solve(name,args.periodic)
