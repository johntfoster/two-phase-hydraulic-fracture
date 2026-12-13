"""Audit accepted saved states of a terminal failed run without changing its status.

Use the already qualified domain sampler on the recorded accepted prefix.
Never rewrite the execution receipt, extend its accepted time interval or
classify its requested full interval as successful. This is a domain check
only; mass/work and propagation claims require their own evidence.
"""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
from netCDF4 import Dataset
from diagnose_compliant_admissibility_batched import diagnose


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('case')
    p.add_argument('--name',required=True)
    a = p.parse_args()
    E = Path('validation/evidence/reference-model')
    source = E/(a.case+'.json')
    out = E/(a.name+'.json')
    assert not out.exists()
    run = json.loads(source.read_text())
    assert run['exit_code']!=0 and run['all_ranks_library_verified']
    assert run['parameters']['grain_compliance_choice']=='physical'
    sha = lambda path: hashlib.sha256(Path(path).read_bytes()).hexdigest()
    qualification = E/'compliant-domain-batch-full-history-qualification-r1.json'
    q = json.loads(qualification.read_text())
    assert q['passed'] and q['physical_admissibility_gates_unchanged']
    for record in [run,q]:
        for path,digest in record['bindings'].items(): assert sha(path)==digest,path
    field = Path('build/reference-model')/(a.case+'.e')
    with Dataset(field) as f: times = np.asarray(f['time_whole'][:])
    saved = np.array([float(row['time']) for row in run['history']])
    np.testing.assert_allclose(times,saved,rtol=0,atol=1e-12)
    assert np.all(np.diff(times)>0) and times[-1]<run['parameters']['end']
    result = diagnose(a.case)
    result.update(scope=__doc__,source_execution_exit_code=run['exit_code'],
                  accepted_saved_time_range=[float(times[0]),float(times[-1])],
                  requested_end_time=run['parameters']['end'],
                  source_execution_receipt_unchanged=True,full_requested_interval_complete=False,
                  mass_and_work_prefix_audited=False,propagation_verified=False,
                  qualification=str(qualification))
    paths = [Path(__file__),source,qualification,field,
             Path(__file__).with_name('diagnose_compliant_admissibility_batched.py')]
    result['bindings'] = {str(path):sha(path) for path in paths}
    out.write_text(json.dumps(result,indent=2)+'\n')
    print(out,result['passed'],result['accepted_saved_time_range'],
          min(min(r['minimum_pore_by_entity'].values()) for r in result['history']),flush=True)
    assert result['passed']


if __name__=='__main__':
    main()
