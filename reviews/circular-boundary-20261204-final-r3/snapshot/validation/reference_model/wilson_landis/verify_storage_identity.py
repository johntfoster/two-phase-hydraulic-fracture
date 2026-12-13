"""Exact intact storage, undrained modulus and consolidation source identities."""
from pathlib import Path
import hashlib
import json

import sympy as sp

from consolidation import parameters


def main():
    nu, B, phi, K, cf, kappa, viscosity = sp.symbols('nu B phi K cf kappa viscosity')
    G=3*K*(1-2*nu)/(2*(1+nu))
    storage=(B-phi)*(1-B)/K+phi*cf
    Ku=K+B**2/storage
    nuu=(3*Ku-2*G)/(2*(3*Ku+G))
    source_nuu=(3*nu*phi*(cf*K-1)+B**2*(1-2*nu)+3*B*nu*(1+phi))/(3*phi*(cf*K-1)-B**2*(1-2*nu)+3*B*(1+phi))
    diffusivity=kappa/(viscosity*(storage+B**2/(K+4*G/3)))
    source_diffusivity=2*kappa*G*(1-nu)*(source_nuu-nu)/(viscosity*B**2*(1-2*nu)**2*(1-source_nuu))
    initial_pressure=B/(storage*(Ku+4*G/3))
    source_initial_pressure=(source_nuu-nu)/(B*(1-2*nu)*(1-source_nuu))
    identities={
        'undrained_poisson_ratio_Eq4_7':sp.factor(nuu-source_nuu),
        'consolidation_diffusivity_Eq4_6':sp.factor(diffusivity-source_diffusivity),
        'initial_undrained_pressure_Eq4_6':sp.factor(initial_pressure-source_initial_pressure)}
    assert all(value==0 for value in identities.values()),identities
    par=parameters()
    probes=[]
    for name,nuv,Bv,phiv,Kv,cfv in [
            ('Figure4_effective_storage_calibration',.22,.45,.1,par['K'],1/par['Kfluid']),
            ('KGD_positive_porosity',.25,.02,.01,.625,0.),
            ('Figure5_static',.25,.01,.001,.625,0.),
            ('merger_compressibility_Eprime_unit',.25,.45,.1,.625,.01364),
            ('merger_compressibility_sigma0_unit',.25,.45,.1,.625,.01364/(.9375e-6)**.5)]:
        values={nu:nuv,B:Bv,phi:phiv,K:Kv,cf:cfv,kappa:1.,viscosity:1.}
        S=float(storage.subs(values));assert S>0
        probes.append(dict(case=name,storage=S,undrained_bulk=float(Ku.subs(values)),
                           undrained_poisson=float(nuu.subs(values)),
                           source_undrained_poisson=float(source_nuu.subs(values)),
                           source_formula_difference=float((nuu-source_nuu).subs(values))))
    pdf=Path('references/pdfs/wilson-landis-2016-phase-field-modeling-hydraulic-fracture-journal.pdf')
    result=dict(scope='Exact intact single-solid/single-fluid algebraic identities; no finite-damage, evolving-fracture or all-figure agreement claim',
                equations=['ct-reference-wl-parameter-map','ct-native-wl-limit-storage'],
                source_locations=['Wilson–Landis Eq.(2.53), journal p274','Wilson–Landis Eqs.(4.6)–(4.7), journal p280'],
                source_pdf_sha256=hashlib.sha256(pdf.read_bytes()).hexdigest(),
                normalized_intrinsic_compressibility='cf=1/K_f; source Section4.2 convention, with reference density one in these fixtures',
                storage_expression=str(storage),undrained_bulk_expression=str(Ku),
                exact_symbolic_differences={key:str(value) for key,value in identities.items()},probes=probes,
                interpretation='The source Eq4.7 is the ordinary undrained Biot modulus formula after substituting its Eq2.53. The intact storage conversion agrees exactly; remaining benchmark differences require their separately recorded finite-strain, damage, geometry, flow and discretization checks.',
                driver_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    Path('validation/evidence/reference-model/wilson-landis-intact-storage-identities.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
