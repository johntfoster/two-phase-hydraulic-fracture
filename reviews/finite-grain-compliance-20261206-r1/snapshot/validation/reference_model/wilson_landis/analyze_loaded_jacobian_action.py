"""Verify and summarize the distributed loaded-state tangent measurement."""
from pathlib import Path
import hashlib
import json


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    source = Path('validation/evidence/reference-model/kgd-lobatto7-loaded-jacobian-action-probe-replay.json')
    run = json.loads(source.read_text())
    assert run['diagnostic_completed'] and run['diagnostic_exit_code'] == 1
    assert run['initial_nodal_field_continuity_defect'] == 0
    assert len(run['mapped_libraries']) == 4
    for path, expected in run['sha256'].items():
        assert digest(path) == expected, path
    for rank, libraries in run['mapped_libraries'].items():
        assert libraries, rank
        for path, expected in libraries.items():
            assert digest(path) == expected, path
    unique, counts = {}, {}
    for row in run['rows']:
        key = row['variable'], row['step']
        assert key not in unique or unique[key] == row, 'MPI reports disagree'
        unique[key] = row
        counts[key] = counts.get(key, 0)+1
    assert len(unique) == 18 and set(counts.values()) == {4}
    summary = []
    for variable in ['ux', 'uy', 'qx', 'qy', 'pw', 'pressure_cell']:
        rows = sorted((row for (name, _), row in unique.items() if name == variable),
                      key=lambda row: row['step'], reverse=True)
        summary.append(dict(variable=variable, rows=rows,
            minimum_relative_error=min(r['relative_error'] for r in rows),
            maximum_relative_error=max(r['relative_error'] for r in rows)))
    result = dict(scope='Eighteen unique distributed Jacobian-action measurements at a loaded accepted crack state; no blanket tangent or physical-convergence verdict',
        initial_field_enrichment_inventory_continuity_defect=0., ranks=4,
        exact_duplicate_reports_per_measurement=4, variables=summary,
        interpretation=dict(
            flux='Maximum relative error1.24e-10 in the checked directions.',
            pressure='Relative errors5.01e-8 to5.85e-7 grow as the increment decreases; larger increments are needed to distinguish cancellation from truncation.',
            displacement='Errors decrease with the increment, reaching1.21e-5 and8.07e-5. Finer increments and branch-sensitive checks remain required; these results do not establish either a tangent defect or its absence.'),
        source_sha256={str(source): digest(source), str(Path(__file__)): digest(__file__)})
    output = source.with_name('kgd-loaded-jacobian-action-analysis.json')
    assert not output.exists()
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
