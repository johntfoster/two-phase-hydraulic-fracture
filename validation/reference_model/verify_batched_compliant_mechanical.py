"""Cross-check complete batched mechanical ledgers against scalar histories.

Cover physical and zero grain compliance, water and capillary gas--water,
uniform and graded meshes. Keep original work/trace/root gates and require
the fraction-gradient omission control to fail those physical work gates.
"""
from pathlib import Path
import argparse
import hashlib
import json
import os
from audit_batched_compliant_mechanical import audit


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    os.sched_setaffinity(0, {6})
    E = Path('validation/evidence/reference-model')
    output = E/(args.name+'.json')
    assert not output.exists()
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    names = ['solid-fluid-a11-water-n24-mechanical-r1', 'solid-fluid-a11-zero-water-n24-mechanical-r1',
             'gas-water-n24-four-step-mechanical-r1', 'scalar-last-zero-gas-water-n24-mechanical-r1',
             'explicit-physical-grain-graded-water-audit-mechanical-r1',
             'explicit-zero-grain-graded-water-audit-mechanical-r1']
    paths = [Path(__file__), Path(__file__).with_name('audit_batched_compliant_mechanical.py')]
    comparisons = []
    power_keys = ['material_pressure_potential_direction_power', 'damage_dissipation', 'darcy_heating',
                  'intrinsic_shear_heating', 'pressure_volume_work', 'centered_pressure_fraction_face_work',
                  'integrated_by_parts_pressure_work', 'pressure_integration_by_parts_quadrature_difference',
                  'absolute_weak_work_defect']
    for index, name in enumerate(names):
        reference_path = E/(name+'.json')
        reference = json.loads(reference_path.read_text())
        assert reference['passed']
        for p, h in reference['bindings'].items():
            assert sha(p) == h, p
        if index == 2:
            result_path = E/'batched-mechanical-capillary-active-entropy-control-r1.json'
            result = json.loads(result_path.read_text())
            for p, h in result['bindings'].items():
                assert sha(p) == h, p
        else:
            result_path = E/(args.name+f'-case{index}.json')
            assert not result_path.exists()
            result = audit(reference['case'])
            result_path.write_text(json.dumps(result, indent=2)+'\n')
        assert result['case'] == reference['case'] and result['beta_s'] == reference['beta_s']
        assert result['passed']
        assert len(result['records']) == len(reference['records'])
        maximum_absolute = maximum_normalized = maximum_relative_work = 0.
        for actual, expected in zip(result['records'], reference['records']):
            for key in ['time', 'new_upper_damage_vertices', 'passed']:
                assert actual[key] == expected[key], key
            scale = max(abs(expected['material_pressure_potential_direction_power']),
                abs(expected['damage_dissipation']+expected['darcy_heating']+expected['intrinsic_shear_heating']),
                abs(expected['pressure_volume_work']+expected['centered_pressure_fraction_face_work']), 1e-20)
            errors = [abs(actual[key]-expected[key]) for key in power_keys]
            maximum_absolute = max(maximum_absolute, *errors)
            maximum_normalized = max(maximum_normalized, max(errors)/scale)
            maximum_relative_work = max(maximum_relative_work,
                abs(actual['relative_weak_work_defect']-expected['relative_weak_work_defect']))
        for key in ['maximum_essential_displacement_increment', 'maximum_fixed_seed_damage_increment',
                    'homogeneous_essential_test_passed', 'relative_work_gate', 'fraction_root_consistency_gate']:
            assert result[key] == reference[key], key
        assert maximum_normalized < 1e-10
        assert maximum_relative_work < 1e-10
        comparisons.append(dict(case=result['case'], beta_s=result['beta_s'], intervals=len(result['records']),
            maximum_absolute_power_difference=maximum_absolute, maximum_normalized_power_difference=maximum_normalized,
            maximum_relative_work_defect_difference=maximum_relative_work,
            batched_wall_seconds=result['wall_seconds'], batched_cpu_seconds=result['cpu_seconds']))
        paths.extend([reference_path, result_path])
        print('Compared', result['case'], maximum_normalized, maximum_relative_work, flush=True)
    negative_path = E/'batched-mechanical-omitted-fraction-gradient-control-r1.json'
    negative = json.loads(negative_path.read_text())
    for p, h in negative['bindings'].items():
        assert sha(p) == h, p
    assert negative['omit_fraction_gradient'] and not negative['passed']
    assert any(not r['passed'] for r in negative['records'])
    paths.append(negative_path)
    output.write_text(json.dumps(dict(scope=__doc__, passed=True, comparisons=comparisons,
        normalized_comparison_gate=1e-10, relative_work_difference_gate=1e-10,
        original_physical_work_gate=2e-6, physical_gates_unchanged=True,
        omitted_fraction_gradient_rejected=True,
        omitted_fraction_gradient_maximum_relative_work_defect=max(r['relative_weak_work_defect'] for r in negative['records']),
        physical_propagating_opening_verified=False,
        bindings={str(p):sha(p) for p in paths}), indent=2)+'\n')
    print(output, 'passed', flush=True)


if __name__ == '__main__':
    main()
