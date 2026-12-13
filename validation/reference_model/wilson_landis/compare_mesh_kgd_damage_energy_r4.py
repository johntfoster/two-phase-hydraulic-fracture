"""Compare two audited KGD meshes at the same accepted loading history.

All material parameters and the loaded application library must match.
A partial fine output uses its verified full-prefix schedule and an explicit
unloaded reference. Native frame indices remain those of the actual files.
A restarted coarse trajectory also requires exact inherited fields and fresh
endpoint native decoding.
Energy per damage-contour extension is not an independently measured critical
fracture energy. One early stage and two meshes establish no convergence rate
or full KGD validation.
"""
from pathlib import Path
import argparse,gc,json,os
import numpy as np
from circular_kgd_fields import Fields
from extract_graded_circular_kgd_profiles import tips
from measure_kgd_pressure_and_damage_energy import density,analytical_control
from verify_kgd_bracket_prefix import checked,sha


def integrate(f,k,order):
    q,w=np.polynomial.legendre.leggauss(order);elements=np.arange(len(f.conn));actual=frozen=0.
    for i,x in enumerate(q):
        for j,y in enumerate(q):
            s=f.state(k,elements,x,y,material=True)
            measure=s['reference_det']*w[i]*w[j]
            actual+=float(np.sum(measure*density(s['F'],s['d'],s['grad_d'],s['mineral_volume'],f.p['Gc'],f.p['ell_s'])))
            frozen+=float(np.sum(measure*f.p['Gc']*(s['d']**2/f.p['ell_s']+f.p['ell_s']*np.sum(s['grad_d']**2,axis=-1))/2))
    return dict(order=order,quarter_damage_energy=actual,quarter_reference_metric_unit_mineral_energy=frozen)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cases',nargs=2,required=True);p.add_argument('--volume',type=float,required=True);p.add_argument('--name',required=True);p.add_argument('--cpu',type=int,default=14);p.add_argument('--native-readback');p.add_argument('--partial-schedule')
    a=p.parse_args();os.sched_setaffinity(0,{a.cpu});E=Path('validation/evidence/reference-model');out=E/(a.name+'.json');assert not out.exists()
    schedule=None
    if a.partial_schedule:
        schedule_path=E/(a.partial_schedule+'.json');schedule=checked(schedule_path)
        assert schedule['passed'] and schedule['fine_partial_case']==a.cases[1]
        assert all(row['boundary_reaction_exact'] for row in schedule['shared_states'])
    records=[];paths=[Path(__file__),Path(__file__).with_name('measure_kgd_pressure_and_damage_energy.py'),Path(__file__).with_name('circular_kgd_fields.py'),Path(__file__).with_name('extract_graded_circular_kgd_profiles.py')]
    for case in a.cases:
        ap=E/(case+'-constraint-audits-r3-execution.json');audit=checked(ap);assert audit['passed'] and audit['physical_tolerances_unchanged']
        f=Fields(case);assert f.p['beta_s']==0 and f.p['regime']=='toughness'
        for row in audit['stages']:
            gate=checked(row['receipt']);assert gate['passed'];paths.append(Path(row['receipt']))
            assert gate['bindings'].get(str(f.exodus))==sha(f.exodus)
        volume=f.times*f.p['Q_full_per_unit_height']/(f.p['opening_scale']*f.p['ell0']**2)
        indices=np.flatnonzero(abs(volume-a.volume)<1e-12);assert len(indices)==1,(case,volume.tolist());k=int(indices[0])
        normalized_time=f.times[:k+1]/f.p['time_scale']
        np.testing.assert_allclose(normalized_time,volume[:k+1],rtol=0,atol=1e-12)
        if schedule:
            expected=schedule['partial_physical_times'] if records else schedule['expected_physical_times']
            expected=np.asarray(expected,float);expected=expected[expected<=f.times[k]]
            np.testing.assert_array_equal(f.times[:k+1],expected)
            if records:
                np.testing.assert_allclose(normalized_time,records[0]['normalized_time_history'][-len(normalized_time):],rtol=0,atol=1e-12)
        elif records:np.testing.assert_allclose(normalized_time,records[0]['normalized_time_history'],rtol=0,atol=1e-12)
        material={key:f.p[key] for key in ['G','K','K_s','reference_solid_fraction','opening_scale','Gc','sigma0','spacing','radius','ell0','ell_s','initial_half_length','cutoff_stretch','darcy_exponent','printed_trace','apparent_viscosity_geometry']}
        material['scaled_cutoff_gap']=(f.p['cutoff_stretch']-1)/f.p['opening_scale']
        material['reference_Gc']=f.p['Gc']/f.p['opening_scale']**2
        material['B0_over_initial_porosity']=(1-f.p['K']/f.p['K_s'])/(1-f.p['reference_solid_fraction'])
        if records:
            for key in ['G','K','radius','ell0','ell_s','initial_half_length','darcy_exponent','printed_trace','apparent_viscosity_geometry']:
                assert material[key]==records[0]['parameters'][key],(case,key)
            assert abs(material['reference_Gc']/records[0]['parameters']['reference_Gc']-1)<1e-12
        reference=f;reference_case=case
        if schedule and records:
            reference_case=schedule['fine_unloaded_reference_case'];reference=Fields(reference_case)
            reference_run=checked(reference.receipt_path);assert reference_run['library_sha256']==f.receipt['library_sha256']
            reference_suite_path=E/(reference_case+'-constraint-audits-r3-execution.json')
            assert checked(reference_suite_path)['passed']
            np.testing.assert_array_equal(reference.conn,f.conn);np.testing.assert_array_equal(reference.points,f.points)
            for key in material:
                if key in reference.p:assert reference.p[key]==f.p[key],key
            paths += [reference.receipt_path,reference.exodus,reference_suite_path]
        assert reference.times[0]==0., 'Use the unloaded reference, not a loaded native initial frame.'
        initial_tip=float(tips(reference,.5)[0]);initial=integrate(reference,0,5);measured=[integrate(f,k,q) for q in [3,5]];tip=np.array(tips(f,.5));actual=measured[-1]['quarter_damage_energy'];delta=actual-initial['quarter_damage_energy']
        pressure=float((f.global_values['pressure_continuous'][k]+f.global_values['pressure_enrichment'][k])/f.p['sigma0'])
        r=dict(case=case,state=k,matched_volume=float(volume[k]),normalized_time_history=normalized_time.tolist(),parameters=material,actual_bulk_cells=len(f.conn),actual_maximum_reference_radius=float(np.max(np.linalg.norm(f.points,axis=1))),initial_tip=initial_tip,unloaded_reference_case=reference_case,tip=float(tip[k]),inlet_pressure_over_sigma0=pressure,initial_energy=initial,matched_energy=measured,normalized_quarter_damage_energy=actual/f.p['Gc'],damage_energy_per_contour_length_over_nominal_Gc=2*actual/(f.p['Gc']*tip[k]),incremental_damage_energy_over_Gc_times_contour_extension=2*delta/(f.p['Gc']*(tip[k]-initial_tip)),relative_quadrature_difference=abs(measured[0]['quarter_damage_energy']-actual)/abs(actual))
        records.append(r);paths += [ap,f.receipt_path,f.exodus];print(case,'tip',r['tip'],'pressure',pressure,'energy ratio',r['damage_energy_per_contour_length_over_nominal_Gc'],flush=True)
        del reference;del f;gc.collect()
    if schedule:
        paths.append(schedule_path)
    base,fine=records
    for key in base['parameters']:
        if key!='spacing':assert base['parameters'][key]==fine['parameters'][key],key
    assert fine['parameters']['spacing']<base['parameters']['spacing']
    executions=[checked(E/(r['case']+'.json')) for r in records]
    assert executions[0]['library_sha256']==executions[1]['library_sha256']
    assert executions[0]['exact_prescribed_history_verified']
    if schedule:
        if a.cases[0]==schedule['coarse_source_case']:
            assert abs(a.volume-schedule['old_physical_times'][-1]/executions[0]['parameters']['time_scale'])<1e-12
        else:
            assert executions[0]['parameters']['native_restart_from']==schedule['coarse_source_case']
            assert executions[0]['parameters']['partial_history_schedule_proof']==str(schedule_path)
    assert executions[0]['parameters']['native_recovery_used'] is False
    if executions[0]['parameters'].get('native_restart_used', False):
        assert executions[0]['combined_history_inherited_prefix_exact']
        assert a.native_readback
        native_path=E/(a.native_readback+'.json');native=checked(native_path)
        assert native['case']==a.cases[0] and native['exact_native_replay_verified']
        assert native['all_ranks_library_verified'];paths.append(native_path)
    def differences(r):
        return {key:dict(signed_difference=r[key]-base[key],relative_difference=(r[key]-base[key])/base[key]) for key in ['tip','inlet_pressure_over_sigma0','normalized_quarter_damage_energy','damage_energy_per_contour_length_over_nominal_Gc','incremental_damage_energy_over_Gc_times_contour_extension']}
    result=dict(scope=__doc__,passed=True,analytical_integration_control=analytical_control(),matched_normalized_volume=a.volume,all_inherited_normalized_time_schedules_match=True,partial_fine_history_schedule=schedule,loaded_fine_frame_not_used_as_unloaded_reference=bool(schedule),records=records,mesh_comparison=differences(fine),same_loaded_library=True,measured_critical_toughness=False,mesh_convergence_rate_verified=False,late_target_profiles_verified_by_this_check=False,physical_opening_resolution_verified=False,pressure_gap_cause_proven=False,nominal_Gc_recalibrated=False,bindings={str(p):sha(p) for p in paths})
    out.write_text(json.dumps(result,indent=2)+'\n');print(out,flush=True)


if __name__=='__main__':main()
