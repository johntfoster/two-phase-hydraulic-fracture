"""Localize the failed exterior modal-projection check in a saved KGD history.

Reuse the original work auditor's boundary calculation exactly. Stop before
its volume work calculation and retain per-state, per-mode projection defects.
This diagnostic changes no simulation, field or acceptance threshold.
"""
from pathlib import Path
import argparse,inspect,json,os
import numpy as np
import verify_circular_kgd_work as original
from audit_direct_circular_precision_stricter_damage import DirectExtendedFields
from verify_kgd_bracket_prefix import checked,sha


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('case');p.add_argument('--name',required=True);p.add_argument('--cpu',type=int,default=14);a=p.parse_args();os.sched_setaffinity(0,{a.cpu})
    E=Path('validation/evidence/reference-model');wp=E/(a.case+'-stable-enrichment-work-r1.json');work=checked(wp);assert not work['passed']
    source=inspect.getsource(original.audit);marker="    records=[];components=mass['power_components']";assert source.count(marker)==1
    prefix=source.split(marker)[0]
    diagnostic=prefix+"    return dict(times=times, moments=moments, norms=norms, amplitudes=amplitudes, modal_error=modal_error, opening_scale=opening_scale)\n"
    context=dict(original.audit.__globals__,Fields=DirectExtendedFields);exec(compile(diagnostic,str(Path(original.__file__).resolve())+'-boundary-prefix','exec'),context)
    r=context['audit'](a.case,a.case+'-stable-enrichment-mass-r1');defects=r['moments']-r['norms'][None,:]*r['amplitudes'];maximum=float(np.max(abs(defects)));assert abs(maximum-work['maximum_modal_projection_defect'])<1e-20
    gate=2e-10;scaled=abs(defects)/r['opening_scale'];rows=[dict(state=i,time=float(t),normalized_time=float(t)/DirectExtendedFields(a.case).p['time_scale'],signed_modal_projection_defects=defects[i].tolist(),maximum_normalized_projection_defect=float(np.max(scaled[i])),passed=bool(np.max(scaled[i])<gate)) for i,t in enumerate(r['times'])]
    paths=[Path(__file__),Path(original.__file__),wp,Path('validation/reference_model/wilson_landis/audit_direct_circular_precision_stricter_damage.py')]
    result=dict(scope=__doc__,diagnostic_completed=True,case=a.case,original_boundary_prefix_reused_exactly=True,original_reported_maximum_reproduced=True,normalized_gate=gate,failed_states=[r['state'] for r in rows if not r['passed']],rows=rows,all_noninitial_states_passed=all(r['passed'] for r in rows[1:]),initial_state_passed=rows[0]['passed'],full_physical_suite_qualified=False,bindings={str(p):sha(p) for p in paths})
    out=E/(a.name+'.json');assert not out.exists();out.write_text(json.dumps(result,indent=2)+'\n');print(out);print('failed states',result['failed_states']);print('initial',rows[0]['maximum_normalized_projection_defect']);print('noninitial max',max(r['maximum_normalized_projection_defect'] for r in rows[1:]))

if __name__=='__main__':main()
