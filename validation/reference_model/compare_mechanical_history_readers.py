"""Compare scalar and batched mechanical work, retaining physical failures."""
from pathlib import Path
import argparse
import hashlib
import json


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--scalar', required=True)
    parser.add_argument('--batched', required=True)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    directory = Path('validation/evidence/reference-model')
    output = directory/(args.name+'.json')
    assert not output.exists()
    paths = [directory/(name+'.json') for name in [args.scalar, args.batched]]
    scalar, batched = [json.loads(p.read_text()) for p in paths]
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    for result in [scalar, batched]:
        for path, digest in result['bindings'].items():
            assert sha(path) == digest, path
    assert scalar['case'] == batched['case']
    assert scalar['beta_s'] == batched['beta_s']
    assert scalar['relative_work_gate'] == batched['relative_work_gate'] == 2e-6
    assert len(scalar['records']) == len(batched['records']) > 0
    powers = ['material_pressure_potential_direction_power', 'damage_dissipation',
              'darcy_heating', 'intrinsic_shear_heating', 'pressure_volume_work',
              'centered_pressure_fraction_face_work', 'integrated_by_parts_pressure_work',
              'pressure_integration_by_parts_quadrature_difference', 'absolute_weak_work_defect']
    absolute = normalized = relative = 0.
    failed = []
    for index, (expected, actual) in enumerate(zip(scalar['records'], batched['records']), 1):
        for key in ['time', 'new_upper_damage_vertices', 'passed']:
            assert expected[key] == actual[key], (index, key)
        if not expected['passed']:
            failed.append(index)
        scale = max(abs(expected['material_pressure_potential_direction_power']),
                    abs(sum(expected[k] for k in ['damage_dissipation', 'darcy_heating', 'intrinsic_shear_heating'])),
                    abs(expected['pressure_volume_work']+expected['centered_pressure_fraction_face_work']), 1e-20)
        error = max(abs(expected[key]-actual[key]) for key in powers)
        absolute = max(absolute, error)
        normalized = max(normalized, error/scale)
        relative = max(relative, abs(expected['relative_weak_work_defect']-actual['relative_weak_work_defect']))
    assert scalar['passed'] == batched['passed']
    passed = normalized < 1e-10 and relative < 1e-10
    paths.append(Path(__file__))
    result = dict(scope=__doc__, passed=passed, case=scalar['case'],
                  intervals=len(scalar['records']), physical_work_passed=scalar['passed'],
                  failed_physical_intervals=failed, physical_failure_classification_identical=True,
                  maximum_absolute_power_difference=absolute,
                  maximum_normalized_power_difference=normalized,
                  maximum_relative_work_defect_difference=relative,
                  normalized_comparison_gate=1e-10, original_physical_work_gate=2e-6,
                  physical_acceptance_established=False,
                  bindings={str(p): sha(p) for p in paths})
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(output, passed, normalized, relative, flush=True)
    assert passed


if __name__ == '__main__':
    main()
