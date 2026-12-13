"""Bind existing independent field audits to the explicit item10 mineral law.

Only reader functions in this process are replaced. Source files and old
receipts remain unchanged. All existing mass/work/admissibility gates remain.
"""
from pathlib import Path
import argparse
import hashlib
import json

import numpy as np
from damaged_grain_reference import evaluate
from damaged_grain_field_reference import directional, fractions_and_gradient


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('case'); p.add_argument('--name', required=True)
    p.add_argument('--mode', choices=['transport', 'mechanical', 'fluid', 'admissibility'], required=True)
    p.add_argument('--mechanical')
    a = p.parse_args()
    evidence = Path('validation/evidence/reference-model')
    out = evidence/(a.name+'.json'); assert not out.exists()
    receipt = evidence/(a.case+'.json'); run = json.loads(receipt.read_text())
    params = run['parameters']; beta = params['beta_s']; material = params['material']
    assert run['exit_code']==0 and run['all_ranks_library_verified']
    assert beta==material['beta_s']==(1/material['K_s'] if params['grain_compliance_choice']=='physical' else 0.)
    control = evidence/'finite-grain-compliance-field-reference-r1.json'
    check = json.loads(control.read_text()); assert check['passed']
    sha = lambda path: hashlib.sha256(Path(path).read_bytes()).hexdigest()
    for name, digest in check['bindings'].items(): assert sha(name)==digest, name
    for name, digest in run['bindings'].items(): assert sha(name)==digest, name
    manifest = Path(params['grain_compliance_manifest'])
    assert sha(manifest)==params['grain_compliance_manifest_sha256']
    paths = [Path(__file__), receipt, control, manifest,
             Path(__file__).with_name('damaged_grain_reference.py'),
             Path(__file__).with_name('damaged_grain_field_reference.py'),
             Path('build/reference-model')/(a.case+'.e')]

    def scalar(F, d, q, pw, S, data):
        state = evaluate(F, d, q, pw, S, data, beta)
        state['pw'] = pw
        # The historical two-solid storage layout has its second slot absent.
        state['solid_phi'] = np.array([state['solid_fraction'], 0.])
        return state

    try:
        if a.mode=='transport':
            import verify_weighted_fracture_transport as audit
            audit.evaluate = scalar
            result = dict(passed=True, **audit.audit(a.case))
        elif a.mode=='mechanical':
            import verify_intrinsic_fracture_mechanical_work as audit
            audit.evaluate = scalar
            audit.directional = lambda *values: directional(*values, beta_s=beta)
            audit.fractions_and_gradient = lambda *values: fractions_and_gradient(*values, beta_s=beta)
            result = audit.audit(a.case)
        elif a.mode=='fluid':
            assert a.mechanical
            import verify_intrinsic_fluid_energy_ledger as audit
            audit.evaluate = scalar
            result = audit.audit(a.case, a.mechanical)
        else:
            import diagnose_compliant_admissibility as audit
            result = audit.diagnose(a.case)
        paths.append(Path(audit.__file__))
        result.update(compliance_audit_scope=__doc__, beta_s=beta,
                      grain_compliance_choice=params['grain_compliance_choice'],
                      compliance_field_reader_control=str(control),
                      opening_resolution_item9='outstanding')
        result['bindings'] = dict(result.get('bindings', {}), **{str(path):sha(path) for path in paths})
    except Exception as error:
        out.write_text(json.dumps(dict(passed=False, case=a.case, beta_s=beta, mode=a.mode,
                                        error=repr(error), bindings={str(path):sha(path) for path in paths}), indent=2)+'\n')
        raise
    out.write_text(json.dumps(result, indent=2)+'\n')
    print(out, result['passed'], flush=True)
    assert result['passed'], 'Preserve failed evidence and unchanged acceptance gates.'


if __name__=='__main__':
    main()
