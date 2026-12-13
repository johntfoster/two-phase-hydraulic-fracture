"""Rebase a verified fine schedule onto its qualified coarse accepted prefix.

Retain the original fine field-overlap proof. Require the new coarse source's
six physical checks, fresh native replay and exact accepted-time prefix.
No fields are interpolated and no native state is constructed.
"""
from pathlib import Path
import argparse,copy,json
import numpy as np
from netCDF4 import Dataset
from verify_kgd_bracket_prefix import checked,sha

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ['schedule','source','native','comparison','name']:p.add_argument('--'+key,required=True)
    a=p.parse_args();E=Path('validation/evidence/reference-model');B=Path('build/reference-model/wilson-landis')
    out=E/(a.name+'.json');assert not out.exists();paths=[Path(__file__)]
    def load(name):
        path=E/(name+'.json');r=checked(path);paths.append(path);return r
    prior=load(a.schedule);assert prior['passed'] and all(r['boundary_reaction_exact'] for r in prior['shared_states'])
    source=load(a.source);assert source['exit_code']==0 and source['all_ranks_library_verified']
    suite=load(a.source+'-constraint-audits-r3-execution');assert suite['passed'] and suite['physical_tolerances_unchanged'] and len(suite['stages'])==6
    for stage in suite['stages']:
        assert stage['exit_code']==0 and checked(stage['receipt'])['passed'];paths.append(Path(stage['receipt']))
    native=load(a.native);assert native['exact_native_replay_verified']
    comparison=load(a.comparison);assert comparison['passed'] and comparison['same_loaded_library'] and comparison['all_inherited_normalized_time_schedules_match']
    assert comparison['records'][0]['case']==a.source
    assert comparison['records'][1]['case']==prior['fine_partial_case']
    field=B/(a.source+'.e');paths.append(field);assert sha(field)==source['bindings'][str(field)]
    with Dataset(field) as f:times=np.asarray(f['time_whole'][:],float)
    expected=np.asarray(prior['expected_physical_times'],float)
    np.testing.assert_array_equal(times,expected[:len(times)]);assert len(times)<len(expected)
    assert comparison['matched_normalized_volume']==times[-1]/source['parameters']['time_scale']
    assert source['parameters']['beta_s']==0
    result=copy.deepcopy(prior)
    result.update(scope=__doc__,coarse_source_case=a.source,original_schedule=a.schedule,
      coarse_qualification_comparison=a.comparison,coarse_native_readback=a.native,
      old_physical_times=times.tolist(),inherited_states=len(times),new_advances=len(expected)-len(times),
      coarse_accepted_prefix_exact=True,original_fine_overlap_proof_retained=True,
      bindings={str(q):sha(q) for q in paths})
    out.write_text(json.dumps(result,indent=2)+'\n');print(out,len(times),len(expected)-len(times))
if __name__=='__main__':main()
