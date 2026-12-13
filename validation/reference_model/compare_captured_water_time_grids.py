"""Compare independently qualified original, half and quarter timestep histories.

Report measured differences and endpoint work separately from physical heat.
No convergence verdict follows automatically from three completed histories.
"""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
from verify_captured_native_replay import fields, compare


def integrate_work(times, records, energy_scale):
    assert len(times)==len(records)+1 and np.all(np.diff(times)>0)
    result=dict(constraint_J_per_m=0.,upper_constraint_J_per_m=0.,lower_constraint_J_per_m=0.,
                damage_heat_J_per_m=0.,darcy_heat_J_per_m=0.,shear_heat_J_per_m=0.)
    keys=dict(constraint_J_per_m='damage_normal_cone_work',
              upper_constraint_J_per_m='upper_damage_endpoint_work',
              lower_constraint_J_per_m='lower_damage_endpoint_work',
              damage_heat_J_per_m='damage_dissipation',darcy_heat_J_per_m='darcy_heating',
              shear_heat_J_per_m='intrinsic_shear_heating')
    for left,right,row in zip(times[:-1],times[1:],records):
        assert abs(float(row['time'])-right)<1e-12
        for key,source in keys.items():
            assert np.isfinite(row[source]);result[key]+=(right-left)*row[source]*energy_scale
    result['total_physical_heat_J_per_m']=sum(result[k] for k in ['damage_heat_J_per_m','darcy_heat_J_per_m','shear_heat_J_per_m'])
    return {k:float(v) for k,v in result.items()}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--histories',nargs=3,required=True)
    parser.add_argument('--name',required=True)
    args=parser.parse_args();E=Path('validation/evidence/reference-model')
    output=E/(args.name+'.json');assert not output.exists()
    sha=lambda path:hashlib.sha256(Path(path).read_bytes()).hexdigest()
    paths=[Path(__file__),Path(__file__).with_name('verify_captured_native_replay.py'),
           Path(__file__).with_name('verify_live_native_initial_fields.py')]
    def read(path):
        paths.append(path);data=json.loads(path.read_text())
        for source,h in data['bindings'].items():assert sha(source)==h,source
        return data
    cases={};reference=None
    for name in args.histories:
        gate=read(E/(name+'.json'))
        assert gate['passed'] and gate['native_initialization_and_exact_time_grid_verified']
        assert gate['all_independent_history_gates_passed']
        run=read(E/(gate['case']+'.json'));p=run['parameters']
        assert run['exit_code']==0 and run['all_ranks_library_verified']
        factor=gate['factor'];assert factor in [1,2,4] and factor not in cases
        if reference is None:reference=run
        for key in ['native_restart_from','app','beta_s','material','gas','unit_scales_SI']:
            assert p[key]==reference['parameters'][key],key
        assert run['library_sha256']==reference['library_sha256']
        plan=read(Path(p['time_grid_plan']))
        assert sha(p['time_grid_plan'])==p['time_grid_plan_sha256']
        selected=[row for row in plan['controls'] if row['factor']==factor];assert len(selected)==1
        assert run['input_sha256']==plan['bindings'][selected[0]['deck']]
        times=np.array([float(row['time']) for row in run['history']])
        assert len(times)==gate['states'] and np.allclose(times,selected[0]['time_sequence'],rtol=0,atol=1e-12)
        prefix=gate['case'].removesuffix('-r1')+'-'
        mechanical_path=E/(prefix+'constrained-work-r1.json')
        assert str(mechanical_path) in gate['bindings']
        mechanical=read(mechanical_path)
        units=p['unit_scales_SI'];energy_scale=units['pressure']*units['length']**2
        work=integrate_work(times,mechanical['records'],energy_scale)
        last=run['history'][-1]
        field_path=Path('build/reference-model')/(gate['case']+'.e');paths.append(field_path)
        cases[factor]=dict(qualification=gate,fields=fields(field_path,-1),times=times,
            summary=dict(case=gate['case'],factor=factor,intervals=len(times)-1,
                maximum_dt_s=float(np.max(np.diff(times))*units['time']),
                reported_mean_water_pressure_Pa=float(last['pressure'])*units['pressure'],
                displacement_probe_m=float(last['opening_lip'])*units['length'],
                displacement_probe_is_not_aperture=True,tip_damage=float(last['tip_damage']),
                water_mass_kg_per_m=float(last['mass_w'])*units['density']*units['length']**2,
                newly_upper_damage_nodes=gate['newly_upper_damage_nodes'],**work))
    assert set(cases)=={1,2,4}
    for factor in [1,2]:
        # Metadata and represented fields must have identical meshes and end time.
        cases[factor]['summary']['final_field_absolute_differences_from_quarter_ND']=compare(cases[4]['fields'],cases[factor]['fields'])
    for factor in [1,2,4]:
        assert abs(cases[factor]['times'][0]-cases[4]['times'][0])<1e-12
    pressure=[cases[f]['summary']['reported_mean_water_pressure_Pa'] for f in [1,2,4]]
    result=dict(scope=__doc__,comparison_completed=True,
        records=[cases[f]['summary'] for f in [1,2,4]],
        pressure_original_minus_half_Pa=pressure[0]-pressure[1],
        pressure_half_minus_quarter_Pa=pressure[1]-pressure[2],
        constraint_work_is_not_physical_heating=True,
        any_new_upper_damage_event=any(cases[f]['summary']['newly_upper_damage_nodes'] for f in cases),
        time_step_convergence_established=False,event_time_convergence_verified=False,
        physical_opening_resolution_verified=False,
        bindings={str(path):sha(path) for path in paths})
    output.write_text(json.dumps(result,indent=2)+'\n');print(output)


if __name__=='__main__':main()
