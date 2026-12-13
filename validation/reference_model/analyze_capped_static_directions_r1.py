"""Assess the completed direction measurements in a wall-capped frozen diagnostic.

Preserve the failed full twelve-sample check. Distinguish the observed initial
tangent and projection from unsaved later iterations and physical equilibrium.
"""
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent/'wilson_landis'))
from verify_kgd_bracket_prefix import checked,sha

def main():
    E=Path('validation/evidence/reference-model');path=E/'static-frozen-direction-normal8-r1.json';r=checked(path)
    assert not r['passed'] and r['exit_code']==124 and r['no_update_accepted'] and len(r['directions'])==3 and len(r['trials'])==8
    assert {int(d['candidate']) for d in r['directions']}=={0,1,2}
    n,v,g=r['directions'];assert n['raw_work']>0 and n['raw_curvature']<0 and v['raw_work']<0 and v['raw_curvature']<0 and g['raw_work']<0 and g['raw_curvature']>0
    rows=[]
    for candidate in [0,1]:
        samples=[t for t in r['trials'] if int(t['candidate'])==candidate];assert len(samples)==4
        assert all(t['domain_admissible'] for t in samples)
        assert all((t['energy_change']>0)==(candidate==0) for t in samples)
        raw=r['directions'][candidate]['raw_work'];projection=max(abs(t['work']/(t['step']*raw)-1) for t in samples);assert projection<1e-7
        last=samples[-1];floor=128*sys.float_info.epsilon*abs(r['initial'][0]['merit'])/abs(last['work']);assert last['relative_work_error']<1e-3+floor
        rows.append(dict(candidate=candidate,smallest_step_relative_work_error=last['relative_work_error'],maximum_relative_work_change_due_to_projection=projection,roundoff_allowance=floor))
    paths=[Path(__file__),path,E/'static-frozen-direction-diagnosis-r1-owner-execution.json',E/'static-frozen-direction-normal8-first-Newton-r1.json'];out=E/'static-frozen-direction-normal8-capped-diagnosis-r1.json';assert not out.exists()
    out.write_text(json.dumps(dict(scope=__doc__,passed=True,scope_limited_to_completed_direction_measurements=True,full_twelve_sample_test_passed=False,original_wall_cap_preserved=True,raw_directions=r['directions'],measured_Newton_and_reverse_derivatives=rows,initial_tangent_has_positive_and_negative_directional_curvatures=True,initial_Newton_is_uphill_before_projection=True,initial_projection_not_the_cause=True,reversed_direction_descends_but_has_negative_curvature=True,diagonal_metric_direction_has_negative_work_and_positive_curvature=True,diagonal_trial_energies_not_completed=True,later_unsaved_iterates_not_diagnosed=True,physical_equilibrium_verified=False,physical_opening_resolution_verified=False,bindings={str(q):sha(q) for q in paths}),indent=2)+'\n');print(out,flush=True)
if __name__=='__main__':main()
