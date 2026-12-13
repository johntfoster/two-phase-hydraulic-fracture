"""Run the complete batched domain audit after source-bound qualification.

The scalar comparison covers every saved state and each entity class in five
completed histories. Preserve its original physical bounds and every current
sample. This reader does not replace mass, work or opening-resolution gates.
"""
from pathlib import Path
import argparse
import hashlib
import json
import time
import numpy as np

from diagnose_compliant_admissibility_batched import diagnose
from accepted_history_snapshot import require_closed_history_data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case'); parser.add_argument('--name',required=True)
    parser.add_argument('--qualification',default='compliant-domain-batch-full-history-qualification-r1')
    args = parser.parse_args(); E = Path('validation/evidence/reference-model')
    output = E/(args.name+'.json'); assert not output.exists()
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    source = E/(args.case+'.json'); run = json.loads(source.read_text())
    qualification = E/(args.qualification+'.json'); qualified = json.loads(qualification.read_text())
    assert qualified['passed'] and qualified['physical_admissibility_gates_unchanged']
    assert require_closed_history_data(run) and run['all_ranks_library_verified']
    p = run['parameters']; assert p['material_interface']=='one_solid_s_g_w'
    assert p['beta_s']==p['material']['beta_s']
    assert p['beta_s']==(1/p['material']['K_s'] if p['grain_compliance_choice']=='physical' else 0.)
    for record in [run,qualified]:
        for item,digest in record['bindings'].items(): assert sha(item)==digest,item
    paths = [Path(__file__),source,qualification,
             Path(__file__).with_name('diagnose_compliant_admissibility_batched.py'),
             Path(__file__).with_name('damaged_grain_field_reference.py'),
             Path('build/reference-model')/(args.case+'.e')]
    start = time.perf_counter()
    try:
        result = diagnose(args.case)
        result.update(scope=__doc__,full_source_run_completion_verified=not bool(run.get('accepted_history_snapshot')),beta_s=p['beta_s'],grain_compliance_choice=p['grain_compliance_choice'],
            elapsed_seconds=time.perf_counter()-start,bound_tolerance=32*np.finfo(float).eps,
            scalar_history_equivalence_qualified=True,qualification=str(qualification),
            original_scalar_audits_unchanged=True,opening_resolution_item9='outstanding',
            bindings={str(path):sha(path) for path in paths})
    except Exception as error:
        output.write_text(json.dumps(dict(case=args.case,passed=False,error=repr(error),
            bindings={str(path):sha(path) for path in paths}),indent=2)+'\n')
        raise
    output.write_text(json.dumps(result,indent=2)+'\n')
    print(output,result['passed'],result['elapsed_seconds'],flush=True)
    assert result['passed']


if __name__=='__main__':
    main()
