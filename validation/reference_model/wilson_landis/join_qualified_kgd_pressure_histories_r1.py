"""Join audited KGD pressure observations at exact shared accepted states.

This is an analysis artifact, not an application execution or native history.
Never use its record count or volume sequence to seed native recovery.
"""
from pathlib import Path
import argparse,json
import numpy as np
from compare_completed_kgd_observables_r2 import pressure_volume_range_covered
from verify_kgd_bracket_prefix import checked,sha

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reports',nargs='+',required=True);parser.add_argument('--name',required=True)
    args=parser.parse_args();E=Path('validation/evidence/reference-model')
    paths=[Path(__file__),Path(__file__).with_name('compare_completed_kgd_observables_r2.py')]
    volume=[];pressure=[];origins=[];sources=[];physical=None
    keys=['regime','G','K','K_s','Gc','ell_s','ell0','sigma0','reference_solid_fraction','beta_s','water_bulk','spacing','radius','core_half_width','core_height','opening_scale','Q_full_per_unit_height','darcy_exponent','printed_trace','apparent_viscosity_geometry','material_interface']
    for name in args.reports:
        path=E/(name+'.json');report=checked(path);assert report['report_completed']
        case=report['case'];p=report['parameters'];current={key:p[key] for key in keys}
        assert p['regime']=='toughness' and p['beta_s']==p['water_bulk']==0
        if physical is None:physical=current
        else:assert current==physical,'Do not merge different materials, meshes, loading rates or flow closures.'
        suite_path=E/(case+'-constraint-audits-r3-execution.json');suite=checked(suite_path)
        assert suite['passed'] and suite['physical_tolerances_unchanged'] and len(suite['stages'])==6
        for row in suite['stages']:
            assert row['exit_code']==0 and checked(row['receipt'])['passed'];paths.append(Path(row['receipt']))
        v=report['comparison_injected_volume'];q=report['inlet_pressure_over_sigma0']
        assert len(v)==len(q)>0 and np.all(np.diff(v)>0) and np.all(np.isfinite(q))
        lookup=dict(zip(volume,range(len(volume))))
        inherited=0;new=0
        if volume:assert v[0]<=volume[-1] and any(value in lookup for value in v),'Require an exact shared accepted state.'
        for index,(value,load) in enumerate(zip(v,q)):
            if value in lookup:
                assert pressure[lookup[value]]==load,'Shared accepted pressure changed; no averaging is allowed.'
                inherited+=1
            else:
                assert not volume or value>volume[-1], 'A different schedule inside an inherited interval is not a shared history.'
                lookup[value]=len(volume);volume.append(value);pressure.append(load)
                origins.append(dict(case=case,accepted_source_state=index));new+=1
        paths += [path,suite_path]
        sources.append(dict(case=case,report=name,saved_source_states=len(v),exact_overlap_states=inherited,new_analysis_records=new))
    assert volume[0]==0 and np.all(np.diff(volume)>0)
    curve_path=Path('references/data/wilson-landis-published-curves/fig6-toughness-pressure-8.csv')
    assert physical['darcy_exponent']==8
    curve=np.genfromtxt(curve_path,delimiter=',',names=True);paths.append(curve_path)
    output=E/(args.name+'.json');assert not output.exists()
    output.write_text(json.dumps(dict(scope=__doc__,passed=True,analysis_only=True,source_histories=sources,parameters=physical,
        comparison_injected_volume=volume,inlet_pressure_over_sigma0=pressure,source_state_origins=origins,
        joined_accepted_records=len(volume),accepted_volume_interval=[volume[0],volume[-1]],
        complete_published_pressure_volume_range_covered=pressure_volume_range_covered(volume,curve['volume']),
        exact_shared_accepted_pressures_required=True,solution_states_interpolated=False,
        native_output_files_changed=False,native_recovery_seed=False,new_physical_prediction=False,
        physical_qualification_inherited_from_each_source=True,
        full_KGD_agreement_verified=False,mesh_time_or_strain_convergence_verified=False,
        bindings={str(path):sha(path) for path in paths}),indent=2)+'\n')
    print(output,len(volume),sources,flush=True)
if __name__=='__main__':main()
