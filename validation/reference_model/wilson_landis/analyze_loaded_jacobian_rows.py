"""Verify row partitions and compare numerical material tangent revisions."""
from pathlib import Path
import hashlib
import json
import math


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def unique(records, keys):
    result = {}
    for record in records:
        key = tuple(record[k] for k in keys)
        assert key not in result or result[key] == record
        result[key] = record
    return result


def verify(path):
    data = json.loads(path.read_text())
    assert data['diagnostic_completed'] and len(data['mapped_libraries']) == 4
    assert data['initial_nodal_field_continuity_defect'] == 0
    for source, expected in data['sha256'].items():
        assert digest(source) == expected, source
    for libraries in data['mapped_libraries'].values():
        for source, expected in libraries.items():
            assert digest(source) == expected, source
    global_rows = unique(data['rows'], ['variable', 'step'])
    blocks = unique(data['row_blocks'], ['column', 'row', 'step'])
    assert len(global_rows) == 6 and len(blocks) == 48
    worst = 0.
    for (column, step), global_row in global_rows.items():
        rows = [r for key, r in blocks.items() if key[0] == column and key[2] == step]
        assert len(rows) == 8
        for quantity in ['action_norm', 'error_norm']:
            combined = math.sqrt(sum(r[quantity] ** 2 for r in rows))
            defect = abs(combined - global_row[quantity]) / max(global_row[quantity], 1e-30)
            worst = max(worst, defect)
            assert defect < 1e-12
    return global_rows, blocks, dict(receipt_sha256=digest(path),
        unique_global_records=len(global_rows), unique_row_records=len(blocks),
        parsed_row_reports=len(data['row_blocks']), maximum_norm_reconstruction_relative_defect=worst)


def main():
    folder = Path('validation/evidence/reference-model')
    names = ['kgd-lobatto7-jacobian-displacement-row-blocks',
             'kgd-lobatto7-jacobian-spectral-corrected-row-blocks']
    stable = folder/'kgd-lobatto7-jacobian-stable-spectral-row-blocks.json'
    if stable.exists():
        names.append(stable.stem)
    baseline = None
    results = {}
    for name in names:
        global_rows, blocks, summary = verify(folder/(name+'.json'))
        if baseline is None:
            baseline = global_rows, blocks
        summary['identical_to_original_global_records'] = global_rows == baseline[0]
        summary['identical_to_original_row_records'] = blocks == baseline[1]
        summary['global_relative_errors'] = [dict(variable=k[0], step=k[1],
            relative_error=v['relative_error']) for k, v in global_rows.items()]
        results[name] = summary
    target = folder/('kgd-loaded-jacobian-row-analysis-stable.json' if stable.exists()
                    else 'kgd-loaded-jacobian-row-analysis.json')
    assert not target.exists()
    target.write_text(json.dumps(dict(scope='Fixed loaded-state directional diagnostic; '
        'row norms reconstruct global norms. Repeated MPI reports are not independent tests. '
        'These measurements do not establish nonlinear convergence or absence of branch crossings.',
        source_sha256=digest(__file__), results=results), indent=2)+'\n')
    print(target)


if __name__ == '__main__':
    main()
