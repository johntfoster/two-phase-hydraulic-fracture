"""Independent pressure-gradient, pressure-jump and exterior weak work.

Reference QUAD9 rectangles carry a continuous quadratic deformation and
velocity test, CG1 plus P0 pressure and saturation, and the active finite
mineral law. Fractions use independently bracketed scalar roots. No fraction
gradient or displacement Hessian enters this pressure evaluation.
"""
import numpy as np

from batched_bracketed_compliant_reference import evaluate
from transverse_mesh import reference_shapes, rectangular_layout


class Reference:
    def __init__(self, points, data, beta_s, quadrature_points=4):
        self.X=np.asarray(points,dtype=float)
        assert self.X.ndim==3 and self.X.shape[1:]==(9,2)
        assert data.phi0[1]==0 and data.mass is None and beta_s>=0
        self.data,self.beta=data,beta_s
        self.layout=rectangular_layout(self.X)
        self.nodes,self.weights=np.polynomial.legendre.leggauss(quadrature_points)
        self.cache={}

    def geometry(self,xi,eta,elements):
        key=float(xi),float(eta)
        if key not in self.cache:
            shapes=[reference_shapes(X,xi,eta) for X in self.X]
            self.cache[key]=(shapes[0][0],np.array([s[1] for s in shapes]),shapes[0][2],
                np.array([s[3] for s in shapes]),np.array([s[4] for s in shapes]))
        N,G,P,B,det=self.cache[key]
        return N,G[elements],P,B[elements],det[elements]

    def work(self,u,damage,pw,pressure_cell,sg,saturation_cell,tests):
        """Return weak pressure work against the supplied phase velocity tests."""
        u,damage,pw,pressure_cell,sg,saturation_cell=map(np.asarray,
            (u,damage,pw,pressure_cell,sg,saturation_cell))
        count=len(self.X);all_elements=np.arange(count)
        assert u.shape==(count,9,2) and damage.shape==pw.shape==sg.shape==(count,4)
        assert pressure_cell.shape==saturation_cell.shape==(count,)
        assert set(tests) in ({'w'},{'g'},{'g','w'})
        assert all(np.asarray(v).shape==(count,9,2) for v in tests.values())
        terms={a:dict(volume=0.,pressure_jump_face=0.,exterior=0.) for a in tests}
        cofactor_jump=test_jump=continuous_pressure_jump=0.
        def state(elements,xi,eta):
            N,G,P,B,det=self.geometry(xi,eta,elements)
            F=np.broadcast_to(np.eye(3),(len(elements),3,3)).copy()
            F[:,:2,:2]+=np.einsum('eni,enj->eij',u[elements],G)
            grad_d=np.zeros((len(elements),3))
            grad_d[:,:2]=np.einsum('en,enj->ej',damage[elements],B)
            pressure=pw[elements]@P+pressure_cell[elements]
            S=sg[elements]@P+saturation_cell[elements]
            values=evaluate(F,damage[elements]@P,grad_d,pressure,S,self.data,self.beta,include_energy=False)
            # In plane strain the normal cofactor follows directly from F.
            # This avoids multiplying separately rounded J and inverse values.
            cofactor=np.zeros_like(F)
            cofactor[:,0,0]=F[:,1,1];cofactor[:,0,1]=-F[:,1,0]
            cofactor[:,1,0]=-F[:,0,1];cofactor[:,1,1]=F[:,0,0]
            cofactor[:,2,2]=F[:,0,0]*F[:,1,1]-F[:,0,1]*F[:,1,0]
            gradpw=np.zeros((len(elements),3));gradS=gradpw.copy()
            gradpw[:,:2]=np.einsum('en,enj->ej',pw[elements],B)
            gradS[:,:2]=np.einsum('en,enj->ej',sg[elements],B)
            result=dict(cofactor=cofactor,det=det,cg_pressure=pw[elements]@P,
                        cg_saturation=sg[elements]@P)
            for a in tests:
                index=0 if a=='g' else 1
                phi=values['fractions'][:,index]
                assert np.all(phi>0)
                test=np.zeros((len(elements),3))
                test[:,:2]=np.einsum('n,eni->ei',N,np.asarray(tests[a])[elements])
                result[a]=dict(phi=phi,test=test,
                    pressure=values['pg' if a=='g' else 'pw'],
                    gradient=gradpw+(self.data.capillary_curvature*gradS if a=='g' else 0.),
                    enrichment=pressure_cell[elements]+(self.data.capillary_curvature*saturation_cell[elements] if a=='g' else 0.))
            return result
        for xi,wx in zip(self.nodes,self.weights):
            for eta,wy in zip(self.nodes,self.weights):
                r=state(all_elements,xi,eta)
                for a in tests:
                    force=r[a]['phi'][:,None]*np.einsum('eij,ej->ei',r['cofactor'],r[a]['gradient'])
                    terms[a]['volume']+=float(np.sum(wx*wy*r['det']*np.sum(force*r[a]['test'],axis=-1)))
        grid=self.layout['grid']
        for axis in (0,1):
            pairs=[(left,grid[key]) for (i,j),left in grid.items()
                if (key:=(i+(axis==0),j+(axis==1))) in grid]
            if not pairs:continue
            left,right=np.array(pairs,dtype=int).T
            edge=self.layout['heights' if axis==0 else 'widths'][left]
            normal=np.eye(3)[axis]
            for z,w in zip(self.nodes,self.weights):
                l=state(left,1 if axis==0 else z,z if axis==0 else 1)
                r=state(right,-1 if axis==0 else z,z if axis==0 else -1)
                ln=l['cofactor']@normal;rn=r['cofactor']@normal
                cofactor_jump=max(cofactor_jump,float(np.max(abs(ln-rn))))
                continuous_pressure_jump=max(continuous_pressure_jump,
                    float(np.max(abs(l['cg_pressure']-r['cg_pressure']))),
                    float(np.max(abs(l['cg_saturation']-r['cg_saturation']))))
                for a in tests:
                    test_jump=max(test_jump,float(np.max(abs(l[a]['test']-r[a]['test']))))
                    jump=l[a]['enrichment']-r[a]['enrichment']
                    average_phi=(l[a]['phi']+r[a]['phi'])/2
                    dot=np.sum((ln+rn)/2*(l[a]['test']+r[a]['test'])/2,axis=-1)
                    terms[a]['pressure_jump_face']-=float(np.sum(edge*w/2*average_phi*jump*dot))
        for axis in (0,1):
            for side in (-1,1):
                boundary=[e for (i,j),e in grid.items()
                    if (i+side*(axis==0),j+side*(axis==1)) not in grid]
                elements=np.array(boundary,dtype=int)
                if not len(elements):continue
                edge=self.layout['heights' if axis==0 else 'widths'][elements]
                normal=side*np.eye(3)[axis]
                for z,w in zip(self.nodes,self.weights):
                    r=state(elements,side if axis==0 else z,z if axis==0 else side)
                    cn=r['cofactor']@normal
                    for a in tests:
                        terms[a]['exterior']-=float(np.sum(edge*w/2*r[a]['phi']*r[a]['pressure']*
                            np.sum(cn*r[a]['test'],axis=-1)))
        assert max(cofactor_jump,test_jump,continuous_pressure_jump)<1e-11
        totals={key:sum(v[key] for v in terms.values()) for key in ('volume','pressure_jump_face','exterior')}
        return dict(per_phase=terms,**totals,total=sum(totals.values()),
            maximum_normal_cofactor_jump=cofactor_jump,maximum_velocity_test_jump=test_jump,
            maximum_continuous_pressure_or_saturation_jump=continuous_pressure_jump)
