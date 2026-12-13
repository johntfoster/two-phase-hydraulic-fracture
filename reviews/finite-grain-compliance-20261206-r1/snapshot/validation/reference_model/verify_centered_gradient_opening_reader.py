"""Qualify the centered reference Jacobian at captured localization points.

This checks the saved-field reader, not the assembled application gradient.
The source comparison preserves every other reader operation and tolerance.
"""
from pathlib import Path
import hashlib
import json


def main():
    base = Path(__file__).parent
    old = base / 'measure_centered_reference_opening.py'
    new = base / 'measure_centered_gradient_opening.py'
    before = 'F=np.eye(2)+u[e].T@G@np.linalg.inv(X[e].T@G)'
    after = 'F=np.eye(2)+u[e].T@G@np.linalg.inv((X[e]-X[e,8]).T@G)'
    assert old.read_text().count(before) == 1
    assert old.read_text().replace(before, after) == new.read_text()
    root = Path('validation/evidence/reference-model')
    witness = root / 'physical-water-normal16-localization-gradient-witness-r1.json'
    data = json.loads(witness.read_text())
    digest = lambda path: hashlib.sha256(Path(path).read_bytes()).hexdigest()
    for source, expected in data['bindings'].items():
        assert digest(source) == expected, source
    records = []
    for row in data['records']:
        samples = row['samples']
        assert len(samples) == 16
        maximum_relative = max(sample['centered_density_absolute_error'] /
                               abs(sample['high_precision_density']) for sample in samples)
        assert maximum_relative < 1e-9
        records.append(dict(reference_station=row['reference_station'],
                            points=len(samples),
                            maximum_centered_density_relative_error=maximum_relative,
                            maximum_original_density_relative_error=max(
                                sample['original_density_absolute_error'] /
                                abs(sample['high_precision_density']) for sample in samples)))
    paths = [Path(__file__), old, new, witness,
             base / 'measure_qualified_gradient_opening.py']
    out = root / 'centered-gradient-opening-reader-controls-r1.json'
    assert not out.exists()
    result = dict(scope=__doc__, records=records,
                  identity='The QUAD9 shape gradients sum to zero, so subtracting the cell center from reference coordinates preserves the exact Jacobian.',
                  gradient_reference='Seventy-digit shape gradients at identical saved natural coordinates and the same background gradient.',
                  integration_tolerance=1e-9,
                  tolerance_changed=False,
                  complete_localization_verified=False,
                  assembled_MOOSE_gradient_verified=False,
                  bindings={str(path): digest(path) for path in paths}, passed=True)
    out.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(records, indent=2))


if __name__ == '__main__':
    main()
