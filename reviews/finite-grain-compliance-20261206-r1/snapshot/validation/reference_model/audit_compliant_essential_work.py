"""Finite-compliance essential-test work with an explicit boundary lift.

Retain the raw exact-zero audit and the existing residual and absolute-lift
work gates. No state fields are clipped. The qualified mineral field reader
supplies the same beta_s to every part of the independent lift calculation.
"""
from pathlib import Path
import argparse
import hashlib
import json
import sys

import essential_boundary_work as lift
import verify_intrinsic_essential_work as audit
from damaged_grain_reference import evaluate
from damaged_grain_field_reference import directional, fractions_and_gradient


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('case');p.add_argument('--mechanical',required=True);p.add_argument('--name',required=True)
    p.add_argument('--control',default='essential-boundary-work-controls-r3')
    a=p.parse_args();E=Path('validation/evidence/reference-model');out=E/(a.name+'.json');assert not out.exists()
    run=json.loads((E/(a.case+'.json')).read_text());beta=run['parameters']['beta_s']
    control=E/'finite-grain-compliance-field-reference-r1.json';qualified=json.loads(control.read_text());assert qualified['passed']
    sha=lambda path:hashlib.sha256(Path(path).read_bytes()).hexdigest()
    for path,digest in qualified['bindings'].items():assert sha(path)==digest,path
    def scalar(F,d,q,pw,S,data):
        state=evaluate(F,d,q,pw,S,data,beta);state['pw']=pw;return state
    lift.evaluate=scalar
    lift.directional=lambda *values:directional(*values,beta_s=beta)
    lift.fractions_and_gradient=lambda *values:fractions_and_gradient(*values,beta_s=beta)
    base_name=a.name+'-bound-lift';base=E/(base_name+'.json')
    sys.argv=[sys.argv[0],a.case,'--mechanical',a.mechanical,'--name',base_name,'--control',a.control]
    audit.main()
    result=json.loads(base.read_text());assert result['passed']
    paths=[Path(__file__),base,control,Path(__file__).with_name('damaged_grain_reference.py'),Path(__file__).with_name('damaged_grain_field_reference.py')]
    result.update(compliance_essential_work_scope=__doc__,beta_s=beta)
    result['bindings'].update({str(path):sha(path) for path in paths})
    out.write_text(json.dumps(result,indent=2)+'\n');print(out,result['passed'],flush=True)


if __name__=='__main__':main()
