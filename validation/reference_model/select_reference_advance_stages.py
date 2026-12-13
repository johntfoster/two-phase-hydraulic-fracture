"""Select saved growth stages without interpolating trial or accepted fields."""
from pathlib import Path
import argparse
import hashlib
import json


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('centerline')
    parser.add_argument('--qualification', required=True)
    parser.add_argument('--name', required=True)
    parser.add_argument('--compare-selection')
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    source_path = E/(args.centerline+'.json')
    qualification_path = Path(args.qualification)
    source, qualification = [json.loads(p.read_text()) for p in [source_path, qualification_path]]
    assert qualification['passed']
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    for record in [source, qualification]:
        for p, h in record['bindings'].items():
            assert sha(p) == h, p
    run_path = E/(source['case']+'.json')
    run = json.loads(run_path.read_text())
    units = run['parameters']['unit_scales_SI']
    primary = [next(v for v in row['thresholds'] if v['threshold'] == .5) for row in source['records']]
    advance = [v['right_reference_advance_from_initial'] for v in primary]
    assert advance[-1] > 0
    selected = []
    for fraction in [.25, .5, .75, 1.]:
        index = min(range(len(advance)), key=lambda i: abs(advance[i]-fraction*advance[-1]))
        row = source['records'][index]
        selected.append(dict(target_fraction_of_final_reference_advance=fraction,
            saved_state_index=index, time=row['time'], time_s=row['time']*units['time'],
            reference_right_tip_advance_m=advance[index]*units['length'],
            thresholds=row['thresholds']))
    paths = [Path(__file__), source_path, qualification_path, run_path]
    if args.compare_selection:
        old_path = E/(args.compare_selection+'.json')
        old = json.loads(old_path.read_text())
        assert old['case'] == source['case']
        assert len(old['records']) == len(selected)
        for a, b in zip(old['records'], selected):
            for key in ['saved_state_index', 'time', 'thresholds', 'target_fraction_of_final_reference_advance']:
                assert a[key] == b[key], key
        paths.append(old_path)
    output = E/(args.name+'.json')
    assert not output.exists()
    output.write_text(json.dumps(dict(case=source['case'], scope=__doc__,
        selection='Nearest saved reference advances to25/50/75/100percent of the final primary-threshold advance; retain duplicates.',
        primary_tip_threshold=.5, records=selected,
        duplicate_saved_indices=len({r['saved_state_index'] for r in selected}) != len(selected),
        physical_opening_resolution_verified=False, full_physics_acceptance_verified=False,
        bindings={str(p):sha(p) for p in paths}), indent=2)+'\n')
    print(output, [(r['saved_state_index'], r['time_s']) for r in selected], flush=True)


if __name__ == '__main__':
    main()
