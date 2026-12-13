"""Measure current normal sections behind the translated water-crack tip.

Use the closed, independently audited 0.3 s prefix. Tip distances are measured
in the reference configuration; record the current tip-to-section vector
separately. Fit candidates do not identify physical crack surfaces.
"""
from pathlib import Path
import json
import os
import sys

import numpy as np
from netCDF4 import Dataset, chartostring

from deformed_normal_opening import OpeningField, sampling_plan
sys.path.insert(0, str(Path(__file__).resolve().parent / 'wilson_landis'))
from verify_kgd_bracket_prefix import checked, sha


def main():
    os.sched_setaffinity(0, {13})
    os.nice(10)
    evidence = Path('validation/evidence/reference-model')
    case = 'localwell-n48-moving-boundary-water-through0p3-r1'
    output = evidence / (case + '-current-normal-opening-r1.json')
    assert not output.exists()
    source = evidence / (case + '.json')
    run = checked(source)
    paths = [Path(__file__), source]
    for suffix in ['-audits-r1', '-domain-r1']:
        path = evidence / (case + suffix + '.json')
        assert checked(path)['passed']
        paths.append(path)
    controls = ['deformed-normal-opening-controls-r4',
                'conditioned-current-opening-map-inverse-r1',
                'centered-reference-opening-map-controls-r1']
    for name in controls:
        path = evidence / (name + '.json')
        assert checked(path)['passed']
        paths.append(path)
    tip_path = evidence / (case + '-tips-r1.json')
    tips = checked(tip_path)
    assert tips['case'] == case and tips['rigid_vertical_translation_allowed']
    parameters = run['parameters']
    assert parameters['beta_s'] == 1 / parameters['material']['K_s']
    assert not parameters['gas'] and not parameters['matched']
    field_path = Path('build/reference-model') / (case + '.e')
    before = sha(field_path)
    assert run['bindings'][str(field_path)] == before
    with Dataset(field_path) as data:
        assert data['connect1'].elem_type == 'QUAD9'
        conn = np.asarray(data['connect1'][:], int) - 1
        reference = np.column_stack([data['coordx'][:], data['coordy'][:]])[conn]
        times = np.asarray(data['time_whole'][:])
        names = list(chartostring(data['name_nod_var'][:]))
        fields = {name: np.asarray(data['vals_nod_var' + str(names.index(name) + 1)][:])[:, conn]
                  for name in ['ux', 'uy', 'd']}
    plan = sampling_plan(parameters['material']['length'])
    records = []
    for time in [0.1, 0.3]:
        indices = np.flatnonzero(np.abs(times - time) < 1e-14)
        assert len(indices) == 1
        k = int(indices[0])
        history = next(row for row in tips['history'] if abs(row['time'] - times[k]) < 1e-14)
        tip = next(row for row in history['thresholds'] if row['threshold'] == 0.5)
        assert not tip['touches_domain_boundary'] and len(tip['all_reference_intervals']) == 1
        field = OpeningField(reference, np.stack([fields['ux'][k], fields['uy'][k]], axis=-1), fields['d'][k])
        for distance in [0.125, 0.25, 0.5]:
            station = tip['reference_interval'][1] - distance
            row = field.measure(station, 3., plan)
            vector = np.asarray(tip['current_tips'][1]) - row['current_section_origin']
            row.update(time=float(times[k]), own_tip_distance=dict(
                threshold=0.5, reference_distance=distance,
                current_tip_to_section_vector=vector.tolist(),
                current_tip_to_section_tangent_projection=float(vector @ row['current_tangent']),
                current_arclength_measured=False), physical_side_identification_accepted=False)
            records.append(row)
            print(time, distance, row.get('candidate_opening_range'), flush=True)
    assert sha(field_path) == before
    paths += [tip_path, field_path, Path('validation/reference_model/deformed_normal_opening.py'),
              Path('validation/reference_model/conditioned_opening_geometry.py')]
    result = dict(scope=__doc__, case=case, records=records, sampling_plan=plan,
                  straight_reference_centerline_explicit=True,
                  current_normal_from_actual_Q2_map=True,
                  unit_scales_SI=parameters['unit_scales_SI'],
                  accepted_history_snapshot=True, full_physics_acceptance_verified=True,
                  physical_sides_accepted=False, resolved_propagation_verified=False,
                  physical_viscosity_opening_range_established=False,
                  opening_resolution_item9='outstanding',
                  bindings={str(path): sha(path) for path in paths})
    output.write_text(json.dumps(result, indent=2) + '\n')
    print(output, flush=True)


if __name__ == '__main__':
    main()
