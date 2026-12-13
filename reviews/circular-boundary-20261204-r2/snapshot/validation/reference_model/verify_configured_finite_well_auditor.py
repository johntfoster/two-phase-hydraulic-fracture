"""Regress explicit equivalent-solid material data in the finite-well auditor."""
from pathlib import Path
import argparse
import ast
import hashlib
import json
import numpy as np
from model import Data
from verify_configured_finite_well_transport import audit


def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--evidence-name',required=True);args=parser.parse_args()
    target=Path('validation/evidence/reference-model')/(args.evidence_name+'.json');assert not target.exists()
    old=Path('validation/reference_model/verify_fixed_start_finite_well_transport.py')
    new=Path('validation/reference_model/verify_configured_finite_well_transport.py')
    def function(p):
        return ast.dump(next(v for v in ast.parse(p.read_text()).body if isinstance(v,ast.FunctionDef) and v.name=='phase_masses'),include_attributes=False)
    assert function(old)==function(new)
    source=Path('validation/evidence/reference-model/transient-equivalent-solid-reduction-r2.json')
    records=[]
    for case in json.loads(source.read_text())['cases']:
        data=Data(G=np.array([.3,.3]) if case['split_solids'] else np.array([.6,0.]),
            K=np.array([.6,.6]) if case['split_solids'] else np.array([1.2,0.]),Ks=np.array([3.,3.]),
            phi0=np.array([.4,.4]) if case['split_solids'] else np.array([.8,0.]),rho0=np.ones(4),
            fluid_bulk=np.array([1.,5.]),Gc=np.array([.0025,.0025]),ell=np.array([.5,.5]),
            shape=np.array([1.01,1.01]),capillary_offset=0,capillary_curvature=.02)
        current=audit(case['case'],data);expected=case['ledger'];differences={}
        for key in ['raw_saturation_bounds','independent_constitutive_mass_defect','maximum_numerical_pressure_work','time_integrated_numerical_pressure_work']:
            differences[key]=float(np.max(abs(np.asarray(current[key])-np.asarray(expected[key]))))
        for key in ['global_phase_mass_defects','maximum_element_phase_mass_rate_defects']:
            differences[key]=max(abs(current[key][f]-expected[key][f]) for f in current[key])
        assert max(differences.values())<2e-13
        records.append(dict(case=case['case'],differences=differences))
    target.write_text(json.dumps(dict(scope='Explicit reference constituent data in the existing finite-well fixture; four complete saved-field comparisons. Mineral-root function AST unchanged and acceptance tolerances unchanged. Fixture fluid densities, common degradation shape and flow parameters retained.',records=records,
        bindings={str(p):digest(p) for p in [old,new,source,Path(__file__)]}),indent=2)+'\n')


if __name__=='__main__':main()
