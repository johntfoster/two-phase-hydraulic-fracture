"""Compare refined displacement tangent increments with the original scan.

Record finite-difference errors without certifying the entire matrix or
interpreting solver-scaled quadratic forms as physical energy curvature.
"""
from pathlib import Path
import json
import re

import numpy as np
from verify_kgd_bracket_prefix import checked, sha


def main():
    evidence=Path('validation/evidence/reference-model')
    case='KGD-loaded-split-tangent-small-u-r1'
    receipt=evidence/(case+'.json')
    run=checked(receipt)
    assert run['diagnostic_completed'] and run['exit_code']!=0
    assert run['library_verified'] and run['library_unchanged'] and run['resource_guard'] is None
    root=Path('.agent-runtime/reference-model/wilson-landis')/case
    report=root/'direction.report.0.txt'
    text=report.read_text()
    variables=['ux','uy'];row_names=['ux','uy','d','amplitudes'];steps=[1e-10,1e-11,1e-12]
    records=[dict(variable=v,step=float(h),action_norm=float(a),fd_norm=float(f),
                  error_norm=float(e),relative_error=float(r)) for v,h,a,f,e,r in re.findall(
        r'JACOBIAN_ACTION variable=(\S+) step=([\deE+.-]+) action_norm=([\deE+.-]+) fd_norm=([\deE+.-]+) error_norm=([\deE+.-]+) relative_error=([\deE+.-]+)',text)]
    rows=[dict(column=c,row=r,step=float(h),action_norm=float(a),error_norm=float(e))
        for c,r,h,a,e in re.findall(r'JACOBIAN_ROW column=(\S+) row=(\S+) step=([\deE+.-]+) action_norm=([\deE+.-]+) error_norm=([\deE+.-]+)',text)]
    expected={(v,h) for v in variables for h in steps}
    assert len(records)==len(expected) and {(r['variable'],r['step']) for r in records}==expected
    assert len(rows)==24 and {(r['column'],r['row'],r['step']) for r in rows}=={
        (c,r,h) for c in variables for r in row_names for h in steps}
    assert all(np.isfinite([r[k] for k in ['action_norm','fd_norm','error_norm','relative_error']]).all() for r in records)
    for rec in records:
        selected=[r for r in rows if (r['column'],r['step'])==(rec['variable'],rec['step'])]
        for key in ['action_norm','error_norm']:
            np.testing.assert_allclose(np.sqrt(sum(r[key]**2 for r in selected)),rec[key],rtol=1e-12,atol=1e-25)
    best={v:min((r for r in records if r['variable']==v),key=lambda r:r['relative_error']) for v in variables}
    quadratics=[dict(variable=v,solver_scaled_directional_form=float(q)) for v,q in re.findall(
        r'JACOBIAN_QUADRATIC variable=(\S+) solver_scaled_directional_form=([\deE+.-]+)',text)]
    assert len(quadratics)==2
    config=root/'mechanics-snes-before.txt'
    assert 'type: vinewtonrsls' in config.read_text()
    previous_path=evidence/'KGD-loaded-split-frozen-tangent-summary-r1.json'
    previous=checked(previous_path)
    assert previous['diagnostic_report_complete']
    for row in records:
        original=next(r for r in previous['records'] if r['variable']==row['variable'])
        np.testing.assert_allclose(row['action_norm'],original['action_norm'],rtol=5e-13)
    combined=[*previous['records'],*records]
    combined_rows=[*previous['row_blocks'],*rows]
    combined_best={v:min((r for r in combined if r['variable']==v),key=lambda r:r['relative_error']) for v in variables}
    damage_rows={}
    for v in variables:
        candidates=[dict(r,relative_error=r['error_norm']/r['action_norm']) for r in combined_rows
                    if r['column']==v and r['row']=='d' and r['action_norm']>0]
        damage_rows[v]=min(candidates,key=lambda r:r['relative_error'])
    paths=[Path(__file__),receipt,report,config,previous_path,*root.glob('direction.*.csv')]
    out=evidence/'KGD-loaded-split-refined-displacement-tangent-summary-r1.json';assert not out.exists()
    result=dict(scope=__doc__,diagnostic_report_complete=True,case=case,records=records,
        row_blocks=rows,best_errors_by_variable=best,combined_best_global_errors=combined_best,best_damage_row_errors=damage_rows,solver_scaled_quadratic_forms=quadratics,
        triggering_system='mechanics',triggering_jacobian_number=1,runtime_solver_type_verified='vinewtonrsls',
        current_flow_held_fixed=True,damage_endpoint_coefficients_held_fixed=True,
        full_matrix_certified=False,physical_energy_curvature_certified=False,
        accepted_physical_advances=0,full_KGD_agreement_verified=False,
        bindings={str(p):sha(p) for p in paths})
    out.write_text(json.dumps(result,indent=2)+'\n');print(out)
    print(json.dumps(dict(global_errors=combined_best,damage_row_errors=damage_rows)))


if __name__=='__main__':main()
