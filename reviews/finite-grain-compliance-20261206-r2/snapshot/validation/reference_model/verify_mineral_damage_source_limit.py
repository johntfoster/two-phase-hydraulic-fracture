"""Audit intact reference recovery and Wilson--Landis damaged storage.

Traces: ct-reference-mineral-law, ct-native-wl-mineral-equilibrium,
ct-reference-damaged-tangents and ct-full-damage-pore-volume. Local scalar
checks only; no constitutive change, compaction closure or propagation result.
"""
from pathlib import Path
import argparse
import hashlib
import json

import numpy as np

from model import mineral_volume


def state(J, pressure, damage, fracture_density, K, Ks, phi0):
    multiplier = 1-damage*damage*(3-2*damage)
    x = K/Ks*multiplier
    c = (phi0-K/Ks)/Ks*multiplier
    r = mineral_volume(phi0,c*(pressure+fracture_density),x*np.log(J))
    denominator = phi0+c*(pressure+fracture_density)*r
    assert denominator > 0
    drdp = -c*r*r/denominator
    drdJ = x*r/(J*denominator)
    return dict(mineral_volume=r,drdp=drdp,drdJ=drdJ,
                pressure_storage=-phi0*drdp,B=1-phi0*drdJ,
                reference_pore_volume=J-phi0*r,multiplier=multiplier)


def derivative(function, value, step=1e-4):
    return (function(value-2*step)-8*function(value-step)+8*function(value+step)-function(value+2*step))/(12*step)


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--name',required=True)
    args=parser.parse_args();output=Path('validation/evidence/reference-model')/(args.name+'.json')
    assert not output.exists()
    snapshot=Path('reviews/reference-model-reduction-20261203-final-r2/snapshot')
    manifest=json.loads((snapshot.parent/'manifest.json').read_text())
    reference=snapshot/'reference-source/finite_deformation_biot.tex'
    assert hashlib.sha256(reference.read_bytes()).hexdigest()==manifest['reference-source/finite_deformation_biot.tex']
    records=[];derivative_error=reference_error=0.;reference_shortcut_defect=0.
    for K,Ks,phi0 in [(.6,3.,.8),(.6,30.,.8),(.6,3.,.4)]:
        assert 0<K<phi0*Ks
        for damage in [0.,.25,.5,.75,.99,.999,1.]:
            for J,pressure,h in [(.85,-.05,.003),(1.,0.,0.),(1.2,.2,.003)]:
                if damage==0.:h=0.
                value=state(J,pressure,damage,h,K,Ks,phi0)
                numeric_p=derivative(lambda p:state(J,p,damage,h,K,Ks,phi0)['mineral_volume'],pressure)
                numeric_J=derivative(lambda j:state(j,pressure,damage,h,K,Ks,phi0)['mineral_volume'],J)
                error=max(abs(numeric_p-value['drdp']),abs(numeric_J-value['drdJ']))
                derivative_error=max(derivative_error,error);assert error<2e-8
                if damage==0. and h==0.:
                    r=value['mineral_volume']
                    residual=Ks*np.log(r)+(1-K/(phi0*Ks))*pressure*r-K/phi0*np.log(J)
                    reference_error=max(reference_error,abs(residual));assert abs(residual)<1e-11
                if damage==1.:
                    assert value['mineral_volume']==1. and value['drdp']==0. and value['B']==1.
                    assert abs(value['reference_pore_volume']-(J-phi0))<1e-14
                if J==1. and pressure==h==0.:
                    # Wilson--Landis compatibility, with initial porosity 1-phi0.
                    B0=1-K/Ks;inverse_N=(B0-(1-phi0))*(1-B0)/K
                    expected_storage=value['multiplier']*inverse_N
                    assert abs(value['pressure_storage']-expected_storage)<1e-14
                    assert abs(value['B']-(B0+(1-B0)*(1-value['multiplier'])))<1e-14
                records.append(dict(K=K,K_s=Ks,phi_s0=phi0,damage=damage,J=J,
                    pressure=pressure,fracture_density=h,**value,derivative_absolute_defect=error))
        # A constant mineral volume at every damage would violate the intact source.
        reference_shortcut_defect=max(reference_shortcut_defect,abs((1-K/(phi0*Ks))*.2))
    assert reference_shortcut_defect>1e-3
    closure=[]
    for J in [.75,.8,1.,1.2]:
        result=state(J,.1,1.,.003,.6,3.,.8)
        Q=J-.8
        assert result['reference_pore_volume']==Q
        closure.append(dict(J=J,reference_pore_volume=Q,pore_fraction=Q/J,
                            admissible=Q>0,negative_values_retained_without_clipping=True))
    pdf=Path('references/pdfs/wilson-landis-2016-phase-field-modeling-hydraulic-fracture-journal.pdf')
    paths=[Path(__file__),Path(__file__).with_name('model.py'),reference,snapshot/'reference-source/PROVENANCE.txt',pdf]
    output.write_text(json.dumps(dict(scope=__doc__,passed=True,records=records,
        maximum_absolute_root_derivative_defect=derivative_error,
        derivative_absolute_gate=2e-8,vanishing_tangents_not_verified_in_relative_error=True,
        maximum_intact_reference_residual=reference_error,
        unconditional_incompressible_shortcut_rejected=True,shortcut_reference_defect=reference_shortcut_defect,
        fully_damaged_porosity_controls=closure,
        source_locations=dict(wilson_landis='Eq2.52, Eq2.57b and fully fractured discussion on printed page275',
                              finite_reference='verification-mineral-factors, revision9e469c871ccf833287771e447b90761cc5c5ab03'),
        continuum_positivity_or_compaction_closure_verified=False,
        opening_resolution_item9='outstanding',
        bindings={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),indent=2)+'\n')
    print(output,derivative_error,reference_error)


if __name__=='__main__':
    main()
