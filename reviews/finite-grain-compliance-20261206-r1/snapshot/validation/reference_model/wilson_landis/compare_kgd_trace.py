"""Compare completed coarse KGD trace conventions with time-step caveats."""
from pathlib import Path
import hashlib
import json
import numpy as np
from analyze_kgd import trajectory


def main():
    root = Path('validation/evidence/reference-model')
    names = ['kgd-viscosity-corner-aperture-R40-t0p1',
             'kgd-printed-viscosity-corner-R40-h0p5-mpi2-t0p1']
    results, hashes = [], {}
    audit_names = ['kgd-corner-t0p1-mass-power', names[1]+'-mass-power']
    for name, audit_name in zip(names, audit_names):
        receipt = root/(name+'.json')
        run = json.loads(receipt.read_text())
        audit_file = root/(audit_name+'.json')
        audit = json.loads(audit_file.read_text())
        assert audit['case'] == name and audit['execution_exit_code'] == 0
        assert audit['execution_receipt_sha256'] == hashlib.sha256(receipt.read_bytes()).hexdigest()
        assert audit['maximum_global_mass_defect'] < 1e-8
        assert audit['maximum_element_mass_rate_defect'] < 1e-7
        rows, state, sources, continuity = trajectory(name)
        hashes.update(sources)
        hashes[str(audit_file)] = hashlib.sha256(audit_file.read_bytes()).hexdigest()
        p, row = run['parameters'], rows[-1]
        volume = float(row['time'])*p['Q_full_per_unit_height']
        values = dict(pressure=(float(row['pressure_continuous'])+float(row['pressure_enrichment']))/p['sigma0'],
                      opening=2*float(row['half_opening'])/p['ell0'])
        result = dict(case=name, final_volume=volume, dt=p['dt'],
                      printed_trace=p.get('printed_trace', False), final_values=values,
                      restart_field_continuity=continuity, published={})
        for quantity in values:
            source = Path('references/data/wilson-landis-published-curves')/f'fig6-viscosity-{quantity}-8.csv'
            points = np.genfromtxt(source, delimiter=',', names=True)
            assert points['volume'].min() <= volume <= points['volume'].max()
            reference = float(np.interp(volume, points['volume'], points['value']))
            result['published'][quantity] = dict(interpolated_value=reference,
                relative_difference_percent=100*(values[quantity]/reference-1))
            hashes[str(source)] = hashlib.sha256(source.read_bytes()).hexdigest()
        results.append(result)
    final = dict(scope='Coarse completed viscosity traces at V=0.1; no full-range or isolated trace-error claim',
                 cases=results,
                 printed_relative_to_deviatoric_percent={key: 100*(results[1]['final_values'][key]/results[0]['final_values'][key]-1)
                                                        for key in ('pressure', 'opening')},
                 confounders=['Nominal time steps differ: 0.002 versus 0.001; this is not a matched temporal study.',
                              'Frozen libraries differ; the quarter-corner source has a single containing cell.',
                              'Both cases have finite domain R40 and positive mineral storage; neither proves the complete source limit.'],
                 source_sha256=hashes, driver_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (root/'kgd-coarse-trace-comparison.json').write_text(json.dumps(final, indent=2)+'\n')
    print(json.dumps(final, indent=2))


if __name__ == '__main__':
    main()
