"""Pair provisional side fits with an independently fixed flow-integration window.

The solid fits and their candidate geometry are retained. Only the wider
sampling-section geometry is taken from the original measurement of the
same saved field, time, center and own-tip station. This does not accept walls.
"""
from pathlib import Path
import argparse
import copy
import hashlib
import json


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fit-opening', required=True)
    parser.add_argument('--window-opening', required=True)
    parser.add_argument('--name', required=True)
    parser.add_argument('--require-identical-records', action='store_true')
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    paths = [E/(name+'.json') for name in [args.fit_opening, args.window_opening]]
    fit, window = [json.loads(p.read_text()) for p in paths]
    assert fit['case'] == window['case']
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    for record in [fit, window]:
        for p, h in record['bindings'].items():
            assert sha(p) == h, p
    assert len(fit['records']) == len(window['records'])
    paired = copy.deepcopy(fit)
    original_availability = []
    for row, original in zip(paired['records'], window['records']):
        for key in ['time', 'reference_station', 'current_section_origin', 'own_tip_distance']:
            assert row.get(key) == original.get(key), key
        assert 'sampling_section_geometry' in original
        row['sampling_section_geometry'] = copy.deepcopy(original['sampling_section_geometry'])
        original_availability.append('primary_candidate' in original)
    if args.require_identical_records:
        assert paired['records'] == fit['records'] == window['records']
    paired.update(fixed_flow_window_pairing_scope=__doc__,
        fit_sampling_plan=fit['sampling_plan'], fixed_flow_window_sampling_plan=window['sampling_plan'],
        original_preferred_fit_availability=original_availability,
        flow_window_independent_of_fit_window=True, sampling_window_is_not_aperture=True,
        physical_sides_accepted=False, physical_opening_resolution_verified=False,
        identity_control_records_identical=args.require_identical_records)
    for p, h in window['bindings'].items():
        assert p not in paired['bindings'] or paired['bindings'][p] == h, p
        paired['bindings'][p] = h
    paths.append(Path(__file__))
    paired['bindings'].update({str(p):sha(p) for p in paths})
    output = E/(args.name+'.json')
    assert not output.exists()
    output.write_text(json.dumps(paired, indent=2)+'\n')
    print(output, 'records', len(paired['records']), flush=True)


if __name__ == '__main__':
    main()
