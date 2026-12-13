"""Verify both endpoints and gauges of the maintained-app water overlap."""
from pathlib import Path
import json
import numpy as np
from netCDF4 import Dataset
from verify_captured_native_replay import fields, compare
from mpi_case_runner import sha


def main():
    E=Path('validation/evidence/reference-model');B=Path('build/reference-model')
    case='localwell-moving-water-maintained-overlap-r1';source='localwell-n48-moving-water-native-to1-r1'
    execution=E/(case+'.json');readback=E/'localwell-moving-water-maintained-zero-readback-r1-inventory.json'
    run=json.loads(execution.read_text());prior=json.loads(readback.read_text())
    assert run['exit_code']==0 and run['all_ranks_library_verified'] and run['library_unchanged']
    assert prior['passed'] and run['parameters']['native_restart_from']==source
    for record in [run,prior]:
        for p,h in record['bindings'].items():assert sha(p)==h,p
    reference=B/(source+'.e');current=B/(case+'.e')
    with Dataset(reference) as a,Dataset(current) as b:
        times=np.asarray(b['time_whole'][:]);assert len(times)==2
        np.testing.assert_allclose(times,a['time_whole'][-2:],rtol=0,atol=1e-12)
    errors=dict(initial=compare(fields(reference,-2),fields(current,0)),
                loaded_overlap=compare(fields(reference,-1),fields(current,1)))
    maximum=max(v for group in errors.values() for v in group.values())
    result=dict(scope=__doc__,passed=maximum<5e-11,case=case,source_case=source,
        errors=errors,maximum_absolute_field_difference=maximum,absolute_gate=5e-11,
        pressure_and_saturation_gauges_included=True,overlap_times=times.tolist(),
        independent_mass_and_work_qualified=False,physical_propagation_verified=False,
        opening_resolution_verified=False,bindings={str(p):sha(p) for p in [Path(__file__),execution,readback,reference,current,
            Path('validation/reference_model/verify_captured_native_replay.py'),Path('validation/reference_model/verify_live_native_initial_fields.py')]})
    out=E/(case+'-field-gate-r1.json');assert not out.exists();out.write_text(json.dumps(result,indent=2)+'\n')
    print(out,maximum,result['passed'],flush=True);assert result['passed']


if __name__=='__main__':main()
