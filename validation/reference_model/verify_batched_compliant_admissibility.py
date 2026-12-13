"""Compare complete batched domain histories with independent scalar audits.

Cover prescribed Aux fields, EG flow, both compliance choices, capillarity,
graded geometry and long histories. Keep physical bounds unchanged. Include
both signs of pore volume adjacent to the fully damaged admissibility boundary.
"""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
from netCDF4 import Dataset

from fracture_case_data import CaseData, Scales
from damaged_grain_reference import evaluate
from damaged_grain_field_reference import mineral


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name', required=True); args = parser.parse_args()
    E = Path('validation/evidence/reference-model'); output = E/(args.name+'.json'); assert not output.exists()
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    pairs = [
        ('compliant-domain-batch-prepare-control-r1','compliant-water-n24-two-step-physical-r1-prepare-admissibility-r3'),
        ('compliant-domain-batch-capillary-control-r1','enrichment-jump-gas-water-n24-two-step-physical-r1-admissibility-r1'),
        ('compliant-domain-batch-zero-control-r1','enrichment-jump-water-n24-two-step-zero-r1-admissibility-r1'),
        ('compliant-domain-batch-water100ms-control-r1','physical-grain-water-n24-t10-admissibility-r1'),
        ('compliant-domain-batch-fine-capillary-control-r1','physical-grain-gas-water-n96-two-step-admissibility-r1')]
    records = []; paths = [Path(__file__),Path(__file__).with_name('diagnose_compliant_admissibility_batched.py')]
    for new,old in pairs:
        files = [E/(name+'.json') for name in [new,old]]
        batch,scalar = [json.loads(path.read_text()) for path in files]
        for record in [batch,scalar]:
            assert record['passed'] and record['every_saved_state']
            for path,digest in record['bindings'].items(): assert sha(path)==digest,path
        assert batch['case']==scalar['case']
        assert batch['phase_field_storage']==scalar['phase_field_storage']
        assert not batch['polynomial_positivity_certificate'] and not scalar['polynomial_positivity_certificate']
        assert batch['bound_tolerance']==32*np.finfo(float).eps
        assert len(batch['history'])==len(scalar['history'])
        maximum = 0.
        for a,b in zip(batch['history'],scalar['history']):
            assert a['time']==b['time'] and a['passed']==b['passed']
            for key in ['minimum_J','minimum_density_ratio','raw_saturation_bounds','raw_damage_bounds']:
                maximum = max(maximum,float(np.max(abs(np.asarray(a[key])-np.asarray(b[key])))))
            assert a['minimum_pore_by_entity'].keys()==b['minimum_pore_by_entity'].keys()
            for key in a['minimum_pore_by_entity']:
                maximum = max(maximum,abs(a['minimum_pore_by_entity'][key]-b['minimum_pore_by_entity'][key]))
        assert maximum<1e-12
        with Dataset(Path('build/reference-model')/(batch['case']+'.e')) as f:
            elements = len(f['connect1']); states = len(f['time_whole'])
        source = json.loads((E/(batch['case']+'.json')).read_text())
        n = {'FIFTH':3,'SEVENTH':4,'NINTH':5}[source['parameters']['quadrature_order']]
        expected = dict(volume=states*elements*n*n,facet=states*elements*4*n,corner=states*elements*4)
        assert batch['samples_per_entity']==expected
        records.append(dict(case=batch['case'],saved_states=states,samples_per_entity=expected,
                            maximum_absolute_diagnostic_difference=maximum,
                            batch_elapsed_seconds=batch['elapsed_seconds']))
        paths += files
    data = CaseData().nondimensional(Scales()).reference_data(); boundary = []
    for beta in [0.,1/data.Ks[0]]:
        base = evaluate(np.eye(3),1.,np.zeros(3),0.,0.,data,beta)
        critical_J = data.phi0[0]*base['r']
        F = np.array([np.diag([critical_J*(1+offset),1.,1.]) for offset in [-1e-8,1e-8]])
        scalar = [evaluate(f,1.,np.zeros(3),0.,0.,data,beta)['pore'] for f in F]
        state = mineral(F,np.ones(2),np.zeros((2,3)),np.zeros(2),data,beta)
        batch = 1-data.phi0[0]*state['r']/state['J']
        assert np.array_equal(np.asarray(scalar)>0,[False,True])
        assert np.array_equal(batch>0,np.asarray(scalar)>0)
        assert np.max(abs(batch-scalar))<1e-12
        boundary.append(dict(beta_s=float(beta),scalar_pore_volume=scalar,batched_pore_volume=batch.tolist()))
    paths += [Path(__file__).with_name(name) for name in ['fracture_case_data.py',
              'damaged_grain_reference.py','damaged_grain_field_reference.py']]
    output.write_text(json.dumps(dict(scope=__doc__,passed=True,history_comparisons=records,
        near_boundary_checks=boundary,absolute_diagnostic_comparison_gate=1e-12,
        physical_admissibility_gates_unchanged=True,original_live_audits_unchanged=True,
        polynomial_positivity_certificate=False,
        bindings={str(path):sha(path) for path in paths}),indent=2)+'\n')
    print(output,[(r['saved_states'],r['maximum_absolute_diagnostic_difference']) for r in records],flush=True)


if __name__=='__main__':
    main()
