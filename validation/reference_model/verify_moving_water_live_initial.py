"""Freeze native initial fields and gauges while the water continuation is live."""
from pathlib import Path
import json
import os
import numpy as np

from accepted_history_snapshot import sha
from mpi_case_runner import descendants
from verify_captured_native_replay import fields,compare


def main():
    E=Path('validation/evidence/reference-model')
    source='localwell-n48-moving-native-overlap0p25-0p30-r1'
    case='localwell-n48-moving-water-native-to1-r1'
    source_path=E/(source+'.json');source_run=json.loads(source_path.read_text())
    qualified_path=E/(source+'-native-qualified-r1.json');qualified=json.loads(qualified_path.read_text())
    assert source_run['exit_code']==0 and qualified['passed']
    runtime=Path('.agent-runtime/reference-model')/case
    control_path=runtime/'input-control.json';control=json.loads(control_path.read_text());p=control['parameters']
    assert control['source_sha256']==sha(source_path) and p['native_restart_from']==source
    assert p['native_source_qualification_sha256']==sha(qualified_path) and p['native_restart_qualified']
    assert p['start_time']==.3 and p['end']==1.
    for key in ['material','gas','rate','dt','source_start_time','well_half_width','quadrature_order',
                'condense_solid_velocity','pressure_jump_evaluation']:
        assert p[key]==source_run['parameters'][key],key
    for r in [source_run,qualified]:
        for path,digest in r['bindings'].items():assert sha(path)==digest,path
    assert sha(control['deck'])==control['deck_sha256']
    handle_path=runtime/(case+'-handle.json');handle=json.loads(handle_path.read_text())
    def observe():
        rows=[]
        for pid in descendants(handle['pid']):
            try:
                proc=Path('/proc',str(pid))
                libraries={v.split()[-1] for v in (proc/'maps').read_text().splitlines() if 'libfour_phase_fracture-opt.so.' in v}
                if not libraries:continue
                digests={q:sha(q) for q in libraries};assert set(digests.values())=={source_run['library_sha256']}
                rows.append(dict(pid=pid,birth_ticks=int((proc/'stat').read_text().rsplit(')',1)[1].split()[19]),
                                 libraries=digests,affinity=sorted(os.sched_getaffinity(pid))))
            except (FileNotFoundError,ProcessLookupError):pass
        assert len(rows)==1
        return rows
    before=observe()
    source_field=Path('build/reference-model')/(source+'.e')
    live_field=Path('build/reference-model')/(case+'.e')
    expected=fields(source_field,-1);initial=fields(live_field,0);again=fields(live_field,0)
    assert set(initial)==set(again)
    for key in initial:np.testing.assert_array_equal(initial[key],again[key])
    errors=compare(expected,initial);maximum=max(errors.values())
    assert observe()==before
    frozen=Path('build/reference-model')/(case+'-initial-fields.npz');assert not frozen.exists()
    np.savez_compressed(frozen,**initial)
    output=E/(case+'-initial-field-gate-r1.json');assert not output.exists()
    paths=[Path(__file__),source_path,qualified_path,source_field,control_path,Path(control['deck']),
           handle_path,frozen,Path('validation/reference_model/verify_captured_native_replay.py'),
           Path('validation/reference_model/verify_live_native_initial_fields.py')]
    result=dict(scope=__doc__,passed=maximum<5e-11,source=source,case=case,initial_time=.3,
        maximum_absolute_field_difference=maximum,absolute_gate=5e-11,errors=errors,
        stable_double_capture=True,pressure_and_saturation_gauges_included=True,
        initial_snapshot=str(frozen),observed_rank_processes=before,
        subsequent_loading_or_work_qualified=False,full_T1_completed=False,
        bindings={str(q):sha(q) for q in paths})
    output.write_text(json.dumps(result,indent=2)+'\n');print(output,maximum,result['passed'])
    assert result['passed']


if __name__=='__main__':
    main()
