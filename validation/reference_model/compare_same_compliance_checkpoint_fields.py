"""Compare saved fields at the same explicit physical or zero grain compliance.

Solver iteration counters are reported separately. The unchanged absolute
field gate is the prior native-restart gate. Equivalence of fields does not
replace independent mass/work ledgers or establish propagating resolution.
"""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
from netCDF4 import Dataset, chartostring


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('reference');p.add_argument('case');p.add_argument('--name',required=True);a=p.parse_args()
    E=Path('validation/evidence/reference-model');out=E/(a.name+'.json');assert not out.exists()
    receipts=[E/(name+'.json') for name in [a.reference,a.case]];runs=[json.loads(path.read_text()) for path in receipts]
    sha=lambda path:hashlib.sha256(Path(path).read_bytes()).hexdigest()
    for run in runs:
        assert run['exit_code']==0 and run['all_ranks_library_verified']
        for path,digest in run['bindings'].items():assert sha(path)==digest,path
        p=run['parameters'];assert p['grain_compliance_choice'] in ['physical','zero']
        assert p['beta_s']==(1/p['material']['K_s'] if p['grain_compliance_choice']=='physical' else 0.)
    assert runs[0]['library_sha256']==runs[1]['library_sha256']
    for key in ['grain_compliance_choice','beta_s','material','gas','rate','dt','source_start_time','well_half_width','quadrature_order','condense_solid_velocity','pressure_jump_evaluation']:
        assert runs[0]['parameters'][key]==runs[1]['parameters'][key],key
    fields=[Path('build/reference-model')/(name+'.e') for name in [a.reference,a.case]]
    errors={};counters={}
    with Dataset(fields[0]) as ref,Dataset(fields[1]) as current:
        for key in ['connect1','coordx','coordy']:np.testing.assert_array_equal(ref[key][:],current[key][:])
        t=np.asarray(current['time_whole'][:]);rt=np.asarray(ref['time_whole'][:]);selected=[int(np.argmin(abs(rt-v))) for v in t]
        np.testing.assert_allclose(rt[selected],t,rtol=0,atol=1e-12)
        for name in ['name_nod_var','name_elem_var','name_glo_var']:np.testing.assert_array_equal(ref[name][:],current[name][:])
        for key in current.variables:
            if not key.startswith(('vals_nod_var','vals_elem_var','vals_glo_var')):continue
            u=ref[key][selected];v=current[key][:]
            assert not np.any(np.ma.getmaskarray(v)) and np.all(np.isfinite(v)),key
            if key=='vals_glo_var':
                names=list(chartostring(current['name_glo_var'][:]))
                for j,name in enumerate(names):
                    maximum=float(np.max(abs(np.asarray(u)[:,j]-np.asarray(v)[:,j])))
                    if name in ['linear_iterations','nonlinear_iterations']:
                        counters[name]={'reference':np.asarray(u)[:,j].tolist(),'current':np.asarray(v)[:,j].tolist()}
                    else:errors['global_'+name]=maximum
            else:errors[key]=float(np.max(abs(np.asarray(u)-np.asarray(v))))
    maximum=max(errors.values());passed=maximum<5e-11
    paths=[Path(__file__),*receipts,*fields]
    out.write_text(json.dumps(dict(scope=__doc__,passed=passed,reference=a.reference,case=a.case,times=t.tolist(),maximum_absolute_field_difference=maximum,field_errors=errors,absolute_gate=5e-11,solver_counters=counters,full_mass_work_and_opening_gates_established=False,bindings={str(path):sha(path) for path in paths}),indent=2)+'\n')
    print(out,passed,maximum,flush=True);assert passed


if __name__=='__main__':main()
