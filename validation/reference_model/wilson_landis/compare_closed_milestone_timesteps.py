"""Compare qualified endpoints, retaining a zero-advance closure disposition.

Derived from compare_milestone_timesteps.py with its numerical gates unchanged.
A closure must independently prove all saved variables identical to its stopped
producer. Use that producer only for the original trajectory and timestep metadata.

The working targets are 0.5 percent for pressure, displacement increments
and relative volume flux, and 0.001 absolute damage difference. These targets
apply only to this explicitly tested interval. They do not establish a convergence rate,
propagating KGD agreement or the physical opening-resolution range.
"""
from pathlib import Path
import argparse
import json
import re

import numpy as np
from circular_kgd_fields import Fields
from compare_joint_startup_scales import checked,sha
from extract_graded_circular_kgd_profiles import tips


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--coarse-summary',required=True);parser.add_argument('--fine-summary',required=True)
    parser.add_argument('--name',required=True);a=parser.parse_args()
    E=Path('validation/evidence/reference-model');out=E/(a.name+'.json');assert not out.exists()
    paths=[Path(__file__),Path(__file__).with_name('circular_kgd_fields.py'),Path(__file__).with_name('compare_joint_startup_scales.py'),
           Path(__file__).with_name('extract_graded_circular_kgd_profiles.py')]
    histories=[];metadata_dispositions=[];closure_dispositions=[]
    for name in [a.coarse_summary,a.fine_summary]:
        path=E/(name+'.json');s=json.loads(path.read_text());assert s['passed'] and s['original_physical_gates_unchanged']
        required={'common-damage','damage-history','mass','admissibility','work','matrix-storage'}
        stages={r['label']:r for r in s['stages']};assert set(stages)==required
        for key,row in stages.items():
            p=Path(row['receipt']);g=checked(p);assert row['exit_code']==0 and g['passed'] and g['case']==s['case']
            if key=='common-damage':assert g['gates']['common_scaled_inactive_damage_l2']==1e-12
            if key=='damage-history':assert g['all_noninitial_saved_states_selected'] and g['all_requested_states_audited']
            if key=='mass':assert g['scalar_precision_qualification']['passed'] and g['original_mass_audit_bytecode_unchanged']
            if key=='work':assert g['relative_work_gate']==2e-6
            if key=='admissibility':assert g['raw_fields_used_without_clipping']
            paths.append(p)
        f=Fields(s['case']);r=checked(f.receipt_path);assert r['exit_code']==0 and r['all_ranks_library_verified']
        if f.p.get('endpoint_closure_only'):
            assert r['zero_new_advances_and_all_saved_variables_identical']
            source=Path(r['original_trajectory_receipt']);original=checked(source)
            assert original['exit_code']!=0 and original['all_ranks_library_verified']
            assert r['original_execution_exit_code']==original['exit_code']
            assert r['library_sha256']==original['library_sha256']
            source_field=Path('build/reference-model/wilson-landis')/(source.stem+'.e')
            from netCDF4 import Dataset
            with Dataset(source_field) as left, Dataset(f.exodus) as right:
                assert set(left.variables)==set(right.variables)
                for key in left.variables:np.testing.assert_array_equal(left[key][:],right[key][:],err_msg=key)
            closure_dispositions.append(dict(closure_case=s['case'],original_trajectory=source.stem,
                original_execution_exit_code=original['exit_code'],closure_exit_code=r['exit_code'],
                all_saved_variables_identical=True,original_execution_status_preserved=True))
            paths += [source,source_field]
            f.p=dict(original['parameters']);r=original
        p=dict(f.p);assert p['milestone_timestep_control'] and p['time_stepper']=='ConstantDT' and p['nl_abs_tol']==1e-12
        deck=Path(r['command'][r['command'].index('-i')+1]);assert sha(deck)==r['input_sha256']
        f.comparison_deck=deck
        block=re.search(r'^  \[TimeStepper\]\n.*?^  \[\]\n',deck.read_text(),re.M|re.S)
        assert block and '    type = ConstantDT\n' in block[0]
        dt=float(re.search(r'^    dt = (.+)$',block[0],re.M)[1])
        assert np.isclose(dt,p['comparison_dt']*p['time_scale'],rtol=1e-12,atol=1e-10)
        if isinstance(p['dt'],str):
            assert p['dt']==p['initial_dt']==f"{p['native_recovery_inherited_frames']-1:04d}"
            metadata_dispositions.append(dict(case=s['case'],original_dt=p['dt'],original_initial_dt=p['initial_dt'],
                verified_dt=dt,source='Hashed ConstantDT input, independent comparison-time conversion and actual saved increments',
                original_records_modified=False))
        else:assert np.isclose(float(p['dt']),dt,rtol=1e-12,atol=1e-10)
        p.update(dt=dt,initial_dt=dt);f.p=p
        inherited=p['native_recovery_inherited_frames'];expected=p['expected_new_advances']
        assert len(f.times)==inherited+expected
        np.testing.assert_allclose(np.diff(f.times[inherited-1:]),p['dt'],rtol=1e-12,atol=1e-10)
        assert abs(f.times[-1]-p['end'])<1e-10
        paths += [path,f.receipt_path,f.exodus,Path(r['command'][r['command'].index('-i')+1])]
        histories.append(f)
    c,f=histories;p,q=c.p,f.p
    assert p['dt']==2*q['dt'] and p['expected_new_advances']*2==q['expected_new_advances']
    assert p['end']==q['end'] and p['opening_scale']==q['opening_scale'] and p['native_recovery_from']==q['native_recovery_from']
    assert p['beta_s']==q['beta_s']==0 and c.receipt['library_sha256']==f.receipt['library_sha256']
    np.testing.assert_array_equal(c.points,f.points);np.testing.assert_array_equal(c.conn,f.conn)
    n=p['native_recovery_inherited_frames'];assert n==q['native_recovery_inherited_frames']
    for key in c.nodal:np.testing.assert_array_equal(c.nodal[key][:n],f.nodal[key][:n])
    for key in c.cell:np.testing.assert_array_equal(c.cell[key][:n],f.cell[key][:n])
    decks=[g.comparison_deck.read_text() for g in histories]
    normalized=[re.sub(r'^    dt = .+$','    dt = STEP',s,flags=re.M) for s in decks]
    assert normalized[0]==normalized[1], 'Only the constant timestep may differ at the matched endpoint.'
    elements=np.arange(len(c.conn));nodes,weights=np.polynomial.legendre.leggauss(3)
    sums={};damage_max=0.
    for xi,wx in zip(nodes,weights):
        for zeta,wy in zip(nodes,weights):
            values=[];dv=None
            for g in histories:
                s=g.state(len(g.times)-1,elements,xi,zeta)
                u=np.einsum('en,eni->ei',s['N'],g.u[-1]-g.u[0])
                values.append(dict(pressure=s['pressure'],displacement_increment=u,relative_volume_flux=s['q'],damage=s['d']))
                dv=wx*wy*s['reference_det']
            damage_max=max(damage_max,float(np.max(abs(values[0]['damage']-values[1]['damage']))))
            for key in values[0]:
                left,right=[v[key] for v in values];delta=left-right
                norm=lambda v:np.sum(v*v,axis=-1) if v.ndim==2 else v*v
                row=sums.setdefault(key,dict(error=0.,fine=0.,maximum_absolute_difference=0.))
                row['error']+=float(dv@norm(delta));row['fine']+=float(dv@norm(right))
                row['maximum_absolute_difference']=max(row['maximum_absolute_difference'],float(np.max(abs(delta))))
    metrics={key:dict(absolute_reference_volume_L2_difference=np.sqrt(row['error']),fine_reference_volume_L2_norm=np.sqrt(row['fine']),
        relative_L2_difference=None if row['fine']==0 else np.sqrt(row['error']/row['fine']),maximum_absolute_difference=row['maximum_absolute_difference']) for key,row in sums.items()}
    checks={key:metrics[key]['relative_L2_difference'] is not None and metrics[key]['relative_L2_difference']<.005
            for key in ['pressure','displacement_increment','relative_volume_flux']}
    checks['maximum_absolute_damage_difference']=damage_max<.001
    scalars={}
    for key in ['inlet_pressure','upper_offset_displacement_increment']:
        vals=[]
        for g in histories:
            if key=='inlet_pressure':value=g.global_values['pressure_continuous'][-1]+g.global_values['pressure_enrichment'][-1]
            else:value=g.global_values['upper_displacement_probe'][-1]-g.global_values['upper_displacement_probe'][0]
            vals.append(float(value))
        relative=None if vals[1]==0 else abs(vals[0]-vals[1])/abs(vals[1])
        scalars[key]=dict(coarse=vals[0],fine=vals[1],relative_difference=relative)
        checks[key]=relative is not None and relative<.005
    checks={key:bool(value) for key,value in checks.items()}
    result=dict(scope=__doc__,passed=all(checks.values()),coarse_case=c.receipt_path.stem,fine_case=f.receipt_path.stem,
        comparison_end=p['comparison_end'],comparison_steps=[p['comparison_dt'],q['comparison_dt']],metrics=metrics,scalars=scalars,
        working_target_checks=checks,primary_relative_target=.005,damage_absolute_target=.001,
        own_tip_threshold_0p5=[tips(g,.5)[-1] for g in histories],native_inherited_fields_identical=True,only_input_difference='ConstantDT step',
        temporal_rate_established=False,propagating_KGD_agreement_verified=False,physical_surface_opening_verified=False,
        full_baseline_changed_or_promoted=False,bindings={str(path):sha(path) for path in paths})
    result['source_timestep_metadata_dispositions']=metadata_dispositions
    result['zero_advance_endpoint_closure_dispositions']=closure_dispositions
    result['bindings'][str(Path(__file__).with_name('compare_milestone_timesteps.py'))]=sha(Path(__file__).with_name('compare_milestone_timesteps.py'))
    result['verified_dimensional_steps']=[p['dt'],q['dt']]
    out.write_text(json.dumps(result,indent=2)+'\n');print(out,result['passed'],metrics,scalars,flush=True)
    assert result['passed'], 'Preserve failed temporal differences; do not change the predeclared working targets.'


if __name__=='__main__':main()
