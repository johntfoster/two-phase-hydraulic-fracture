"""Fixed-state sensitivity to arithmetic in the published Q1 viscosity estimate.

Compare compiled-order coordinate arithmetic and displacement-increment
arithmetic with high precision. Assemble changes in viscous momentum rows and
pressure-penalty rows at a bound accepted state; do not infer a cause for a
different nonlinear trial state or accept a new trajectory.
"""
from pathlib import Path
import json,hashlib
import numpy as np
import mpmath as mp
from netCDF4 import Dataset,chartostring
import argparse
from audit_circular_native_control import ControlFields
from circular_kgd_fields import edge_point
parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('case');parser.add_argument('--name',required=True);args=parser.parse_args();case=args.case;E=Path('validation/evidence/reference-model');run=json.loads((E/(case+'.json')).read_text());parent=json.loads((E/(run['source_case']+'.json')).read_text());p=parent['parameters'];field=Path('build/reference-model/wilson-landis')/(case+'.e')
with Dataset(field) as f:
 conn=np.asarray(f['connect1'][:],int)[:,:4]-1;X=np.column_stack([np.asarray(f['coordx'][:]),np.asarray(f['coordy'][:])])[conn];names=list(chartostring(f['name_nod_var'][:]));u=np.stack([np.asarray(f['vals_nod_var'+str(names.index(n)+1)][-1])[conn] for n in ['ux','uy']],axis=-1);time=float(f['time_whole'][-1])
def mapping(nodes,xi,eta):
 a=np.array([eta-1,1-eta,eta+1,-eta-1])/4;b=np.array([xi-1,-xi-1,xi+1,1-xi])/4
 return np.stack([sum(nodes[:,i]*a[i] for i in range(4)),sum(nodes[:,i]*b[i] for i in range(4))],axis=-1)
def det(A):return A[:,0,0]*A[:,1,1]-A[:,0,1]*A[:,1,0]
old=[];stable=[];extended=[]
for xi,eta in [(0,0),(-1,-1),(-1,1),(1,-1),(1,1)]:
 A=mapping(X,xi,eta);D=mapping(u,xi,eta);C=mapping(X+u,xi,eta)
 old.append(det(C)/det(A)-1)
 def increment(A,D):return (A[:,0,0]*D[:,1,1]+D[:,0,0]*A[:,1,1]-A[:,0,1]*D[:,1,0]-D[:,0,1]*A[:,1,0]+det(D))/det(A)
 stable.append(increment(A,D));extended.append(increment(mapping(X.astype(np.longdouble),xi,eta),mapping(u.astype(np.longdouble),xi,eta)))
def effective(a):return .7*a[0]+.3*np.max(np.array(a[1:]),axis=0)
o=.7*(old[0]+1)+.3*(np.max(np.array(old[1:]),axis=0)+1)-1;s=effective(stable);g=effective(extended);c=p['cutoff_stretch']-1
# Preserve the input's actual binary cutoff and the printed smooth expression.
def factor(d,dtype=np.longdouble):
 d=np.asarray(d,dtype=dtype);cc=dtype(c);scale=np.where(d<=0,(1+cc)/cc,np.where(d<2*cc,(d*d+4*(1+cc)*cc)/(d*d+4*cc*cc),(1+d)/d));return scale*scale*scale
fo=factor(o,np.float64);fs=factor(s,np.float64);fg=factor(g);relative=abs(fo-fg)/fg;ids=np.argsort(relative)[-5:][::-1];rows=[];mp.mp.dps=70
for e in ids:
 A=mp.matrix([[mp.mpf(float(v)) for v in row] for row in X[e]]);D=mp.matrix([[mp.mpf(float(v)) for v in row] for row in u[e]]);values=[]
 for xi,eta in [(0,0),(-1,-1),(-1,1),(1,-1),(1,1)]:
  B=mp.matrix([[mp.mpf(v)/4 for v in [eta-1,1-eta,eta+1,-eta-1]],[mp.mpf(v)/4 for v in [xi-1,-xi-1,xi+1,1-xi]]]).T
  ref=A.T*B;cur=(A+D).T*B;values.append(mp.det(cur)/mp.det(ref)-1)
 exact=mp.mpf(7)/10*values[0]+mp.mpf(3)/10*max(values[1:]);rows.append(dict(element=int(e),reference_center=X[e].mean(axis=0).tolist(),old_increment=float(o[e]),stable_increment=float(s[e]),extended_increment=str(g[e]),exact_increment=str(exact),old_absolute_increment_error=float(abs(mp.mpf(float(o[e]))-exact)),stable_absolute_increment_error=float(abs(mp.mpf(float(s[e]))-exact)),relative_old_viscosity_factor_error=float(relative[e])))
f=ControlFields(case);k=len(f.times)-1;elements=np.arange(len(f.conn));dv_mu=np.asarray(np.longdouble(p['viscosity'])*fg-np.asarray(p['viscosity']*fo,dtype=np.longdouble),float)
mu_old=p['viscosity']*fo
rq=np.zeros((len(f.points),2));ru=np.zeros_like(rq);rp=np.zeros(len(f.conn));qnodes,qweights=np.polynomial.legendre.leggauss(3)
for xi,wx in zip(qnodes,qweights):
 for eta,wy in zip(qnodes,qweights):
  state=f.state(k,elements,xi,eta,material=True);G=state['G'];inv=state['inverse'];J=state['J'];phi=state['pore_fraction'];dt=f.times[k]-f.times[k-1]
  gradq=np.zeros_like(inv);gradv=np.zeros_like(inv);gradq[:,:2,:2]=np.einsum('eni,enj->eij',f.q[k],G);gradv[:,:2,:2]=np.einsum('eni,enj->eij',(f.u[k]-f.u[k-1])/dt,G)
  rate=(gradq+phi[:,None,None]*gradv)@inv;dilation=np.trace(rate,axis1=-2,axis2=-1);dev=(rate+np.swapaxes(rate,-1,-2))/2-np.eye(3)*dilation[:,None,None]/3
  stress=state['d'][:,None,None]**2*dv_mu[:,None,None]*(2*dev+np.eye(3)*dilation[:,None,None]/3)
  piola=J[:,None,None]*(stress@np.swapaxes(inv,-1,-2));values=wx*wy*state['reference_det'][:,None,None]*np.einsum('eij,enj->eni',piola[:,:2,:2],G)
  np.add.at(rq,f.conn.ravel(),values.reshape(-1,2));np.add.at(ru,f.conn.ravel(),(phi[:,None,None]*values).reshape(-1,2))
pairs={};interior=[]
for e,conn in enumerate(f.conn):
 for side,(a,b) in enumerate([(0,1),(1,2),(2,3),(3,0)]):
  key=tuple(sorted((conn[a],conn[b])))
  if key in pairs:
   left,other=pairs.pop(key);interior.append((left,other,e,side))
  else:pairs[key]=(e,side)
def mobility_change(state,e):
 inv=state['inverse'];metric=np.swapaxes(inv,-1,-2)@np.diag([1.,1.,0.])@inv/f.h[e,None,None]**2
 tensor=np.eye(3)*np.trace(metric,axis1=-2,axis2=-1)[:,None,None]+2*metric/3
 weight=state['d']**2;drag=(1-state['d'])**p['darcy_exponent']*p['viscosity']/p['permeability'];R=np.eye(3)*drag[:,None,None]+(weight*mu_old[e])[:,None,None]*tensor;delta=(weight*dv_mu[e])[:,None,None]*tensor
 eye=np.broadcast_to(np.eye(3),R.shape);inverse_old=np.linalg.solve(R,eye);inverse_new=np.linalg.solve(R+delta,eye)
 return -state['J'][:,None,None]*(inv@inverse_new@delta@inverse_old@np.swapaxes(inv,-1,-2))
for side in range(4):
 for other in range(4):
  selected=np.array([v for v in interior if v[1]==side and v[3]==other],int).reshape(-1,4)
  if not len(selected):continue
  left,right=selected[:,0],selected[:,2]
  for z,w in zip(qnodes,qweights):
   xi,eta=edge_point(side,z);xr,yr=edge_point(other,-z);a=f.state(k,left,xi,eta);b=f.state(k,right,xr,yr)
   tangent=np.einsum('eij,j->ei',a['reference_jacobian'],np.array([(1.,0.),(0.,1.),(-1.,0.),(0.,-1.)][side]));area_vector=np.stack([tangent[:,1],-tangent[:,0]],axis=-1);length=np.linalg.norm(area_vector,axis=-1);normal=np.zeros((len(left),3));normal[:,:2]=area_vector/length[:,None]
   delta_mobility=.5*np.einsum('ei,eij,ej->e',normal,mobility_change(a,left)+mobility_change(b,right),normal);change=w*length*4/np.minimum(f.h[left],f.h[right])*delta_mobility*(a['pressure']-b['pressure'])
   np.add.at(rp,left,change);np.add.at(rp,right,-change)
scales=p['residual_row_scaling'];operator_changes=dict(relative_flux_momentum=float(np.linalg.norm(rq))*scales['qx'],mixture_momentum=float(np.linalg.norm(ru))*scales['ux'],pressure_penalty=float(np.linalg.norm(rp))*scales['pressure_cell'])
operator_changes['combined_unmasked_l2']=float(np.linalg.norm(list(operator_changes.values())))
result=dict(scope=__doc__,compiled_order_weighted_stretch_used=True,scaled_fixed_state_operator_change=operator_changes,unmasked_rows_provide_upper_norm_bound=True,nonlinear_trial_state_cause_established=False,case=case,time=time,bulk_elements=len(f.conn),maximum_old_increment_absolute_error=float(np.max(abs(o-g))),maximum_stable_increment_absolute_error=float(np.max(abs(s-g))),maximum_old_viscosity_factor_relative_error=float(np.max(relative)),maximum_stable_viscosity_factor_relative_error=float(np.max(abs(fs-fg)/fg)),worst_cases=rows,bindings={str(v):hashlib.sha256(v.read_bytes()).hexdigest() for v in [Path(__file__),field,E/(case+'.json'),E/(run['source_case']+'.json'),*ControlFields.dependencies,Path('moose_app/src/materials/ADQ1ApparentViscosityStretch.C'),Path('moose_app/src/materials/ADFractureFluidBalance.C')]})
out=E/(args.name+'.json');assert not out.exists();out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k not in ['bindings','worst_cases']},indent=2));print('worst',rows[0])
