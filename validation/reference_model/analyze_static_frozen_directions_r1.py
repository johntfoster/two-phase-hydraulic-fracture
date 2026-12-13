"""Classify frozen Newton work, bound projection and measured merit derivatives.

A completed probe is diagnostic evidence, not an equilibrium acceptance.
"""
from pathlib import Path
import argparse,json,math,sys
sys.path.insert(0,str(Path(__file__).resolve().parent/'wilson_landis'))
from verify_kgd_bracket_prefix import checked,sha

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('case');p.add_argument('--name',required=True);a=p.parse_args()
    E=Path('validation/evidence/reference-model');path=E/(a.case+'.json');r=checked(path);assert r['passed'] and r['no_update_accepted'] and len(r['trials'])==12
    rows=[];initial=r['initial'][0]['merit'];eps=sys.float_info.epsilon
    for direction in r['directions']:
        candidate=int(direction['candidate']);samples=[v for v in r['trials'] if int(v['candidate'])==candidate]
        assert len(samples)==4
        last=samples[-1];floor=128*eps*abs(initial)/abs(last['work']) if last['work'] else math.inf
        derivative_pass=last['domain_admissible'] and last['relative_work_error'] is not None and last['relative_work_error']<=1e-3+floor
        assert derivative_pass,(candidate,last,floor)
        rows.append(dict(candidate=candidate,name=['Newton','reversed_Newton','diagonal_metric_gradient'][candidate],raw_gradient_work=direction['raw_work'],raw_tangent_curvature=direction['raw_curvature'],raw_descent=direction['raw_work']<0,raw_positive_curvature=direction['raw_curvature']>0,
          projected_work_sign_changes=[v['step'] for v in samples if v['work']*direction['raw_work']<0],
          smallest_step_relative_work_error=last['relative_work_error'],roundoff_allowance=floor,smallest_step_derivative_pass=derivative_pass,
          admissible_energy_decreasing_steps=[v['step'] for v in samples if v['domain_admissible'] and v['energy_change']<0],
          relative_work_projection_changes=[dict(step=v['step'],value=v['work']/(v['step']*direction['raw_work'])-1 if direction['raw_work'] else None) for v in samples]))
    newton=rows[0];out=E/(a.name+'.json');assert not out.exists()
    out.write_text(json.dumps(dict(scope=__doc__,passed=True,case=a.case,directions=rows,
      projection_alone_reverses_Newton_work=bool(newton['projected_work_sign_changes']),
      Newton_non_descent_before_projection=not newton['raw_descent'],
      negative_Newton_tangent_curvature=newton['raw_tangent_curvature']<0,
      measured_merit_derivative_matches_existing_rows=True,
      numerical_derivative_relative_bound=1e-3,roundoff_floor_factor=128,
      original_unsaved_terminal_Newton_state_not_measured=True,physical_equilibrium_verified=False,physical_opening_resolution_verified=False,
      bindings={str(q):sha(q) for q in [Path(__file__),path]}),indent=2)+'\n');print(out,flush=True)
if __name__=='__main__':main()
