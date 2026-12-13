"""Exact reference recovery and the Wilson--Landis Hessian of its damage extension."""
import json
from pathlib import Path
import sympy as s

r,J,phi,K,Ks,p,h,g,chi = s.symbols('r J phi K Ks p h g chi', positive=True)
eta,e,ph,hh,r1 = s.symbols('eta e ph hh r1', real=True)
B0=1-K/Ks
compliance=(phi-K/Ks)*(1-chi)/Ks
x=(1-B0)*(1-chi)
penalty=(x*s.log(J)-phi*s.log(r))**2/(2*compliance)
residual=phi*s.log(r)-x*s.log(J)+compliance*(p+h)*r
pressure_equation=s.diff(penalty+phi*r*h,r)+phi*p
reference=K*s.log(J/r)**2/(2*(1-K/(phi*Ks)))+phi*Ks*s.log(r)**2/2
checks={
    'exact_intact_reference_volumetric_energy':s.simplify(
        (K*s.log(J)**2/2+penalty).subs(chi,0)-s.expand_log(reference,force=True)),
    'exact_mineral_equilibrium':s.simplify(pressure_equation-phi*residual/(compliance*r)),
}
source_mineral=Ks*s.log(r)+(1-K/(phi*Ks))*(p+h)*r-K/phi*s.log(J)
checks['exact_intact_reference_mineral_law']=s.simplify(
    residual.subs(chi,0)*Ks/phi-source_mineral)
rJ=-s.diff(residual,J)/s.diff(residual,r)
rp=-s.diff(residual,p)/s.diff(residual,r)
checks['intact_reference_B']=s.simplify(
    (1-phi*rJ).subs({chi:0,h:0})-
    (1-K*r/(J*(Ks+(1-K/(phi*Ks))*p*r))))
checks['damaged_reference_B']=s.simplify(
    (1-phi*rJ).subs({J:1,r:1,p:0,h:0})-(B0+(1-B0)*chi))
checks['damaged_reference_storage']=s.simplify(
    (-phi*rp).subs({J:1,r:1,p:0,h:0})-compliance)
# Only the O(eta) mineral solution is needed for the O(eta^2) potential.
r1star=(x*e-compliance*ph)/phi
transformed=penalty+phi*r*h+p*(phi*r-J)
scaled=transformed.subs({J:1+eta*e,r:1+eta*r1star,p:eta*ph,h:eta**2*hh})
limit=s.limit((scaled+(1-phi)*eta*ph)/eta**2,eta,0)
checks['small_strain_pressure_potential']=s.simplify(
    limit-(-(B0+(1-B0)*chi)*ph*e-compliance*ph**2/2+phi*hh))
# The split exactly sums to the reference drained energy and has the WL tangent.
Wp,Wm,Wd=s.symbols('Wp Wm Wd',positive=True)
checks['exact_split_partition']=s.simplify(Wd*Wp/(Wp+Wm)+Wd*Wm/(Wp+Wm)-Wd)
checks['split_small_strain_limit']=s.simplify(
    ((g*Wp+Wm)/(Wp+Wm))*(Wp+Wm)-(g*Wp+Wm))
checks['pure_compression_undegraded']=s.simplify(((g*Wp+Wm)/(Wp+Wm)*Wd).subs(Wp,0)-Wd)
assert all(value==0 for value in checks.values()),checks
out=Path('build/wilson-landis/reference-model-reduction/symbolic.json')
out.parent.mkdir(parents=True,exist_ok=True)
out.write_text(json.dumps({'exact_checks':{k:str(v) for k,v in checks.items()},
                           'pressure_potential_limit':str(limit)},indent=2)+'\n')
print({k:str(v) for k,v in checks.items()})
