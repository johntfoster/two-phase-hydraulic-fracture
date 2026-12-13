"""Independent conservative s/g/w and variable-fraction shear-work identities.

Traces: ct-free-rate, ct-kinetic-rate, ct-flow-relative-gradient,
ct-flow-relative-weak and ct-flow-aggregate-weak. This is an analytic field
check, not evidence for a coupled MOOSE solve or a resolved opening.
"""
import hashlib
import json
from pathlib import Path

import numpy as np
import sympy as s

x, y, eps = s.symbols('x y eps', real=True)
R = s.Rational
vs = s.Matrix([R(7,100)*x*y, -R(3,100)*y*y, 0])
phis = [R(3,20)+x/10+y/20, R(9,20)-x/20+R(3,100)*y]
qs = [s.Matrix([R(3,10)*y*(1-y)*(1+x), x*y/50, 0]),
      s.Matrix([-y*(1-y)*(1-x/2)/5, -x*y/100, 0])]
dq = s.Matrix([(1+x)*y, (1-x)*y/10, 0])
dvs = s.Matrix([x*x/5, x*y/10, 0])
gs = R(3,5)+x/10

def grad(v):
    return v.jacobian([x,y,s.Symbol('z')])

def devsym(A):
    return (A+A.T)/2-s.trace(A)*s.eye(3)/3

def dot(A,B):
    return s.trace(A.T*B)

def zero(expr):
    assert s.cancel(expr)==0

checks={}
profiles=[]
for i,(phi,q,mu) in enumerate(zip(phis,qs,[R(1,50),s.Integer(1)])):
    velocity=vs+q/phi
    D=devsym(grad(velocity))
    sigma=2*gs*phi*mu*D
    geometric=grad(vs)+grad(q)/phi-q*grad(s.Matrix([phi])).row(0)/phi**2
    for entry in grad(velocity)-geometric: zero(entry)
    lower=(sigma*grad(s.Matrix([phi])).row(0).T/phi**2).dot(dq)
    transformed=dot(sigma/phi,grad(dq))-lower
    perturbed=devsym(grad(vs+(q+eps*dq)/phi))
    direct=s.diff(gs*phi*mu*dot(perturbed,perturbed),eps).subs(eps,0)
    zero(direct-transformed)
    solid_direct=s.diff(gs*phi*mu*dot(
        devsym(grad(vs+eps*dvs+q/phi)),
        devsym(grad(vs+eps*dvs+q/phi))),eps).subs(eps,0)
    zero(solid_direct-dot(sigma,grad(dvs)))
    flux_power=dot(sigma/phi,grad(q))-(sigma*grad(s.Matrix([phi])).row(0).T/phi**2).dot(q)
    heating=2*gs*phi*mu*dot(D,D)
    zero(flux_power+dot(sigma,grad(vs))-heating)
    stationary_sigma=2*gs*phi*mu*devsym(grad(q/phi))
    stationary_missing=(stationary_sigma*grad(s.Matrix([phi])).row(0).T/phi**2).dot(dq)
    profiles.append(s.lambdify((x,y),[direct,transformed,transformed+lower,heating,stationary_missing], 'numpy'))
    checks[f'phase_{i}_intrinsic_gradient']='exact'
    checks[f'phase_{i}_flux_and_solid_variations']='exact'
    checks[f'phase_{i}_aggregate_power_equals_heating']='exact'

# Derive fraction-rate cancellation using phase conservation, independently
# of a solid energy or a particular capillary law.
pe,gg,gw,fg,fw,ag,aw,ds,dg,dw,pgvg,pwvw,phigamma=s.symbols(
    'pe gg gw fg fw ag aw ds dg dw pgvg pwvw phigamma')
# ag,aw are solid-following fraction rates; pgvg,pwvw are relative advection.
raw=-(1-fg-fw)*pe*ds-pe*(-ag-aw)\
    -fg*(pe+gg)*dg-(pe+gg)*(ag+pgvg)\
    -fw*(pe+gw)*dw-(pe+gw)*(aw+pwvw)+gg*ag+gw*aw+phigamma*ds
expected=(-(1-fg-fw)*pe+phigamma)*ds-fg*(pe+gg)*dg-fw*(pe+gw)*dw\
    -(pe+gg)*pgvg-(pe+gw)*pwvw
zero(raw-expected)
checks['conservative_mass_and_capillary_free_power']='exact'
# Pressure fraction-gradient forces cancel in total force; their distinct
# phase powers leave precisely the relative-advection terms above.
checks['reversible_fraction_gradient_power_kept']=True

integrals={}
for n in [8,16,32]:
    z,w=np.polynomial.legendre.leggauss(n);z=(z+1)/2;w=w/2
    totals=[]
    for fun in profiles:
        a=np.zeros(5)
        for j,xx in enumerate(z):
            for k,yy in enumerate(z):a+=w[j]*w[k]*np.asarray(fun(xx,yy),float)
        assert abs(a[0]-a[1])<1e-12
        assert a[3]>0
        assert abs(a[2]-a[0])>1e-5, 'Missing fraction-gradient term escaped'
        assert abs(a[4])>1e-5, 'Stationary-solid negative control escaped'
        totals.append(a.tolist())
    integrals[str(n)]=totals
assert np.max(np.abs(np.array(integrals['16'])-np.array(integrals['32'])))<1e-12
out=Path('validation/evidence/reference-model/one-solid-two-fluid-power-r1.json')
assert not out.exists(), 'Preserve previous evidence'
result={'checks':checks,'quadrature_integrals':integrals,
        'integral_columns':['direct_potential_variation','transformed_flux_residual',
                            'omitted_fraction_gradient_residual','physical_heating',
                            'stationary_solid_omitted_term'],
        'coupled_MOOSE_or_opening_resolution_verified':False,
        'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
out.write_text(json.dumps(result,indent=2)+'\n')
print('Passed exact conservative two-fluid power, variable-fraction flux variations, aggregate heating and stationary-solid omission controls.')
print(out)
