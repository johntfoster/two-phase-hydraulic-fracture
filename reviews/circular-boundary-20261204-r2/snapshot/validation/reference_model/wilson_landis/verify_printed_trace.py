"""Variations, work and principal symbol of the printed source trace term."""
from pathlib import Path
import hashlib
import json

import sympy as sp


def main():
    weight,phi=sp.symbols('weight phi',positive=True)
    Q=sp.Matrix(3,3,sp.symbols('Q0:9'))
    V=sp.Matrix(3,3,sp.symbols('V0:9'))
    A=Q+phi*V
    rate=weight*sp.trace(A)**2/6
    tau=weight*sp.trace(A)*sp.eye(3)/3
    for i in range(3):
        for j in range(3):
            assert sp.expand(sp.diff(rate,Q[i,j])-tau[i,j])==0
            assert sp.expand(sp.diff(rate,V[i,j])-phi*tau[i,j])==0
    power=sum(sp.diff(rate,Q[i,j])*Q[i,j]+sp.diff(rate,V[i,j])*V[i,j]
              for i in range(3) for j in range(3))
    assert sp.expand(power-2*rate)==0
    symmetric=(A+A.T)/2
    dev=symmetric-sp.trace(A)*sp.eye(3)/3
    full_stress=2*weight*dev+tau
    assert all(sp.expand(x)==0 for x in full_stress-weight*(A+A.T-sp.trace(A)*sp.eye(3)/3))

    F=sp.Matrix([[sp.Rational(6,5),sp.Rational(1,10),0],
                 [0,sp.Rational(11,10),sp.Rational(1,20)],
                 [0,0,sp.Rational(9,10)]])
    transformed=(Q+phi*V)*F.inv()
    reference_rate=F.det()*weight*sp.trace(transformed)**2/6
    piola=F.det()*weight*sp.trace(transformed)*F.inv().T/3
    for i in range(3):
        for j in range(3):
            assert sp.expand(sp.diff(reference_rate,Q[i,j])-piola[i,j])==0
            assert sp.expand(sp.diff(reference_rate,V[i,j])-phi*piola[i,j])==0

    q=sp.Matrix(sp.symbols('q0:3'));k=sp.Matrix(sp.symbols('k0:3'))
    gradient=q*k.T;symmetric=(gradient+gradient.T)/2
    dev=symmetric-sp.trace(gradient)*sp.eye(3)/3
    full_rate=weight*(sum(c*c for c in dev)+sp.trace(gradient)**2/6)
    symbol=sp.hessian(full_rate,list(q))
    expected=weight*((k.dot(k))*sp.eye(3)+sp.Rational(2,3)*k*k.T)
    assert all(sp.expand(x)==0 for x in symbol-expected)

    vf=sp.Matrix(sp.symbols('vf0:3'));vs=sp.Matrix(sp.symbols('vs0:3'))
    gradphi=sp.Matrix(sp.symbols('dphi0:3'));Gf=sp.Matrix(3,3,sp.symbols('Gf0:9'))
    combined=phi*Gf+(vf-vs)*gradphi.T
    physical_rate=weight*sp.trace(combined)**2/6
    scalar_stress=weight*sp.trace(combined)/3
    for i in range(3):
        assert sp.expand(sp.diff(physical_rate,vf[i])-scalar_stress*gradphi[i])==0
        assert sp.expand(sp.diff(physical_rate,vs[i])+scalar_stress*gradphi[i])==0
    physical_power=sum(sp.diff(physical_rate,Gf[i,j])*Gf[i,j] for i in range(3) for j in range(3))
    physical_power+=sum(sp.diff(physical_rate,vf[i])*vf[i]+sp.diff(physical_rate,vs[i])*vs[i] for i in range(3))
    assert sp.expand(physical_power-2*physical_rate)==0

    source=Path('references/pdfs/wilson-landis-2016-phase-field-modeling-hydraulic-fracture-journal.pdf')
    result=dict(scope='Exact symbolic audit of the printed one-third trace benchmark addition; no compiled implementation or new trajectory is claimed',
                source_pdf_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                source_equations=['Wilson–Landis Eq2.60','Wilson–Landis Eq2.63'],
                manuscript_equations=['printed-wl-bulk-rate','printed-wl-bulk-stress','printed-wl-bulk-heating','printed-wl-eg-pressure-weight'],
                checks=['relative-flux and skeleton-rate variations','printed one-third trace stress recovered',
                        'reference Piola pullback in nonorthogonal three-dimensional deformation',
                        'aggregate viscous power equals twice the rate potential',
                        'principal symbol longitudinal coefficient5/3 and unchanged transverse coefficient',
                        'variable-fraction paired forces cancel in aggregate work'],
                all_symbolic_differences='exact zero',
                active_intrinsic_closure_changed=False,existing_legacy_deviatoric_option_changed=False,
                driver_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    Path('validation/evidence/reference-model/printed-wilson-landis-trace-symbolic.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
