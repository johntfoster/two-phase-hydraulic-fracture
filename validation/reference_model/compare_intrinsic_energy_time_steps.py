"""Compare completed energy ledgers at matched source history and end time.

Reports temporal-remainder trends; two steps do not establish an asymptotic
order or an energy-decay theorem. Existing conservation/work gates still apply.
"""
from pathlib import Path
import argparse
import hashlib
import json

import numpy as np


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('coarse'); parser.add_argument('fine')
    parser.add_argument('--name',required=True); args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    output = E/(args.name+'.json'); assert not output.exists()
    ledgers = [E/(n+'.json') for n in [args.coarse,args.fine]]
    data = [json.loads(p.read_text()) for p in ledgers]
    assert all(d['passed'] for d in data)
    runs = [E/(d['case']+'.json') for d in data]
    metadata = [json.loads(p.read_text()) for p in runs]
    assert all(d['exit_code'] == 0 for d in metadata)
    a,b = [d['parameters'] for d in metadata]
    differences = {k for k in set(a)|set(b) if a.get(k) != b.get(k)}
    assert differences <= {'name','dt'}, differences
    assert abs(a['dt']-2*b['dt']) < 1e-14
    histories = [d['records'] for d in data]
    assert abs(histories[0][-1]['time']-histories[1][-1]['time']) < 1e-12
    actual_mass_changes = []
    for d in metadata:
        history = d['history']; actual_mass_changes.append(float(history[-1]['mass_w'])-float(history[0]['mass_w']))
    prescribed_mass = a['rate']*(1-a['gas_source_fraction'])*(a['end']-a['source_start_time'])
    assert max(abs(x-prescribed_mass) for x in actual_mass_changes) < 2e-9
    summaries = []
    for d,history in zip(metadata,histories):
        times = np.r_[0.,[r['time'] for r in history]]
        remainder = np.array([r['combined_temporal_chain_remainder'] for r in history])
        summaries.append(dict(case=d['parameters']['name'],dt=d['parameters']['dt'],
            final_temporal_remainder=float(remainder[-1]),
            integrated_temporal_remainder=float(np.diff(times)@remainder),
            maximum_relative_chemical_mass_residual=max(r['relative_chemical_mass_residual'] for r in history)))
    ratios = {}
    for key in ['final_temporal_remainder','integrated_temporal_remainder']:
        old,new = [r[key] for r in summaries]
        ratios[key] = abs(new/old) if old else None
    paths = [Path(__file__),*ledgers,*runs]
    result = dict(scope=__doc__,matched_source_control_passed=True,
        source_start_time=a['source_start_time'],prescribed_water_mass=prescribed_mass,
        actual_water_mass_changes=actual_mass_changes,summaries=summaries,
        fine_over_coarse_absolute_temporal_remainder=ratios,
        asymptotic_order_or_energy_decay_established=False,
        opening_resolution_item9='outstanding',
        bindings={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})
    output.write_text(json.dumps(result,indent=2)+'\n'); print(output,ratios)


if __name__ == '__main__':
    main()
