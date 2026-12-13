"""Bind strain-branch measurements to residual-row differences."""
from pathlib import Path
import hashlib
import json
import math

from analyze_loaded_jacobian_rows import unique, verify


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    root = Path('validation/evidence/reference-model')
    rawfile = root/'kgd-lobatto7-jacobian-direction-branches.json'
    branchfile = root/'kgd-loaded-strain-branch-analysis.json'
    baselinefile = root/'kgd-lobatto7-jacobian-stable-spectral-row-blocks.json'
    global_rows, blocks, verification = verify(rawfile)
    branch = json.loads(branchfile.read_text())
    assert all(digest(p) == h for p, h in branch['source_sha256'].items())
    baseline = unique(json.loads(baselinefile.read_text())['rows'], ['variable', 'step'])
    shared = 0
    for key, row in global_rows.items():
        if key in baseline:
            for field in ['action_norm', 'fd_norm', 'error_norm', 'relative_error']:
                assert abs(row[field]-baseline[key][field]) <= 1e-12*max(abs(row[field]), 1e-30)
            shared += 1
    assert shared == 4
    measurements = []
    for crossing in branch['measurements']:
        key = crossing['column'], crossing['increment']
        rows = [r for k, r in blocks.items() if (k[0], k[2]) == key]
        mechanical = math.sqrt(sum(r['error_norm']**2 for r in rows if r['row'] in ['ux', 'uy']))
        pressure = math.sqrt(sum(r['error_norm']**2 for r in rows if r['row'] in ['pw', 'pressure_cell']))
        measurements.append(dict(**crossing, mechanical_row_error_norm=mechanical,
            pressure_row_error_norm=pressure, global_relative_error=global_rows[key]['relative_error']))
    changes = []
    for variable in ['ux', 'uy']:
        rows = sorted([r for r in measurements if r['column'] == variable], key=lambda r: -r['increment'])
        changes.append(dict(column=variable,
            mechanical_error_reduction_1em9_to_1em11=rows[0]['mechanical_row_error_norm']/rows[-1]['mechanical_row_error_norm'],
            pressure_error_growth_1em9_to_1em11=rows[-1]['pressure_row_error_norm']/rows[0]['pressure_row_error_norm']))
    paths = [rawfile, branchfile, baselinefile, Path(__file__),
             Path('validation/reference_model/wilson_landis/analyze_loaded_jacobian_rows.py')]
    target = root/'kgd-loaded-branch-row-diagnostic-summary.json'
    assert not target.exists()
    target.write_text(json.dumps(dict(scope='Measured branch crossings and row-error trends '
        'in the same exact perturbations; consistent with branch effects in mechanics and '
        'cancellation in pressure, without proving full tangent correctness or nonlinear convergence',
        row_verification=verification, identical_shared_directional_measurements=shared,
        measurements=measurements, changes=changes,
        source_sha256={str(p): digest(p) for p in paths}), indent=2)+'\n')
    print(json.dumps(changes, indent=2))


if __name__ == '__main__':
    main()
