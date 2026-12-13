"""Bind provisional gas effects to matched forcing and complete phase ledgers."""
from pathlib import Path
import hashlib
import json
import numpy as np


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    evidence=Path('validation/evidence/reference-model');records=[]
    for source in ('arithmetic-point','finite-well'):
        path=evidence/(source+'-water-gas-n8-t3p2-observables.json')
        result=json.loads(path.read_text());water,gas=result['cases']
        for key in ('cells','dt','end','rate','well_half_width','point_trace','water_bulk','capillary_curvature'):
            assert water['parameters'].get(key)==gas['parameters'].get(key),key
        np.testing.assert_allclose([r['reference_injected_volume'] for r in water['history']],
                                   [r['reference_injected_volume'] for r in gas['history']],rtol=0,atol=1e-14)
        assert water['parameters']['gas']==0 and gas['parameters']['gas']==.1
        audits=[]
        for case in (water,gas):
            audit_path=evidence/(case['case']+'-mass.json');audit=json.loads(audit_path.read_text())['cases'][0]
            assert audit['execution_exit_code']==0 and abs(audit['final_time']-3.2)<1e-12
            assert max(audit['global_phase_mass_defects'].values())<1e-9
            assert max(audit['maximum_element_phase_mass_rate_defects'].values())<3e-8
            execution=evidence/(case['case']+'.json')
            assert case['execution_receipt_sha256']==digest(execution)
            assert audit['input_sha256']==json.loads(execution.read_text())['input_sha256']
            audits.append(dict(receipt=str(audit_path),sha256=digest(audit_path),global_phase_mass_defects=audit['global_phase_mass_defects']))
        w,g=water['history'][-1],gas['history'][-1]
        changes={key:dict(water=w[key],gas_water=g[key],relative_change_percent=100*(g[key]/w[key]-1))
                 for key in ('actual_injected_volume','inlet_water_pressure','mean_water_pressure','normal_displacement_probe','maximum_damage_growth')}
        records.append(dict(source=source,reference_injected_volume=w['reference_injected_volume'],
            comparison_protocol='Equal total injected reference volume (mass divided by phase reference density); EOS actual volumes differ. Initial gas saturation and injected gas mass share both 0.1 in the gas case.',
            observables_receipt=str(path),observables_sha256=digest(path),audits=audits,final_changes=changes))
    output=dict(scope='Provisional coarse n8 gas effects with intrinsic shear and parent EG/entropy viscosity; separate point and finite-size forcing. Mesh/time convergence and propagated-fracture comparisons remain open.',cases=records,driver_sha256=digest(Path(__file__)))
    (evidence/'gas-injection-coarse-source-comparison.json').write_text(json.dumps(output,indent=2)+'\n')
    print(json.dumps(output,indent=2))


if __name__=='__main__':main()
