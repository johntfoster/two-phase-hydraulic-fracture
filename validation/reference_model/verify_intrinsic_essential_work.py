"""Audit mechanical power with a homogeneous FE test and explicit boundary work.

Requires a bound full mechanical-power audit. Preserves its exact-zero result.
Uses the same 2e-6 work gate for the corrected residual AND for the maximum
possible work change (sum of absolute lift contributions). No field clipping.
"""
from pathlib import Path
import argparse, copy, hashlib, json
import numpy as np
from verify_prepared_intrinsic_transfer import read
from essential_boundary_work import work


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case');parser.add_argument('--mechanical',required=True)
    parser.add_argument('--control',required=True);parser.add_argument('--name',required=True)
    args=parser.parse_args();E=Path('validation/evidence/reference-model')
    output=E/(args.name+'.json');assert not output.exists()
    original_path=E/(args.mechanical+'.json');original=json.loads(original_path.read_text())
    receipt=E/(args.case+'.json');run=json.loads(receipt.read_text());p=run['parameters']
    field=Path('build/reference-model')/(args.case+'.e')
    sha=lambda path:hashlib.sha256(Path(path).read_bytes()).hexdigest()
    assert original['case']==args.case and run['exit_code']==0
    assert not p['matched'] and p['condense_solid_velocity'] and not p['freeze']
    assert original['bindings'][str(field)]==sha(field)
    assert original['bindings'][str(receipt)]==sha(receipt)
    assert all(r['passed'] for r in original['records'])
    assert original['maximum_face_normal_cofactor_jump']<1e-11
    assert original['maximum_relative_velocity_trace_jump']<1e-11
    assert original['maximum_fraction_root_consistency_defect']<original['fraction_root_consistency_gate']
    assert original['maximum_fixed_seed_damage_increment']==0.
    control_path=E/(args.control+'.json');control=json.loads(control_path.read_text())
    module=Path(__file__).with_name('essential_boundary_work.py')
    assert control['passed'] and control['bindings'][str(module.resolve())]==sha(module)
    saved=read(field);conn=saved['conn'];X=saved['points'][conn]
    u=np.stack([saved['nod']['ux'][:,conn],saved['nod']['uy'][:,conn]],axis=-1)
    d=saved['nod']['d'][:,conn[:,:4]]
    pw=saved['nod']['pw'][:,conn[:,:4]]+saved['cell']['pressure_cell'][:,:,None]
    S=saved['nod']['sg'][:,conn[:,:4]]
    if 'saturation_cell' in saved['cell']:S=S+saved['cell']['saturation_cell'][:,:,None]
    phases=['g','w'] if p['gas'] else ['w']
    velocity={f:np.stack([saved['nod']['v'+f+'x'][:,conn],saved['nod']['v'+f+'y'][:,conn]],axis=-1) for f in phases}
    boundary=np.any((abs(X)<1e-12)|(abs(X-6)<1e-12),axis=-1)
    assert all(np.all(v[:,boundary,:]==0.) for v in velocity.values()),'This closed-boundary specialization requires exact zero phase velocity.'
    result=copy.deepcopy(original);records=[]
    for k,raw in enumerate(original['records'],1):
        assert raw['time']==saved['times'][k]
        correction=work(X,u[k],u[k-1],d[k],pw[k],S[k],{f:v[k] for f,v in velocity.items()},
            saved['times'][k]-saved['times'][k-1],p)
        scale=max(abs(raw['material_pressure_potential_direction_power']),
            abs(raw['damage_dissipation']+raw['darcy_heating']+raw['intrinsic_shear_heating']),
            abs(raw['pressure_volume_work']+raw['centered_pressure_fraction_face_work']),1e-20)
        corrected=raw['absolute_weak_work_defect']-correction['essential_test_work']
        bound=sum(abs(correction[key]) for key in ['material_lift_work','pressure_volume_lift_work','pressure_facet_lift_work','negative_drag_lift_work'])
        records.append(dict(raw,**correction,raw_absolute_weak_work_defect=raw['absolute_weak_work_defect'],
            raw_relative_weak_work_defect=raw['relative_weak_work_defect'],
            absolute_weak_work_defect=corrected,relative_weak_work_defect=abs(corrected)/scale,
            essential_work_absolute_sum_bound=bound,relative_essential_work_bound=bound/scale,
            passed=bool(abs(corrected)/scale<original['relative_work_gate'] and bound/scale<original['relative_work_gate'] and raw['new_upper_damage_vertices']==0)))
    result.update(scope=__doc__,records=records,passed=all(r['passed'] for r in records),
        exact_zero_audit_preserved=str(original_path),raw_homogeneous_essential_test_passed=original['homogeneous_essential_test_passed'],
        homogeneous_test_constructed=True,essential_work_accounted=True,exact_zero_phase_boundary_verified=True,
        boundary_work_formula='mixture(b) + sum phase(-b); b is nodal exterior solid velocity lift, zero at interior nodes',
        acceptance='unchanged relative work gate applied separately to free-test residual and absolute-sum boundary-work bound')
    paths=[Path(__file__),module,original_path,receipt,field,control_path,Path(__file__).with_name('verify_prepared_intrinsic_transfer.py')]
    result['bindings'].update({str(path):sha(path) for path in paths})
    output.write_text(json.dumps(result,indent=2)+'\n');print(output,result['passed'])
    print([(r['time'],r['relative_weak_work_defect'],r['relative_essential_work_bound']) for r in records])
    assert result['passed'],'Retain failed homogeneous-test work evidence.'


if __name__=='__main__':main()
