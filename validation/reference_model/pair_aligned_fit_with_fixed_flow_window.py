"""Align provisional wall maps to an independently fixed current flow section.

Rebase existing fits at one common reference point for both sides. Recompute
candidate element chords at the fixed current origin. Keep the original
full-window geometry and damage widths; do not reuse shifted strain profiles.
This construction supplies diagnostic candidates, not accepted physical walls.
"""
from pathlib import Path
import argparse
import copy
import hashlib
import json
import numpy as np
from netCDF4 import Dataset, chartostring
from align_side_fit_current_cut import align
from conditioned_opening_geometry import mesh_section
from opening_geometry import MeasurementError
from accepted_history_snapshot import require_closed_history_data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fit-opening', required=True)
    parser.add_argument('--window-opening', required=True)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    output = E/(args.name+'.json')
    assert not output.exists()
    paths = [E/(name+'.json') for name in [args.fit_opening, args.window_opening]]
    fit, window = [json.loads(p.read_text()) for p in paths]
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    assert fit['case'] == window['case']
    for record in [fit, window]:
        for p, h in record['bindings'].items():
            assert sha(p) == h, p
    run_path = E/(fit['case']+'.json')
    run = json.loads(run_path.read_text())
    assert require_closed_history_data(run)
    exodus = Path('build/reference-model')/(fit['case']+'.e')
    assert len(fit['records']) == len(window['records'])
    paired = copy.deepcopy(window)
    with Dataset(exodus) as data:
        assert data['connect1'].elem_type == 'QUAD9'
        conn = np.asarray(data['connect1'][:], dtype=int)-1
        def values(variable, index=slice(None)):
            value = data[variable][index]
            assert not np.any(np.ma.getmaskarray(value)), variable
            value = np.asarray(value)
            assert np.all(np.isfinite(value)), variable
            return value
        X = np.column_stack([values('coordx'), values('coordy')])[conn]
        names = list(chartostring(data['name_nod_var'][:]))
        times = values('time_whole')
        current_cache = {}
        for source, original, row in zip(fit['records'], window['records'], paired['records']):
            for key in ['time', 'reference_station', 'own_tip_distance']:
                assert source.get(key) == original.get(key), key
            target = original['current_section_origin']
            assert 'sampling_section_geometry' in original
            for key in list(row):
                if key.startswith(('candidate_opening_current_geometry', 'excess_normal_strain_localization',
                                   'signed_excess_integral_minus_candidate_opening')) or key == 'primary_candidate':
                    row.pop(key)
            corrected = []
            primary = None
            for candidate in source['fit_candidates']:
                if 'opening' not in candidate:
                    corrected.append(copy.deepcopy(candidate))
                    continue
                try:
                    updated = align(candidate, target)
                except MeasurementError as error:
                    corrected.append(dict(degree=candidate['degree'], normal_window=candidate['normal_window'],
                        damage_threshold=candidate['damage_threshold'], alignment_error=str(error)))
                    continue
                corrected.append(updated)
                if candidate == source.get('primary_candidate'):
                    primary = updated
            row['fit_candidates'] = corrected
            openings = [c['opening'] for c in corrected if 'opening' in c]
            row['candidate_opening_range'] = [min(openings), max(openings)] if openings else None
            row['section_origin_definition'] = 'original fixed current section; wall polynomials aligned by common reference shift'
            row['excess_normal_strain_localization_error'] = 'not recomputed for aligned fit; shifted-source profile excluded'
            if primary is not None:
                row['primary_candidate'] = primary
                if primary['opening'] > 0:
                    time = row['time']
                    if time not in current_cache:
                        indices = np.flatnonzero(times == time)
                        assert len(indices) == 1
                        k = int(indices[0])
                        u = np.stack([values(f'vals_nod_var{names.index(n)+1}', k)[conn]
                                      for n in ['ux', 'uy']], axis=-1)
                        current_cache[time] = X+u
                    a = primary['opening']
                    try:
                        row['candidate_opening_current_geometry'] = mesh_section(
                            current_cache[time], target, primary['current_normal'], [-a/2, a/2])
                    except MeasurementError as error:
                        row['candidate_opening_current_geometry_error'] = str(error)
            assert row['current_section_origin'] == original['current_section_origin']
            assert row['sampling_section_geometry'] == original['sampling_section_geometry']
    paired.update(scope=__doc__, fit_sampling_plan=fit['sampling_plan'],
        fixed_flow_window_sampling_plan=window['sampling_plan'],
        fit_alignment_at_fixed_current_cut=True, flow_window_independent_of_fit_window=True,
        physical_sides_accepted=False, physical_opening_resolution_verified=False,
        full_physics_acceptance_verified=False)
    for p, h in fit['bindings'].items():
        assert p not in paired['bindings'] or paired['bindings'][p] == h, p
        paired['bindings'][p] = h
    paths += [Path(__file__), Path(__file__).with_name('align_side_fit_current_cut.py'),
              Path(__file__).with_name('conditioned_opening_geometry.py'), run_path, exodus]
    paired['bindings'].update({str(p):sha(p) for p in paths})
    output.write_text(json.dumps(paired, indent=2)+'\n')
    print(output, 'sections', len(paired['records']), flush=True)


if __name__ == '__main__':
    main()
