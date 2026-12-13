"""Check a cancellation-resistant scalar increment identity before integration."""
from pathlib import Path
import hashlib
import json
import math


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    source = Path('validation/evidence/reference-model/storage-small-increment-original.json')
    data = json.loads(source.read_text())
    records = []
    for row in data['cases']:
        strain, increment, phi0 = row['base_strain'], row['increment'], row['solid_reference_fraction']
        exponent = .625/(.625/.98)/phi0 if row['damage'] == 0 else 0.
        old_log_mineral_volume = exponent*math.log1p(strain)
        log_mineral_increment = exponent*math.log1p(increment/(1+strain))
        volume_increment = increment-phi0*math.exp(old_log_mineral_volume)*math.expm1(log_mineral_increment)
        for phase, original in row['phases'].items():
            if not original['exact_rate']:
                assert original['computed_rate'] == 0
                continue
            density = .8 if phase == 'gas' else (1.2 if row['case'] == 'damaged_two_fluids' else 1.)
            saturation = row['saturation'] if phase == 'gas' else 1-row['saturation']
            stable = volume_increment*density*saturation/data['dt']
            error = abs(stable-original['exact_rate'])/abs(original['exact_rate'])
            assert error < 1e-12
            records.append(dict(case=row['case'], increment=increment, phase=phase,
                original_compiled_relative_error=original['relative_rate_error'],
                scalar_identity_relative_error=error, scalar_identity_rate=stable,
                reference_rate=original['exact_rate']))
    target = Path('validation/evidence/reference-model/storage-small-increment-scalar-identity.json')
    assert not target.exists()
    target.write_text(json.dumps(dict(scope='Scalar zero-pressure affine-strain identity checked '
        'against the independent 90-digit reference; candidate arithmetic only, not implemented '
        'in production and not a general multiphase/time-history verification',
        cases=records, source_sha256={str(source): digest(source), str(Path(__file__)): digest(__file__)}), indent=2)+'\n')
    print('Maximum scalar identity relative error:', max(r['scalar_identity_relative_error'] for r in records))


if __name__ == '__main__':
    main()
