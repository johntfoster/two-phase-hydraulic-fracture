"""Independent QUAD9 reference geometry and one-solid single-water reconstruction."""
from pathlib import Path
import json
import hashlib
import sys

import numpy as np
from netCDF4 import Dataset, chartostring

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from model import Data
from batched_pressure_potential import evaluate


def basis(xi, eta):
    xi, eta = np.broadcast_arrays(np.atleast_1d(xi), np.atleast_1d(eta))
    def one(s):
        return np.stack([s*(s-1)/2,s*(s+1)/2,1-s*s],axis=-1), np.stack([s-.5,s+.5,-2*s],axis=-1)
    a, da = one(xi); b, db = one(eta)
    positions = [(0,0),(1,0),(1,1),(0,1),(2,0),(1,2),(2,1),(0,2),(2,2)]
    N = np.stack([a[...,i]*b[...,j] for i,j in positions],axis=-1)
    G = np.stack([np.stack([da[...,i]*b[...,j],a[...,i]*db[...,j]],axis=-1)
                  for i,j in positions],axis=-2)
    P = np.stack([(1-xi)*(1-eta),(1+xi)*(1-eta),(1+xi)*(1+eta),(1-xi)*(1+eta)],axis=-1)/4
    B = np.stack([np.stack(v,axis=-1) for v in [(-(1-eta),-(1-xi)),
        (1-eta,-(1+xi)),(1+eta,1+xi),(-(1+eta),1-xi)]],axis=-2)/4
    return N,G,P,B


class Fields:
    def __init__(self, case, allow_failed_prefix=False):
        self.receipt_path = Path('validation/evidence/reference-model')/(case+'.json')
        self.receipt = json.loads(self.receipt_path.read_text())
        assert self.receipt['exit_code']==0 or allow_failed_prefix, \
            'A failed execution needs explicit accepted-prefix diagnostic scope.'
        self.p = p = self.receipt['parameters']
        assert p['material_interface']=='one_solid_s_g_w' and p['water_bulk']==0
        assert p.get('printed_trace') and p.get('apparent_viscosity_geometry')=='source_Q1_vertex_reconstruction', \
            'This auditor requires the named printed-trace/corner-viscosity comparison branch.'
        self.exodus = Path('build/reference-model/wilson-landis')/(case+'.e')
        with Dataset(self.exodus) as f:
            assert f['connect1'].elem_type=='QUAD9'
            self.conn = np.asarray(f['connect1'][:],dtype=int)-1
            self.points = np.column_stack([np.asarray(f['coordx'][:]),np.asarray(f['coordy'][:])])
            names = list(chartostring(f['name_nod_var'][:]))
            self.nodal = {n:np.asarray(f[f'vals_nod_var{names.index(n)+1}'][:])
                          for n in ['ux','uy','qx','qy','d','pw']}
            enames = list(chartostring(f['name_elem_var'][:]))
            self.cell = {n:np.asarray(f[f'vals_elem_var{enames.index(n)+1}eb1'][:])
                         for n in ['pressure_cell','water_mass_cell','cell_h']}
            gnames = list(chartostring(f['name_glo_var'][:]))
            self.global_values = dict(zip(gnames,np.asarray(f['vals_glo_var'][:]).T))
            self.times = np.asarray(f['time_whole'][:])
        if self.receipt['exit_code']!=0:
            assert len(self.times)>1 and self.p['stage']=='coupled_loading'
            assert np.max(abs(self.times-np.array([float(r['time']) for r in self.receipt['history']])))<1e-12
            assert hashlib.sha256(self.exodus.read_bytes()).hexdigest()==self.receipt['bindings'][str(self.exodus)]
        self.X = self.points[self.conn]
        self.u = np.stack([self.nodal[n][:,self.conn] for n in ['ux','uy']],axis=-1)
        self.q = np.stack([self.nodal[n][:,self.conn] for n in ['qx','qy']],axis=-1)
        self.h = np.min(np.stack([np.linalg.norm(self.X[:,i]-self.X[:,j],axis=-1)
                                  for i in range(4) for j in range(i)],axis=-1),axis=-1)
        assert np.max(abs(self.h-self.cell['cell_h']))<1e-11
        self.data = Data(G=np.array([p['G'],0.]),K=np.array([p['K'],0.]),Ks=np.array([p['K_s'],1.]),
            phi0=np.array([p['reference_solid_fraction'],0.]),rho0=np.ones(4),fluid_bulk=np.zeros(2),
            Gc=np.array([p['Gc']/p['reference_solid_fraction'],0.]),ell=np.full(2,p['ell_s']),
            shape=np.full(2,1.01),capillary_offset=0.,capillary_curvature=0.)
        current = self.X[None,:,:4]+self.u[:,:,:4]
        cross = lambda a,b:a[...,0]*b[...,1]-a[...,1]*b[...,0]
        area = lambda v:.5*np.sum(cross(v,np.roll(v,-1,axis=-2)),axis=-1)
        def corners(v):
            bottom,right=v[...,1,:]-v[...,0,:],v[...,2,:]-v[...,3,:]
            left,top=v[...,3,:]-v[...,0,:],v[...,2,:]-v[...,1,:]
            return np.stack([cross(bottom,left),cross(bottom,top),cross(right,top),cross(right,left)],axis=-1)
        ref=corners(self.X[:,:4]);cur=corners(current)
        assert np.min(ref)>0 and np.min(cur)>0
        self.stretch=.7*area(current)/area(self.X[:,:4])+.3*np.max(cur/ref,axis=-1)

    def state(self, k, elements, xi, eta, material=False, mobility=False, heating=False):
        e=np.atleast_1d(elements)
        xi,eta=np.broadcast_arrays(np.broadcast_to(xi,e.shape),np.broadcast_to(eta,e.shape))
        N,G,P,B=basis(xi,eta)
        jac=np.einsum('eni,enj->eij',self.X[e],G)
        det=np.linalg.det(jac);assert np.min(det)>0
        inverse_jac=np.linalg.inv(jac)
        gradient=G@inverse_jac;gp=B@inverse_jac
        F=np.broadcast_to(np.eye(3),(len(e),3,3)).copy()
        F[:,:2,:2]+=np.einsum('eni,enj->eij',self.u[k,e],gradient)
        inverse=np.linalg.inv(F);J=np.linalg.det(F);assert np.min(J)>0
        d=np.einsum('en,en->e',P,self.nodal['d'][k,self.conn[e,:4]])
        grad_d=np.zeros((len(e),3));grad_d[:,:2]=np.einsum('enj,en->ej',gp,self.nodal['d'][k,self.conn[e,:4]])
        pressure=np.einsum('en,en->e',P,self.nodal['pw'][k,self.conn[e,:4]])+self.cell['pressure_cell'][k,e]
        q=np.zeros((len(e),3));q[:,:2]=np.einsum('en,eni->ei',N,self.q[k,e])
        W=J[:,None]*np.einsum('eij,ej->ei',inverse,q)
        value=dict(N=N,G=gradient,P=P,B=gp,reference_jacobian=jac,reference_det=det,F=F,
                   inverse=inverse,J=J,d=d,grad_d=grad_d,pressure=pressure,q=q,W=W)
        if material or heating:
            value.update(evaluate(F,d,grad_d,pressure,self.data))
        if mobility or heating:
            stretch=self.stretch[k,e];cutoff=self.p['cutoff_stretch']
            limited=np.maximum(stretch,cutoff);scale=limited/(limited-1)
            opening,critical=stretch-1,cutoff-1
            transition=(stretch>1)&(opening<2*critical)
            scale=np.where(transition,(opening**2+4*cutoff*critical)/(opening**2+4*critical**2),scale)
            np.divide(stretch,opening,out=scale,where=(stretch>1)&~transition)
            mu=self.p['viscosity']*scale**3
            drag=(1-d)**self.p['darcy_exponent']*self.p['viscosity']/self.p['permeability']
            if mobility:
                metric=np.swapaxes(inverse,-1,-2)@np.diag([1.,1.,0.])@inverse/self.h[e,None,None]**2
                resistance=np.eye(3)*drag[:,None,None]+(d*d*mu)[:,None,None]*(
                    np.eye(3)*np.trace(metric,axis1=-2,axis2=-1)[:,None,None]+2*metric/3)
                value['mobility']=J[:,None,None]*(inverse@np.linalg.solve(resistance,np.swapaxes(inverse,-1,-2)))
            if heating:
                dt=self.times[k]-self.times[k-1]
                gradq=np.zeros_like(F);gradvs=np.zeros_like(F)
                gradq[:,:2,:2]=np.einsum('eni,enj->eij',self.q[k,e],gradient)
                gradvs[:,:2,:2]=np.einsum('eni,enj->eij',(self.u[k,e]-self.u[k-1,e])/dt,gradient)
                rate=(gradq+value['pore_fraction'][:,None,None]*gradvs)@inverse
                dilation=np.trace(rate,axis1=-2,axis2=-1)
                dev=(rate+np.swapaxes(rate,-1,-2))/2-np.eye(3)*dilation[:,None,None]/3
                value['heating']=J*(drag*np.sum(q*q,axis=-1)+d*d*mu*(
                    2*np.sum(dev*dev,axis=(-2,-1))+dilation*dilation/3))
        return value


def edge_point(side,s):
    return [(s,-1.),(1.,s),(-s,1.),(-1.,-s)][side]
