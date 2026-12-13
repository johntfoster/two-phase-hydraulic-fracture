"""Constant-pressure momentum quadrature on an unchanged saved fracture state.

Hold fractions and deformation fixed, replace the momentum pressure by one,
and assemble its original volume/fraction-face terms. On homogeneous outer
tests the exact pressure force is zero. This diagnoses quadrature, not a
new solve, physical flow, or a constitutive-pressure replacement.
"""
from pathlib import Path
import argparse,hashlib,json
import numpy as np
from model import Data
from verify_prepared_intrinsic_transfer import read
from transverse_mesh import rectangular_layout,reference_shapes
from intrinsic_fraction_gradient import fractions_and_gradient,rectangle_shape_hessians


class Reconstruction:
    def __init__(self,case,state=-1):
        self.receipt=Path('validation/evidence/reference-model')/(case+'.json')
        self.run=json.loads(self.receipt.read_text());p=self.run['parameters'];m=p['material']
        assert self.run['exit_code']==0 and p['material_interface']=='one_solid_s_g_w' and p['gas']==0 and not p['matched']
        self.field=Path('build/reference-model')/(case+'.e');self.saved=read(self.field)
        s=self.saved;self.X=s['points'][s['conn']];self.layout=rectangular_layout(self.X)
        self.k=state if state>=0 else len(s['times'])+state;assert self.k>0
        self.u=np.stack([s['nod']['ux'][:,s['conn']],s['nod']['uy'][:,s['conn']]],axis=-1)
        self.d=s['nod']['d'][:,s['conn'][:,:4]]
        self.pw=s['nod']['pw'][:,s['conn'][:,:4]]+s['cell']['pressure_cell'][:,:,None]
        self.S=s['nod']['sg'][:,s['conn'][:,:4]]
        if 'saturation_cell' in s['cell']:self.S+=s['cell']['saturation_cell'][:,:,None]
        self.data=Data(G=np.array([m['G'],0.]),K=np.array([m['K'],0.]),Ks=np.array([m['K_s'],1.]),
            phi0=np.array([m['reference_solid_fraction'],0.]),rho0=np.array([m['reference_density'][0],1.,*m['reference_density'][1:]]),
            fluid_bulk=np.array([p.get('gas_bulk',1.),p['water_bulk']]),Gc=np.array([m['toughness'],0.]),
            ell=np.array([m['length'],1.]),shape=np.array([m['degradation_shape'],1.01]),
            capillary_offset=p.get('capillary_offset',0.),capillary_curvature=p['capillary_curvature'])

    def point(self,ids,xi,eta):
        ids=np.asarray(ids);n=len(ids);k=self.k
        # Unit reference rectangle supplies parameter-space basis derivatives.
        unit=np.array([[0,0],[2,0],[2,2],[0,2],[1,0],[2,1],[1,2],[0,1],[1,1]],float)
        N,G,P,B,_=reference_shapes(unit,xi,eta)
        widths=self.layout['widths'][ids];heights=self.layout['heights'][ids]
        scale=2/np.column_stack([widths,heights]);G=G[None]*scale[:,None,:];B=B[None]*scale[:,None,:]
        u=self.u[k,ids];damage=self.d[k,ids]
        F=np.broadcast_to(np.eye(3),(n,3,3)).copy();F[:,:2,:2]+=np.einsum('eni,enj->eij',u,G)
        d=damage@P;grad=np.zeros((n,3));grad[:,:2]=np.einsum('en,enj->ej',damage,B)
        H,Hd=rectangle_shape_hessians(xi,eta,widths,heights)
        Fgradient=np.zeros((n,3,3,3));Fgradient[:,:2]=np.einsum('eni,enjk->eijk',u,H)
        dhessian=np.einsum('en,enjk->ejk',damage,Hd)
        gradp=np.zeros((n,3));gradS=np.zeros((n,3))
        gradp[:,:2]=np.einsum('en,enj->ej',self.pw[k,ids],B)
        gradS[:,:2]=np.einsum('en,enj->ej',self.S[k,ids],B)
        exact=fractions_and_gradient(F,d,grad,self.pw[k,ids]@P,self.S[k,ids]@P,Fgradient,dhessian,gradp,gradS,self.data)
        inverse=np.linalg.inv(F);J=np.linalg.det(F)
        assert np.all(exact['fractions'][:,1]>0)
        return dict(N=N,G=G,F=F,J=J,inverse=inverse,phi=exact['fractions'][:,1],gradphi=exact['spatial_fraction_gradient'][:,1,:2])

    def scalar_control(self):
        ids=np.unique(np.r_[0,len(self.X)//2,len(self.X)-1,np.argmin(abs(self.X[:,0,0]-3)+abs(self.X[:,0,1]-3))])
        maximum=0.
        for xi,eta in [(.27,-.31),(1.,.55)]:
            batched=self.point(ids,xi,eta)
            for i,e in enumerate(ids):
                N,G,P,B,_=reference_shapes(self.X[e],xi,eta);u=self.u[self.k,e];d=self.d[self.k,e]
                F=np.eye(3);F[:2,:2]+=u.T@G
                H,Hd=rectangle_shape_hessians(xi,eta,self.layout['widths'][e],self.layout['heights'][e])
                Fgradient=np.zeros((3,3,3));Fgradient[:2]=np.einsum('ni,njk->ijk',u,H)
                exact=fractions_and_gradient(F,P@d,np.r_[B.T@d,0.],P@self.pw[self.k,e],P@self.S[self.k,e],Fgradient,
                    np.einsum('n,njk->jk',d,Hd),np.r_[B.T@self.pw[self.k,e],0.],np.r_[B.T@self.S[self.k,e],0.],self.data)
                maximum=max(maximum,float(np.max(abs(batched['F'][i]-F))),float(abs(batched['phi'][i]-exact['fractions'][1])),
                    float(np.max(abs(batched['gradphi'][i]-exact['spatial_fraction_gradient'][1,:2]))))
        assert maximum<2e-10,maximum
        return maximum

    def assemble(self,order):
        nodes,weights=np.polynomial.legendre.leggauss(order);count=len(self.X);ids=np.arange(count)
        residual=np.zeros((len(self.saved['points']),2));conn=self.saved['conn']
        for xi,wx in zip(nodes,weights):
            for eta,wy in zip(nodes,weights):
                p=self.point(ids,xi,eta)
                Gsp=np.einsum('eni,eij->enj',p['G'],p['inverse'][:,:2,:2])
                local=-(wx*wy*self.layout['areas']/4*p['J'])[:,None,None]*(p['phi'][:,None,None]*Gsp+p['N'][None,:,None]*p['gradphi'][:,None,:])
                np.add.at(residual,conn.ravel(),local.reshape(-1,2))
        for axis in [0,1]:
            pairs=[(e,self.layout['grid'][key]) for (i,j),e in self.layout['grid'].items()
                if (key:=((i+1,j) if axis==0 else (i,j+1))) in self.layout['grid']]
            if not pairs:continue
            left,right=np.asarray(pairs).T;edge=self.layout['heights'][left] if axis==0 else self.layout['widths'][left]
            for z,weight in zip(nodes,weights):
                l=self.point(left,1,z) if axis==0 else self.point(left,z,1)
                r=self.point(right,-1,z) if axis==0 else self.point(right,z,-1)
                normal=.5*(l['J'][:,None]*l['inverse'][:,axis,:2]+r['J'][:,None]*r['inverse'][:,axis,:2])
                force=-(edge*weight/2*(r['phi']-l['phi']))[:,None]*normal
                for e,side in [(left,l),(right,r)]:
                    np.add.at(residual,conn[e].ravel(),(.5*force[:,None,:]*side['N'][None,:,None]).reshape(-1,2))
        boundary=np.any((abs(self.saved['points'])<1e-12)|(abs(self.saved['points']-6)<1e-12),axis=1)
        k=self.k;dt=self.saved['times'][k]-self.saved['times'][k-1]
        relative=np.stack([self.saved['nod']['vwx'][k],self.saved['nod']['vwy'][k]],axis=-1)
        relative-=np.stack([self.saved['nod']['ux'][k]-self.saved['nod']['ux'][k-1],self.saved['nod']['uy'][k]-self.saved['nod']['uy'][k-1]],axis=-1)/dt
        mean=float(np.sum(self.layout['areas']*self.pw[k].mean(axis=1))/sum(self.layout['areas']))
        return dict(quadrature_points_per_axis=order,maximum_free_velocity_row_pressure_force_per_unit_pressure=float(np.max(abs(residual[~boundary]))),
            free_velocity_row_pressure_force_l2_per_unit_pressure=float(np.linalg.norm(residual[~boundary])),reference_mean_pressure=mean,
            constant_mean_pressure_power_on_actual_relative_velocity=float(mean*np.sum(residual*relative)),
            maximum_raw_outer_relative_velocity=float(np.max(abs(relative[boundary]))))


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('case');p.add_argument('--name',required=True);a=p.parse_args()
    out=Path('validation/evidence/reference-model')/(a.name+'.json');assert not out.exists()
    reconstruction=Reconstruction(a.case);control=reconstruction.scalar_control()
    records=[reconstruction.assemble(order) for order in [3,4,5]]
    paths=[Path(__file__),reconstruction.receipt,reconstruction.field,Path(__file__).with_name('model.py'),
        Path(__file__).with_name('intrinsic_fraction_gradient.py'),Path(__file__).with_name('transverse_mesh.py'),Path(__file__).with_name('verify_prepared_intrinsic_transfer.py')]
    out.write_text(json.dumps(dict(scope=__doc__,case=a.case,state_time=float(reconstruction.saved['times'][reconstruction.k]),
        scalar_vs_batched_reconstruction_maximum_error=control,records=records,fields_or_pressure_terms_changed=False,
        new_coupled_flow_or_propagation_verified=False,bindings={str(path):hashlib.sha256(path.read_bytes()).hexdigest() for path in paths}),indent=2)+'\n');print(out,records)


if __name__=='__main__':main()
