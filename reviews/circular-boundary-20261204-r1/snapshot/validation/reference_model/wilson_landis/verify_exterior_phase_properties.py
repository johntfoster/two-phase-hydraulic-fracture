"""Parent volume weights versus the active scalar-energy reference tangent."""
from pathlib import Path
import argparse,hashlib,json,sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from model import Data,properties
from exterior_phase_properties import from_reference_data


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def measured(data):
    h=1e-4;I=np.eye(3)
    def P(F,p,i,j):return properties(F,0.,np.zeros(3),p,.25,data)[f'fracture_P{i}{j}']
    plus=I.copy();minus=I.copy();plus[0,1]+=h;minus[0,1]-=h
    G=(P(plus,0.,0,1)-P(minus,0.,0,1))/(2*h)
    K=(P((1+h)*I,0.,0,0)-P((1-h)*I,0.,0,0))/(6*h)
    B=-(P(I,h,0,0)-P(I,-h,0,0))/(2*h)
    return dict(G=float(G),K=float(K),B=float(B))


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--name',required=True);args=parser.parse_args()
    out=Path('validation/evidence/reference-model')/(args.name+'.json');assert not out.exists()
    records=[]
    for phi in [np.array([.7,.2]),np.array([.4,.3]),np.array([.2,.65])]:
        data=Data(phi0=phi,G=phi*np.array([3.,1.7]),K=phi*np.array([8.,4.6]),Ks=np.array([30.,25.]),capillary_offset=0.,capillary_curvature=0.)
        expected=from_reference_data(data);actual=measured(data)
        error=max(abs(actual[k]-expected[k])/max(1.,abs(expected[k])) for k in ['G','K','B'])
        assert error<2e-6,(phi,error,actual,expected)
        omitted=max(abs(sum(expected['intrinsic_G'])-expected['G']),abs(sum(expected['intrinsic_K_dr'])-expected['K']))
        assert omitted>1.
        records.append(dict(case='distinct-intrinsic-phases',actual_phi=phi.tolist(),expected=expected,measured=actual,
            maximum_scaled_defect=error,omitted_phase_weights_modulus_defect=omitted))
    # The parent's weights use the actual phase mass/fraction, not the
    # calibration fraction used to normalize each specific energy.
    data=Data(mass=np.array([.5,1.5]),capillary_offset=0.,capillary_curvature=0.)
    expected=from_reference_data(data);actual=measured(data)
    error=max(abs(actual[k]-expected[k])/max(1.,abs(expected[k])) for k in ['G','K','B']);assert error<2e-6,error
    assert abs(sum(data.G)-expected['G'])>.05
    records.append(dict(case='actual-fractions-differ-from-calibration',expected=expected,measured=actual,
        maximum_scaled_defect=error,bare_calibration_sum_G_defect=float(abs(sum(data.G)-expected['G']))))
    def identical(phi):
        return Data(phi0=np.array(phi),G=np.array(phi)*2.2,K=np.array(phi)*6.6,Ks=np.array([30.,30.]),
            rho0=np.array([2.,2.,.8,1.2]),capillary_offset=0.,capillary_curvature=0.)
    one=from_reference_data(identical([.8,0.]));two=from_reference_data(identical([.3,.5]))
    splitting=max(abs(one[k]-two[k]) for k in ['G','K','B']);assert splitting<2e-15,splitting
    # Reproduce the previously used calibrated G/K/B without changing their
    # reference-volume normalization or the finite constitutive law.
    old=Data(capillary_offset=0.,capillary_curvature=.1);derived=from_reference_data(old)
    calibration=max(abs(derived['G']-sum(old.G)),abs(derived['K']-sum(old.K)),abs(derived['B']-(1-sum(old.K/old.Ks))))
    assert calibration<2e-15,calibration
    paths=[Path(__file__),Path(__file__).with_name('exterior_phase_properties.py'),Path(__file__).parents[1]/'model.py',Path('references/parent-theory/sections/multicomponent_solids.tex')]
    out.write_text(json.dumps(dict(scope=__doc__,passed=True,records=records,splitting_defect=splitting,
        calibrated_existing_data_equivalence_defect=calibration,existing_calibrated_exterior=derived,
        source_labels=['eq:MC_additive_component_stress','eq:MC_phase_biot_split','eq:MC_solid_biot_rollup_coefficient'],
        authority=['eq:active-exterior-parent-aggregation','eq:active-exterior-reference-coefficients','eq:active-exterior-intrinsic-normalization'],
        limitation='Reference tangent/material identity only; no new finite propagation or general prestressed homogenization claim.',bindings={str(p):sha(p) for p in paths}),indent=2)+'\n')
    print(out,max(r['maximum_scaled_defect'] for r in records),calibration,splitting)


if __name__=='__main__':main()
