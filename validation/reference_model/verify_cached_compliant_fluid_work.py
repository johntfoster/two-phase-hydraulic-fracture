"""Compare complete cached fluid-work histories with scalar references."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import time
from audit_cached_compliant_fluid_work import audit


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name', required=True)
    args = parser.parse_args(); os.sched_setaffinity(0, {6})
    E = Path('validation/evidence/reference-model')
    output = E/(args.name+'.json'); assert not output.exists()
    names = ['solid-fluid-a11-water-n24-fluid-work-r1',
        'solid-fluid-a11-zero-water-n24-fluid-work-r1',
        'gas-water-n24-four-step-fluid-work-r1',
        'scalar-last-zero-gas-water-n24-fluid-work-r1',
        'explicit-physical-grain-graded-water-audit-fluid-work-r1',
        'explicit-zero-grain-graded-water-audit-fluid-work-r1']
    sha = lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    paths = [Path(__file__)]; comparisons = []
    for index, name in enumerate(names):
        source = E/(name+'.json'); scalar = json.loads(source.read_text())
        assert scalar['passed']
        for p,h in scalar['bindings'].items(): assert sha(p) == h, p
        mechanical = [Path(p).stem for p in scalar['bindings'] if p.endswith('.json')
                      and ('essential-work' in p or 'mechanical' in p)]
        assert len(mechanical) == 1
        if index == 0:
            target = E/'cached-fluid-water-control-r1.json'
            result = json.loads(target.read_text())
        else:
            generated_name = args.name+f'-case{index}'
            target = E/(generated_name+'.json'); assert not target.exists()
            start = time.perf_counter()
            result = audit(scalar['case'], mechanical[0], generated_name)
            result['wall_seconds'] = time.perf_counter()-start
            target.write_text(json.dumps(result, indent=2)+'\n')
        for p,h in result['bindings'].items(): assert sha(p) == h, p
        assert result['case'] == scalar['case'] and result['passed']
        assert len(result['records']) == len(scalar['records']) > 0
        maximum = relative = absolute = 0.
        for expected, actual in zip(scalar['records'], result['records']):
            assert expected['time'] == actual['time'] and expected['passed'] == actual['passed']
            scale = max(abs(expected['energy_rate']), abs(expected['physical_dissipation']),
                        abs(expected['chemical_source_power']), 1e-20)
            keys = [k for k in expected if isinstance(expected[k], float)
                    and k not in ['time', 'relative_chemical_mass_residual']]
            error = max(abs(expected[k]-actual[k]) for k in keys)
            absolute = max(absolute, error); maximum = max(maximum, error/scale)
            relative = max(relative, abs(expected['relative_chemical_mass_residual']-actual['relative_chemical_mass_residual']))
        passed = maximum < 1e-10 and relative < 1e-10
        comparisons.append(dict(case=scalar['case'], intervals=len(result['records']),
            passed=passed, maximum_absolute_power_or_remainder_difference=absolute,
            maximum_normalized_power_or_remainder_difference=maximum,
            maximum_relative_mass_work_defect_difference=relative))
        paths.extend([source, target])
        print(comparisons[-1], flush=True)
    receipt = dict(scope=__doc__, passed=all(r['passed'] for r in comparisons),
        comparisons=comparisons, comparison_gate=1e-10, original_chemical_mass_gate=2e-6,
        volume_facet_and_remainder_assembly_unchanged=True,
        covers_water_gas_water_physical_zero_compliance_and_graded_mesh=True,
        full_growing_history_or_propagation_verified=False,
        bindings={str(p):sha(p) for p in paths})
    output.write_text(json.dumps(receipt, indent=2)+'\n')
    print(output, receipt['passed'], flush=True)
    assert receipt['passed'], 'Preserve failed cached-reader comparisons.'


if __name__ == '__main__':
    main()
