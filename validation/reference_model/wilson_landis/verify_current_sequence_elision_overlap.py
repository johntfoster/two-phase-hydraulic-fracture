"""Verify the audited current-growth calculation overlap on the same mesh.

Keep the existing absolute field gate and add a relative flux-coefficient
gate so small physical fluxes cannot hide behind the absolute threshold.
Iteration counters are performance data and are compared separately.
"""
from pathlib import Path
import argparse
import json

import numpy as np
from verify_kgd_bracket_prefix import checked,sha,compare_prefix
from verify_unused_gradient_coupled_parity import read


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--baseline',default='KGD-target25-core40-h0p5-sequence-step16-r1')
    parser.add_argument('--name',default='KGD-current-growth-elision-overlap-verification-r1')
    args=parser.parse_args();E=Path('validation/evidence/reference-model')
    cases=[args.baseline,'KGD-current-growth-elision-default-r1','KGD-current-growth-elision-disabled-r1']
    fields=[];runs=[];paths=[Path(__file__),Path(__file__).with_name('verify_kgd_bracket_prefix.py'),Path(__file__).with_name('verify_unused_gradient_coupled_parity.py'),Path('validation/current_sequence_elision_traceability.yml')]
    for case in cases:
        receipt=E/(case+'.json');run=checked(receipt)
        assert run['exit_code']==0 and run['all_ranks_library_verified'] and run['library_unchanged']
        assert run['exact_prescribed_history_verified']
        summary=E/(case+'-constraint-audits-r3-execution.json');audit=checked(summary)
        assert audit['passed'] and audit['case']==case
        assert {r['label'] for r in audit['stages']}=={'common-damage','damage-history','mass','admissibility','work','matrix-storage'}
        for row in audit['stages']:
            gate=checked(row['receipt']);assert gate['passed'] and gate['case']==case and row['exit_code']==0
            paths.append(Path(row['receipt']))
        data,field=read(case);fields.append(data);runs.append(run);paths += [receipt,summary,field]
    source_case='KGD-target25-core40-h0p5-sequence-t0p05002-r1'
    source=Path('build/reference-model/wilson-landis')/(source_case+'.e')
    baseline=fields[0];records=[];counts=[]
    for case,run,f in zip(cases[1:],runs[1:],fields[1:]):
        assert run['parameters']['native_recovery_from']==source_case
        count=len(f['time']);assert count==13
        np.testing.assert_array_equal(f['time'],baseline['time'][:count])
        np.testing.assert_array_equal(f['points'],baseline['points'])
        for kind in ['conn','masks']:
            assert f[kind].keys()==baseline[kind].keys()
            for key in f[kind]:
                expected=baseline[kind][key][:count] if kind=='masks' else baseline[kind][key]
                np.testing.assert_array_equal(f[kind][key],expected,err_msg=kind+'/'+key)
        metrics={}
        for kind in ['nodal','cell','glob']:
            assert f[kind].keys()==baseline[kind].keys()
            for key,value in f[kind].items():
                if kind=='glob' and key in ['nonlinear_iterations','linear_iterations']:continue
                target=baseline[kind][key][:count]
                error=float(np.max(abs(value-target)));scale=float(np.max(abs(target)))
                assert error<=5e-11,(case,kind,key,error)
                relative=None if scale==0 else error/scale
                if kind=='nodal' and key in ['qx','qy']:
                    assert scale>0 and relative<=1e-7,(case,key,relative)
                metrics[kind+'/'+key]=dict(maximum_absolute_difference=error,reference_maximum=scale,relative_maximum_difference=relative)
        prefix=compare_prefix(source,Path('build/reference-model/wilson-landis')/(case+'.e'))
        counts.append(prefix);records.append(dict(case=case,metrics=metrics,complete_inherited_prefix=prefix,
            nonlinear_iterations=f['glob'].get('nonlinear_iterations',np.array([])).tolist(),
            linear_iterations=f['glob'].get('linear_iterations',np.array([])).tolist()))
    paths += [source,E/(source_case+'.json')]
    result=dict(scope=__doc__,passed=True,baseline=cases[0],cases=cases[1:],records=records,
        absolute_field_gate=5e-11,relative_flux_coefficient_gate=1e-7,all_six_physical_audits_passed=True,
        all_inherited_variables_and_masks_exact=True,matched_new_states_without_interpolation=True,
        maximum_absolute_field_difference=max(m['maximum_absolute_difference'] for r in records for m in r['metrics'].values()),
        performance_speedup_verified=False,production_adoption_verified=False,
        full_KGD_agreement_verified=False,physical_opening_range_verified=False,
        bindings={str(p):sha(p) for p in paths})
    output=E/(args.name+'.json');assert not output.exists();output.write_text(json.dumps(result,indent=2)+'\n');print(output)


if __name__=='__main__':main()
