"""Discrete essential-test work for the closed rectangular fracture fixture.

Let b be the Q2 nodal extension of the solid BE velocity on the exterior,
zero at every other node. With exactly zero exterior intrinsic fluid velocity,
the homogeneous tests are vs-b and vf-vs+b. Their aggregate residual equals
the raw power residual minus C, where

C = int Psolid:Grad b + sum_f int J[p_f div_x(phi_f b)
    - D_f phi_f^2 (vf-vs).b] + sum_facets {p_f}[phi_f] cof(F)n.b.

The intrinsic viscous terms cancel in C. The pressure facet sign follows
from testing the existing centered fraction lift with -b. All state fields
remain raw; only the virtual test is decomposed. No constitutive change.
"""
import copy
import sys
from pathlib import Path
import numpy as np
from model import Data, evaluate
from transverse_mesh import reference_shapes, rectangular_layout
from intrinsic_fraction_gradient import fractions_and_gradient, rectangle_shape_hessians
sys.path.insert(0,str(Path(__file__).resolve().parent/'wilson_landis'))
from pressure_potential_direction import directional


def test_lift(X, velocity):
    boundary = np.any((abs(X)<1e-12) | (abs(X-6)<1e-12), axis=-1)
    return np.where(boundary[..., None], velocity, 0.)


def pressure_lift_volume(J, pressure, phi, spatial_fraction_gradient, b, spatial_gradient_b):
    return J*pressure*(phi*np.trace(spatial_gradient_b)+np.dot(spatial_fraction_gradient, b))


def pressure_lift_face(pressure_left, pressure_right, phi_left, phi_right, cofactor_normal, b):
    return .5*(pressure_left+pressure_right)*(phi_right-phi_left)*np.dot(cofactor_normal, b)


def work(X, u, old_u, damage, pw, saturation, velocity, dt, parameters):
    m = parameters['material']
    phases = ['g','w'] if parameters['gas'] else ['w']
    indices = [0,1] if parameters['gas'] else [1]
    data = Data(G=np.array([m['G'],0.]), K=np.array([m['K'],0.]), Ks=np.array([m['K_s'],1.]),
        phi0=np.array([m['reference_solid_fraction'],0.]),
        rho0=np.array([m['reference_density'][0],1.,*m['reference_density'][1:]]),
        fluid_bulk=np.array([parameters.get('gas_bulk',1.),parameters['water_bulk']]),
        Gc=np.array([m['toughness'],0.]),ell=np.array([m['length'],1.]),
        shape=np.array([m['degradation_shape'],1.01]),
        capillary_offset=parameters.get('capillary_offset',0.),capillary_curvature=parameters['capillary_curvature'])
    mechanical = copy.deepcopy(data)
    mechanical.fluid_bulk=np.zeros(2);mechanical.capillary_offset=mechanical.capillary_curvature=0.
    layout=rectangular_layout(X)
    solid_velocity=(u-old_u)/dt
    lift=test_lift(X,solid_velocity)
    supported=np.flatnonzero(np.any(lift!=0.,axis=(1,2)))
    nodes,weights=np.polynomial.legendre.leggauss({'FIFTH':3,'SEVENTH':4,'NINTH':5}[parameters.get('quadrature_order','FIFTH')])
    material=pressure_volume=drag=pressure_face=0.

    def state(e,xi,eta,gradients=False):
        N,G,P,B,det=reference_shapes(X[e],xi,eta)
        F=np.eye(3);F[:2,:2]+=u[e].T@G
        d=P@damage[e];grad=np.r_[B.T@damage[e],0.]
        pressure=P@pw[e];S=P@saturation[e]
        values=evaluate(F,d,grad,pressure,S,data)
        J=np.linalg.det(F);inverse=np.linalg.inv(F)
        b=np.r_[N@lift[e],0.]
        gb=np.zeros((3,3));gb[:2,:2]=lift[e].T@G
        result=dict(F=F,d=d,gradient=grad,J=J,inverse=inverse,b=b,gb=gb,
            spatial_gb=gb@inverse,det=det,values=values)
        if gradients:
            H,Hd=rectangle_shape_hessians(xi,eta,layout['widths'][e],layout['heights'][e])
            Fgradient=np.zeros((3,3,3));Fgradient[:2]=np.einsum('ni,njk->ijk',u[e],H)
            exact=fractions_and_gradient(F,d,grad,pressure,S,Fgradient,
                np.einsum('n,njk->jk',damage[e],Hd),np.r_[B.T@pw[e],0.],np.r_[B.T@saturation[e],0.],data)
            result['fraction_gradient']=exact['spatial_fraction_gradient']
            result['relative']={f:np.r_[N@(velocity[f][e]-solid_velocity[e]),0.] for f in phases}
            result['saturation']=S
        return result

    for e in supported:
        for xi,wx in zip(nodes,weights):
            for eta,wy in zip(nodes,weights):
                r=state(e,xi,eta,True);weight=wx*wy*r['det']
                material+=weight*float(directional(r['F'][None],np.array([r['d']]),r['gradient'][None],
                    np.array([r['values']['pE']]),mechanical,r['gb'][None],np.zeros(1),np.zeros((1,3)))[0])
                g=-m['degradation_shape']*np.expm1(np.log((m['degradation_shape']-1)/m['degradation_shape'])*(1-r['d'])**2)
                for phase,i in zip(phases,indices):
                    phi=r['values']['fractions'][i]
                    pressure=r['values']['pg' if phase=='g' else 'pw']
                    pressure_volume+=weight*pressure_lift_volume(r['J'],pressure,phi,r['fraction_gradient'][i],r['b'],r['spatial_gb'])
                    sf=r['saturation'] if phase=='g' else 1-r['saturation']
                    mu=m['gas_viscosity'] if phase=='g' else m['water_viscosity']
                    D=g*mu/(m['permeability']*(sf*sf+1e-4))
                    drag-=weight*r['J']*D*phi*phi*np.dot(r['relative'][phase],r['b'])
    support=set(supported)
    for (i,j),left in layout['grid'].items():
        for axis,key in [(0,(i+1,j)),(1,(i,j+1))]:
            if key not in layout['grid']:continue
            right=layout['grid'][key]
            if left not in support and right not in support:continue
            edge=layout['heights'][left] if axis==0 else layout['widths'][left]
            normal=np.eye(3)[axis]
            for z,w in zip(nodes,weights):
                l=state(left,1,z) if axis==0 else state(left,z,1)
                r=state(right,-1,z) if axis==0 else state(right,z,-1)
                cn=(l['J']*l['inverse'].T+r['J']*r['inverse'].T)@normal/2
                for phase,index in zip(phases,indices):
                    keyp='pg' if phase=='g' else 'pw'
                    pressure_face+=edge*w/2*pressure_lift_face(l['values'][keyp],r['values'][keyp],
                        l['values']['fractions'][index],r['values']['fractions'][index],cn,(l['b']+r['b'])/2)
    return dict(material_lift_work=float(material),pressure_volume_lift_work=float(pressure_volume),
        pressure_facet_lift_work=float(pressure_face),negative_drag_lift_work=float(drag),
        essential_test_work=float(material+pressure_volume+pressure_face+drag),
        support_cells=len(supported))
