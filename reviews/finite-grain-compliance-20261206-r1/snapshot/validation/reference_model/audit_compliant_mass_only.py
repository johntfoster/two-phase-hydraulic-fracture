"""Replay the unchanged EG phase ledgers with qualified mass-only reconstruction.

Independent bracketed-root ledgers remain the baseline. This adapter changes
only constitutive reconstruction cost, retaining every saved-state inventory,
centered facet flux, frozen entropy coefficient, gauge and original tolerance.
"""
from pathlib import Path
import argparse
import hashlib
import json
from damaged_grain_mass_reference import evaluate
import verify_weighted_fracture_transport as audit


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case'); parser.add_argument('--name', required=True)
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    output = E/(args.name+'.json'); assert not output.exists()
    source = E/(args.case+'.json'); run = json.loads(source.read_text())
    params = run['parameters']; beta = params['beta_s']
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    assert run['exit_code'] == 0 and run['all_ranks_library_verified']
    assert beta == params['material']['beta_s']
    assert beta == (1/params['material']['K_s'] if params['grain_compliance_choice']=='physical' else 0.)
    controls = [E/'finite-grain-compliance-mass-reader-r1.json', E/'finite-grain-compliance-field-reference-r1.json']
    for path in [source, *controls]:
        record = json.loads(path.read_text())
        if path in controls: assert record['passed']
        for bound, digest in record['bindings'].items(): assert sha(bound) == digest, bound
    audit.evaluate = lambda F,d,q,pw,S,data: evaluate(F,d,q,pw,S,data,beta)
    result = dict(passed=True, **audit.audit(args.case))
    paths = [Path(__file__), Path(audit.__file__), source, *controls,
             Path(__file__).with_name('damaged_grain_mass_reference.py'),
             Path(__file__).with_name('damaged_grain_field_reference.py'),
             Path('build/reference-model')/(args.case+'.e')]
    result.update(scope=__doc__, beta_s=beta, grain_compliance_choice=params['grain_compliance_choice'],
                  full_transport_ledger_control='pending separate scalar-ledger comparison',
                  opening_resolution_item9='outstanding', bindings={str(p):sha(p) for p in paths})
    output.write_text(json.dumps(result,indent=2)+'\n')
    print(output, result['passed'], flush=True)


if __name__ == '__main__':
    main()
