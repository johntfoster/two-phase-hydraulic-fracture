#!/usr/bin/env python3
"""Independent symbolic forcing of the implemented one-dimensional full equations."""
from pathlib import Path
import sympy as s
from generate_homogeneous import NAMES
x,t=s.symbols('x t',real=True)
F,d,q=s.symbols('F d q',positive=True)
m=s.symbols('m0:4',positive=True);phi=s.symbols('phi0:4',positive=True)
r0=list(map(s.Rational,['2','3','.8','1.2']));kg=[10,12,4,8];mu=list(map(s.Rational,['1.4','.9']));bulk=list(map(s.Rational,['2.6','1.8']))
nu=list(map(s.Rational,['-1','.8','0','.2']))
fields=[s.Rational('.1')*x+s.Rational('.025')*x*x+s.Rational('.02')*t*x,
 s.Rational('.03')+s.Rational('.02')*x+s.Rational('.01')*t,
 s.Rational('.06')-s.Rational('.015')*x+s.Rational('.02')*t,
 -s.Rational('.01')+s.Rational('.01')*x+s.Rational('.015')*t]
fields+=[a+b*x+s.Rational('.01')*t for a,b in zip(map(s.Rational,['.8','.9','.22','.31']),map(s.Rational,['.03','-.02','.01','.015']))]
fields+=[a+b*x for a,b in zip(map(s.Rational,['.3','.25','.2','.25']),map(s.Rational,['.01','-.005','.003','-.008']))]
fields+=[s.Rational('.2')+s.Rational('.03')*x,s.Rational('.7')+s.Rational('.04')*x,s.Rational('.6')-s.Rational('.02')*x,
 s.Rational('.02')*x+s.Rational('.01')*x*x+s.Rational('.005')*t,
 s.Rational('.2')+s.Rational('.05')*s.cos(s.pi*x)+s.Rational('.01')*t,
 s.Rational('.005')+s.Rational('.001')*x]
subs={F:1+s.diff(fields[0],x),d:fields[16],q:s.diff(fields[16],x),**dict(zip(m,fields[4:8])),**dict(zip(phi,fields[8:12]))}
def expr(v): return s.sstr(v.evalf(17)).replace('**','^')
def generate(model):
 c=m[1]/(m[0]+m[1]);z=q/F
 E=sum(m[i]*kg[i]/r0[i]*(s.log(m[i]/(F*phi[i]*r0[i]))+F*phi[i]*r0[i]/m[i]-1) for i in range(4))
 for i in range(2):
  k=[s.Rational('.015'),s.Rational('.025')][i] if model==1 else s.Rational('.02')+s.Rational('.01')*c
  G=[s.Rational('.7'),s.Rational('1.1')][i] if model==1 else s.Rational('.7')+s.Rational('.55')*c-s.Rational('.15')*c*c
  ell=[s.Rational('.18'),s.Rational('.27')][i] if model==1 else s.Rational('.18')+s.Rational('.09')*c
  g=k+(1-k)*(1-d)**2
  W=mu[i]*(F**(-s.Rational(2,3))*(F*F+2)-3)/2+bulk[i]*s.log(F)**2/2
  E+=m[i]*g*W/r0[i]+F*phi[i]*G*(d*d/(2*ell)+ell*z*z/2)
 E+=F*(s.Rational('.3')*(phi[2]+phi[3])+s.Rational('.8')*phi[2]*phi[3]/(phi[2]+phi[3]))
 P=s.diff(E,F).subs(subs);Y=s.diff(E,d).subs(subs);Xi=s.diff(E,q).subs(subs)
 chem=[s.diff(E,mi).subs(subs) for mi in m]
 Fr=subs[F];v=fields[1:4];mass=fields[4:8];ph=fields[8:12];rate=fields[17]
 acc=[s.diff(vv,t)+(vv-v[0])/Fr*s.diff(vv,x) for vv in v]
 R=[s.diff(fields[0],t)-v[0],sum(mass[i]*acc[0 if i<2 else i-1]+Fr*nu[i]*rate*v[0 if i<2 else i-1] for i in range(4))-s.diff(P,x)]
 for i in [2,3]:
  vv=v[i-1];R+=[mass[i]*acc[i-1]+ph[i]*s.diff(fields[13 if i==2 else 14],x)+Fr*(vv-v[0])-Fr*nu[i]*rate*(s.diff(fields[15],x)/Fr-vv)]
 for i in range(4):
  R+=[s.diff(mass[i],t)-Fr*nu[i]*rate+(s.diff(mass[i]/Fr*(v[i-1]-v[0]),x) if i>=2 else 0)]
 R += [s.diff(E,pi).subs(subs)+Fr*fields[12] for pi in phi]
 R += [sum(ph)-1,fields[13]-kg[2]*(mass[2]/(Fr*ph[2]*r0[2])-1),fields[14]-kg[3]*(mass[3]/(Fr*ph[3]*r0[3])-1)]
 R += [s.diff(fields[15],t)-v[0]**2/2,Y+s.Rational('.6')*s.diff(fields[16],t)-s.diff(Xi,x)]
 delta=[0,0]+[(vv-v[0])*(s.diff(fields[15],x)/Fr-v[0])-(vv-v[0])**2/2 for vv in v[1:]]
 R += [rate+s.Rational('.08')*sum(nu[i]*(chem[i]+delta[i]) for i in range(4))]
 out='[Mesh]\n type = GeneratedMesh\n dim = 1\n nx = 4\n[]\n[GlobalParams]\n'
 out+=''.join(f' {n} = {n}\n' for n in NAMES)+" nu = '-1 .8 0 .2'\n kinetic = .08\n beta = .6\n[]\n"
 out+='[Variables]\n'+''.join(f' [{n}]\n []\n' for n in NAMES)+'[]\n[Functions]\n'
 for i,n in enumerate(NAMES):
  for prefix,value in [('exact',fields[i]),('load',R[i])]:
   out+=f" [{prefix}_{n}]\n  type = ParsedFunction\n  expression = '{expr(value)}'\n []\n"
 out+='[]\n[ICs]\n'+''.join(f' [init_{n}]\n  type = FunctionIC\n  variable = {n}\n  function = exact_{n}\n []\n' for n in NAMES)+'[]\n'
 out+=f'[Materials]\n [energy]\n  type = FourPhaseEnergy1D\n  model = {model}\n []\n[]\n[Kernels]\n'
 out+=''.join(f' [row_{n}]\n  type = FourPhaseRow1D\n  variable = {n}\n  row = {i}\n  forcing = load_{n}\n []\n' for i,n in enumerate(NAMES))+'[]\n[BCs]\n'
 out+=''.join(f" [bc_{n}]\n  type = FunctionDirichletBC\n  variable = {n}\n  boundary = 'left right'\n  function = exact_{n}\n []\n" for n in NAMES)+'[]\n[Postprocessors]\n'
 out+=''.join(f' [error_{n}]\n  type = ElementL2Error\n  variable = {n}\n  function = exact_{n}\n []\n' for n in NAMES)+'[]\n'
 out+="[Executioner]\n type = Transient\n solve_type = NEWTON\n scheme = implicit-euler\n dt = .001\n end_time = .01\n nl_abs_tol = 1e-11\n nl_rel_tol = 1e-11\n l_tol = 1e-12\n petsc_options_iname = '-pc_type -pc_factor_mat_solver_type'\n petsc_options_value = 'lu mumps'\n[]\n[Outputs]\n csv = true\n[]\n"
 Path(__file__).with_name(f'mms_model{model}.i').write_text(out)
 return E,subs
if __name__=='__main__':
 for model in [1,2]:generate(model)
