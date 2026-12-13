"""Current-section flow profiles with explicit finite grain compliance.

Use the qualified implicit mineral root for phase fractions. The retained
geometry, intrinsic velocities, quadrature and localization definitions stay
unchanged. Opening candidates and conditional slit diagnostics retain their
original limitations; no fitted aperture or clipping is introduced.
"""
from pathlib import Path
import argparse
import hashlib
import json
import sys

import measure_intrinsic_flow_profiles as workflow
from damaged_grain_reference import evaluate

BASE_RECONSTRUCT = workflow.reconstruct


def reconstruct(*values, beta_s):
    def state(F, damage, gradient, pressure, saturation, data):
        if not 0 <= saturation <= 1:
            raise ValueError('Inadmissible reconstructed saturation.')
        result=evaluate(F,damage,gradient,pressure,saturation,data,beta_s)
        if result['pore']<=0:
            raise ValueError('Inadmissible reconstructed pore volume.')
        result['pw']=pressure
        return result
    previous=workflow.evaluate
    workflow.evaluate=state
    try:
        return BASE_RECONSTRUCT(*values)
    finally:
        workflow.evaluate=previous


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('case');p.add_argument('--opening',required=True);p.add_argument('--name',required=True);a=p.parse_args()
    E=Path('validation/evidence/reference-model');receipt=E/(a.case+'.json');run=json.loads(receipt.read_text());params=run['parameters']
    assert run['exit_code']==0 and run['all_ranks_library_verified']
    choice=params['grain_compliance_choice'];assert choice in ['zero','physical']
    beta=params['beta_s'];assert beta==params['material']['beta_s']==(1/params['material']['K_s'] if choice=='physical' else 0.)
    sha=lambda path:hashlib.sha256(Path(path).read_bytes()).hexdigest()
    for path,digest in run['bindings'].items():assert sha(path)==digest,path
    controls=[E/'finite-grain-compliance-field-reference-r1.json',E/'compliant-intrinsic-flow-reconstruction-r1.json']
    for control in controls:
        record=json.loads(control.read_text());assert record['passed']
        for path,digest in record['bindings'].items():assert sha(path)==digest,path
    target=E/(a.name+'.json');assert not target.exists()
    workflow.reconstruct=lambda *values:reconstruct(*values,beta_s=beta)
    sys.argv=[sys.argv[0],a.case,'--opening',a.opening,'--name',a.name];workflow.main()
    result=json.loads(target.read_text())
    paths=[Path(__file__),Path(__file__).with_name('damaged_grain_reference.py'),*controls]
    result.update(compliance_profile_scope=__doc__,beta_s=beta,grain_compliance_choice=choice,
                  reconstruction_control=str(controls[-1]),flow_closure='phase-volume-weighted intrinsic Newtonian shear',
                  opening_resolution_item9='outstanding')
    result['bindings'].update({str(path):sha(path) for path in paths})
    target.write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':main()
