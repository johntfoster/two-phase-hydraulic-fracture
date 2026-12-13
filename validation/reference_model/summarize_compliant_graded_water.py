"""Current-library graded-water executions and unchanged independent ledgers."""
from pathlib import Path
import hashlib
import json


def main():
    E = Path('validation/evidence/reference-model')
    out = E/'explicit-compliance-graded-water-summary-r1.json'
    assert not out.exists()
    sha = lambda path: hashlib.sha256(Path(path).read_bytes()).hexdigest()
    paths,records = [Path(__file__)],[]
    for choice in ['physical','zero']:
        name = f'explicit-{choice}-grain-graded-water-six-step-r1'
        source = E/(name+'.json')
        run = json.loads(source.read_text())
        assert run['exit_code']==0 and run['all_ranks_library_verified']
        assert run['library_sha256']=='f79f04a964e664433c6c673316f7dcf7b783399ac11807743939f6bba34284a5'
        assert run['parameters']['grain_compliance_choice']==choice
        prefix = f'explicit-{choice}-grain-graded-water-audit'
        audits = {}
        for kind in ['transfer','domain','mass','mechanical','essential-work','fluid-work']:
            path = E/(prefix+'-'+kind+'-r1.json')
            data = json.loads(path.read_text())
            assert data['passed'] and data['case']==name+'-audit-view'
            for item,digest in data['bindings'].items(): assert sha(item)==digest,item
            audits[kind] = data
            paths.append(path)
        for item,digest in run['bindings'].items(): assert sha(item)==digest,item
        paths += [source,E/(name+'-prepare.json'),E/(name+'-audit-view.json')]
        assert all(v==0 for k,v in audits['transfer']['errors'].items() if k.startswith('source_free_'))
        assert audits['transfer']['exact_boundary_passed'] and audits['transfer']['exact_seed_passed']
        records.append(dict(choice=choice,beta_s=run['parameters']['beta_s'],case=name,
                            final_time=float(run['history'][-1]['time']),steps=audits['mass']['steps'],
                            maximum_water_cell_mass_rate_defect=audits['mass']['maximum_element_phase_mass_rate_defects']['w'],
                            global_water_mass_defect=audits['mass']['global_phase_mass_defects']['w'],
                            relative_mechanical_work_defect=max(r['relative_weak_work_defect'] for r in audits['essential-work']['records']),
                            relative_chemical_mass_defect=max(r['relative_chemical_mass_residual'] for r in audits['fluid-work']['records']),
                            compiled_energy_average_defect=audits['fluid-work']['maximum_compiled_energy_average_defect'],
                            minimum_sampled_pore_fraction=min(min(r['minimum_pore_by_entity'].values()) for r in audits['domain']['history'])))
    out.write_text(json.dumps(dict(scope=__doc__,passed=True,records=records,
                                  common_mesh_cells=736,exact_source_free_stationarity=True,
                                  verification_unit_viscosities=True,physical_viscosity_opening_range_verified=False,
                                  propagation_verified=False,item9_complete=False,item10_complete=False,
                                  original_outputs_and_receipts_unchanged=True,
                                  bindings={str(path):sha(path) for path in paths}),indent=2)+'\n')
    print(out,records,flush=True)


if __name__=='__main__':
    main()
