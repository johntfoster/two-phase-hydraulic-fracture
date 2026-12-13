"""Bind all eight current-material capillary boxes and complete field audits."""
from pathlib import Path
import csv
import hashlib
import json


def main():
    E = Path('validation/evidence/reference-model')
    out = E/'explicit-compliance-capillary-box-summary-r1.json'
    assert not out.exists()
    sha = lambda path: hashlib.sha256(Path(path).read_bytes()).hexdigest()
    field_path = E/'explicit-compliance-capillary-box-field-reference-r1.json'
    fields = json.loads(field_path.read_text())
    assert fields['passed'] and len(fields['cases'])==8
    for path,digest in fields['bindings'].items(): assert sha(path)==digest,path
    field_cases = {row['case'] for row in fields['cases']}
    paths,records,all_states,all_jacobians = [Path(__file__),field_path],[],[],[]
    for choice in ['physical','zero']:
        for fluid in ['velocity','relative']:
            for solid in ['independent','condensed']:
                name = f'explicit-{choice}-capillary-box-{fluid}-{solid}-r1'
                assert name in field_cases
                source = E/(name+'.json')
                run = json.loads(source.read_text())
                assert run['passed'] and run['all_mapped_application_libraries_verified']
                assert run['library_sha256']=='f79f04a964e664433c6c673316f7dcf7b783399ac11807743939f6bba34284a5'
                assert run['grain_compliance_choice']==choice
                assert run['beta_s']==(.0375 if choice=='physical' else 0.)
                for path,digest in run['bindings'].items(): assert sha(path)==digest,path
                csv_path = Path('build/reference-model')/(name+'.csv')
                final = {key:float(value) for key,value in list(csv.DictReader(csv_path.open()))[-1].items()}
                assert final['time']==.3
                records.append(dict(case=name,beta_s=run['beta_s'],final_pressure=final['pressure'],
                                    final_gas_saturation=final['saturation'],
                                    conserved_gas_mass=final['mass_g'],conserved_water_mass=final['mass_w']))
                paths += [source,csv_path]
                all_states += run['cases']
                all_jacobians += run['coupled_Jacobian_relative_defects']
    maxima = {key:max(row[key] for row in all_states) for key in
              ['pressure_error','saturation_error','phase_mass_defect','energy_power_defect']}
    assert maxima['pressure_error']<1e-8 and maxima['saturation_error']<1e-8
    assert maxima['phase_mass_defect']<1e-10 and maxima['energy_power_defect']<2e-9
    assert max(all_jacobians)<3e-6
    field_error = max(value for row in fields['cases'] for value in row['maximum_field_errors'].values())
    result = dict(scope=__doc__,passed=True,records=records,maximum_scalar_errors=maxima,
                  maximum_saved_field_error=field_error,maximum_relative_coupled_Jacobian_defect=max(all_jacobians),
                  states_per_case=4,cases=8,phase_inventories_initialized_for_each_compliance=True,
                  solver='direct LU/MUMPS',pressure_block_conditioning_measured=False,
                  homogeneous_storage_and_work_only=True,spatial_capillary_front_verified=False,
                  propagation_verified=False,item9_complete=False,item10_complete=False,
                  bindings={str(path):sha(path) for path in paths})
    out.write_text(json.dumps(result,indent=2)+'\n')
    print(out,field_error,maxima,max(all_jacobians),flush=True)


if __name__=='__main__':
    main()
