"""Verify the first Newton direction and its four frozen trial energies.

This scope can complete independently of the full twelve-trial diagnostic.
Preserve the full diagnostic's status and require no accepted update in the
captured prefix. Do not reconstruct the unsaved terminal Newton state.
"""
from pathlib import Path
import argparse,json,re,sys,time
from mpi_case_runner import sha

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--name',required=True);a=p.parse_args();E=Path('validation/evidence/reference-model')
    source=Path('.agent-runtime/reference-model/static-frozen-direction-normal8-r1/probe.log');data=source.read_bytes();text=data.decode(errors='replace');parse=lambda r:{k:float(v) for k,v in re.findall(r'(\w+)=([^\s]+)',r)}
    initial=[parse(r) for r in text.splitlines() if 'FROZEN_DIRECTION_INITIAL ' in r];raw=[parse(r) for r in text.splitlines() if 'FROZEN_DIRECTION candidate=0 ' in r];rows=[parse(r) for r in text.splitlines() if 'FROZEN_DIRECTION_TRIAL candidate=0 ' in r]
    assert len(initial)==len(raw)==1 and len(rows)==4;assert [r['step'] for r in rows]==[1.,.01,.0001,.000001]
    assert 'STATIC_ENERGY_STEP old=' not in text and raw[0]['raw_work']>0 and raw[0]['raw_curvature']<0
    for row in rows:
        row['energy_change']=row['merit']-initial[0]['merit'];row['relative_work_error']=abs(row['energy_change']/row['work']-1);row['relative_work_projection_change']=abs(row['work']/(row['step']*raw[0]['raw_work'])-1)
        assert row['energy_change']>0 and row['work']>0 and row['relative_work_projection_change']<1e-7
    floor=128*sys.float_info.epsilon*abs(initial[0]['merit'])/abs(rows[-1]['work']);assert rows[-1]['relative_work_error']<.001+floor
    archive=Path('.archive')/(a.name+'-frozen-prefix');assert not archive.exists();archive.mkdir();frozen=archive/'probe.log';frozen.write_bytes(data);out=E/(a.name+'.json');assert not out.exists()
    paths=[Path(__file__),frozen,E/'static-frozen-direction-normal8-raw-newton-prefix-r1.json',E/'static-energy-direction-probe-source-r2-build-r1.json',Path('validation/reference_model/analyze_static_frozen_directions_r1.py')]
    out.write_text(json.dumps(dict(scope=__doc__,passed=True,initial=initial[0],raw_Newton=raw[0],trials=rows,all_four_trials_uphill=True,projection_is_not_the_cause_of_non_descent=True,original_saved_initial_state=True,negative_raw_tangent_curvature=True,smallest_trial_relative_work_error=rows[-1]['relative_work_error'],relative_derivative_bound=.001,roundoff_allowance=floor,full_twelve_trial_diagnostic_qualified=False,full_diagnostic_status_not_changed=True,physical_equilibrium_verified=False,no_update_accepted_in_prefix=True,bindings={str(q):sha(q) for q in paths}),indent=2)+'\n');print(out,rows[-1]['relative_work_error'],flush=True)
if __name__=='__main__':main()
