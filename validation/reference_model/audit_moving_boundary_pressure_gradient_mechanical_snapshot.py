"""Audit pressure-gradient mechanical work with a moving impermeable exterior.

Retain the qualified material, damage, shear, drag and normal-cone ledgers.
Evaluate pressure volume, pressure-jump face and exterior work independently
against vf-vs. The essential lift uses the same operator against -b. Old
pressure-evaluation diagnostics remain in the raw receipt, with no relabeling.
"""
from closed_history_input import input_deck
import argparse
import json
from pathlib import Path

import numpy as np

from accepted_history_snapshot import require_closed_history_data
from moving_boundary_tests import PinReference as MaterialReference, pin_lift, verify_fields
from essential_boundary_work import test_lift
from intrinsic_pressure_work import Reference as PressureReference
from verify_intrinsic_pressure_input import read_parts
from verify_intrinsic_pressure_work_reader import sha
from verify_prepared_intrinsic_transfer import read


def audit(case,raw_name,nodal_name,domain_name,pairing_name):
    E=Path('validation/evidence/reference-model')
    paths=[E/(n+'.json') for n in (case,raw_name,nodal_name,domain_name,pairing_name)]
    run,raw,nodal,domain,pairing=[json.loads(path.read_text()) for path in paths]
    assert require_closed_history_data(run) and run['all_ranks_library_verified']
    assert raw['case']==nodal['case']==domain['case']==case
    assert domain['passed'] and nodal['normal_cone_ledger_passed']
    assert pairing['passed'] and pairing['compiled_residual_pairing_verified']
    assert raw['relative_work_gate']==2e-6
    assert raw['maximum_fixed_seed_damage_increment']==0.
    assert raw['maximum_fraction_root_consistency_defect']<1e-12
    controls=[E/(n+'.json') for n in ('damage-bound-normal-cone-ledger-controls-r1',
        'batched-compliant-essential-work-controls-r1','batched-compliant-mechanical-ledger-controls-r1')]
    for path in paths+controls:
        record=json.loads(path.read_text())
        if path in controls:assert record['passed']
        for name,digest in record['bindings'].items():assert sha(name)==digest,name
    core=Path('validation/reference_model/intrinsic_pressure_work.py')
    assert pairing['bindings'][str(core)]==sha(core)
    p=run['parameters']
    assert not p['matched'] and p['condense_solid_velocity'] and not p['freeze']
    assert p['intrinsic_pressure_work_evaluation']=='reference pressure gradient, interior pressure jump, exterior pressure work'
    deck=input_deck(run)
    assert run['bindings'][str(deck)]==sha(deck)
    parts=read_parts(deck.read_text())
    active=parts['Materials']['active']
    assert active['compute_fraction_gradients']=='false'
    flows=[v for v in parts['Materials'].values() if v.get('type')=='ADFractureFluidBalance']
    for flow in flows:
        phase=flow['phase'];helper=parts['Materials']['intrinsic_pressure_gradient_'+phase]
        assert flow['pressure_gradient_property']==helper['property_name']
        assert helper['type']=='ADFracturePhasePressureGradient'
        assert helper['phase']==phase
        assert float(helper['capillary_curvature'])==float(active['capillary_curvature'])
        for coupling in ('pressure_w','pressure_enrichment','gas_saturation','saturation_enrichment'):
            assert helper.get(coupling)==active.get(coupling),(phase,coupling)
        assert 'fraction_gradient_property' not in flow
        assert flow.get('relative_volume_flux_form','false')=='false'
        assert flow.get('brinkman_shear','intrinsic_newtonian')=='intrinsic_newtonian'
        for i,v in enumerate(flow['velocity'].strip("'").split()):
            assert parts['Variables'][v]['order']=='SECOND'
            faces=[f for f in parts['DGKernels'].values() if f.get('variable')==v and
                   f.get('type')=='ADFracturePressureJumpFace']
            assert len(faces)==1 and int(faces[0]['component'])==i
            assert faces[0]['pressure']=='eg_pressure_enrichment_'+phase
            assert faces[0]['fraction']==flow['fraction_property']
            exterior=[b for b in parts['BCs'].values() if b.get('variable')==v and
                      b.get('type')=='ADFracturePressureExteriorWork']
            assert len(exterior)==1 and int(exterior[0]['component'])==i
            assert exterior[0]['pressure']==flow['pressure_property']
            assert exterior[0]['fraction']==flow['fraction_property']
            assert set(exterior[0]['boundary'].strip("'").split())=={'left','right','top','bottom'}
    assert not any(v.get('type')=='ADFracturePressureFractionFace' for v in parts['DGKernels'].values())
    field=Path('build/reference-model')/(case+'.e');f=read(field)
    conn=f['conn'];X=f['points'][conn];n=f['nod'];cell=f['cell']
    u=np.stack([n['ux'][:,conn],n['uy'][:,conn]],axis=-1)
    damage=n['d'][:,conn[:,:4]];pw=n['pw'][:,conn[:,:4]];S=n['sg'][:,conn[:,:4]]
    p0=cell['pressure_cell'];s0=cell.get('saturation_cell',np.zeros_like(p0))
    phases=('g','w') if p['gas'] else ('w',)
    assert {v['phase'] for v in flows}==set(phases)
    velocity={a:np.stack([n['v'+a+'x'][:,conn],n['v'+a+'y'][:,conn]],axis=-1) for a in phases}
    boundary=np.any((abs(X)<1e-12)|(abs(X-6)<1e-12),axis=-1)
    boundary_check=verify_fields(X,u,velocity,f['times'],p,parts)
    common=MaterialReference(X,p,p['beta_s'])
    pressure=PressureReference(X,common.data,p['beta_s'],
        {'FIFTH':3,'SEVENTH':4,'NINTH':5}[p.get('quadrature_order','FIFTH')])
    assert len(raw['records'])==len(nodal['records'])==len(f['times'])-1
    records=[];max_cofactor=max_test_jump=0.
    for k,(r,reaction) in enumerate(zip(raw['records'],nodal['records']),1):
        assert r['time']==reaction['time']==f['times'][k]
        assert reaction['saved_state_index']==k
        cone=reaction['constraint_ledger'];assert cone['passed']
        dt=f['times'][k]-f['times'][k-1];vs=(u[k]-u[k-1])/dt
        work=pressure.work(u[k],damage[k],pw[k],p0[k],S[k],s0[k],
            {a:velocity[a][k]-vs for a in phases})
        b=pin_lift(X,vs)
        lift_pressure=pressure.work(u[k],damage[k],pw[k],p0[k],S[k],s0[k],{a:-b for a in phases})
        # Only material and drag are consumed from the qualified common lift.
        # Its old pressure terms are retained as unused diagnostics there.
        old_lift=common.work(u[k],u[k-1],damage[k],pw[k]+p0[k,:,None],S[k]+s0[k,:,None],
            {a:v[k] for a,v in velocity.items()},dt)
        essential=old_lift['material_lift_work']+old_lift['negative_drag_lift_work']+lift_pressure['total']
        material=r['material_pressure_potential_direction_power']
        heat=r['damage_dissipation']+r['darcy_heating']+r['intrinsic_shear_heating']
        constraint=cone['endpoint_normal_cone_work']
        residual=material+heat+work['total']+constraint-essential
        scale=max(abs(material),abs(heat),abs(work['total']),1e-20)
        bound=abs(old_lift['material_lift_work'])+abs(old_lift['negative_drag_lift_work'])+sum(
            abs(lift_pressure[key]) for key in ('volume','pressure_jump_face','exterior'))
        row_error=abs(cone['damage_row_power_plus_constraint_work'])/scale
        max_cofactor=max(max_cofactor,work['maximum_normal_cofactor_jump'],lift_pressure['maximum_normal_cofactor_jump'])
        max_test_jump=max(max_test_jump,work['maximum_velocity_test_jump'],lift_pressure['maximum_velocity_test_jump'])
        records.append(dict(time=r['time'],material_pressure_potential_direction_power=material,
            damage_dissipation=r['damage_dissipation'],darcy_heating=r['darcy_heating'],intrinsic_shear_heating=r['intrinsic_shear_heating'],
            pressure_volume_work=work['volume'],pressure_jump_face_work=work['pressure_jump_face'],
            exterior_pressure_work=work['exterior'],total_pressure_work=work['total'],per_phase_pressure_work=work['per_phase'],
            material_lift_work=old_lift['material_lift_work'],negative_drag_lift_work=old_lift['negative_drag_lift_work'],
            pressure_volume_lift_work=lift_pressure['volume'],pressure_jump_facet_lift_work=lift_pressure['pressure_jump_face'],
            exterior_pressure_lift_work=lift_pressure['exterior'],essential_test_work=essential,
            essential_work_absolute_sum_bound=bound,relative_essential_work_bound=bound/scale,
            damage_normal_cone_work=constraint,upper_damage_endpoint_work=cone['upper_endpoint_constraint_work'],
            lower_damage_endpoint_work=cone['lower_endpoint_constraint_work'],damage_constraint_ledger=cone,
            relative_nodal_damage_row_power_defect=row_error,new_upper_damage_vertices=r['new_upper_damage_vertices'],
            original_pressure_evaluation_diagnostic=dict(volume=r['pressure_volume_work'],
                fraction_face=r['centered_pressure_fraction_face_work'],raw_residual=r['absolute_weak_work_defect']),
            absolute_weak_work_defect=residual,relative_weak_work_defect=abs(residual)/scale,
            passed=bool(abs(residual)/scale<2e-6 and bound/scale<2e-6 and row_error<2e-6)))
    paths += [Path(__file__),Path('validation/reference_model/closed_history_input.py'),deck,field,*controls,core,
        Path('validation/reference_model/batched_compliant_essential_work.py'),
        Path('validation/reference_model/essential_boundary_work.py'),\
        Path('validation/reference_model/moving_boundary_tests.py'),
        Path('validation/reference_model/verify_intrinsic_pressure_input.py')]
    return dict(scope=__doc__,case=case,passed=all(r['passed'] for r in records),records=records,
        relative_work_gate=2e-6,beta_s=p['beta_s'],actual_pressure_gradient_operator_audited=True,
        maximum_face_normal_cofactor_jump=max_cofactor,maximum_relative_velocity_test_jump=max_test_jump,
        homogeneous_test_constructed=True,essential_work_accounted=True,\
        moving_boundary_check=boundary_check,exact_zero_absolute_phase_boundary_required=False,
        damage_normal_cone_work_accounted=True,constraint_work_is_not_physical_heating=True,
        original_pressure_diagnostics_retained=True,physical_opening_resolution_verified=False,
        energy_stability_or_propagation_established=False,bindings={str(path):sha(path) for path in paths})


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case')
    for flag in ('raw-mechanical','nodal-ledger','domain-gate','pressure-reader-qualification','name'):
        parser.add_argument('--'+flag,required=True)
    args=parser.parse_args();output=Path('validation/evidence/reference-model')/(args.name+'.json')
    assert not output.exists()
    result=audit(args.case,args.raw_mechanical,args.nodal_ledger,args.domain_gate,args.pressure_reader_qualification)
    with output.open('x') as stream:stream.write(json.dumps(result,indent=2)+'\n')
    print(output,result['passed'],flush=True)
    assert result['passed'],'Preserve failed actual-operator work and unchanged physical gates.'


if __name__=='__main__':main()
