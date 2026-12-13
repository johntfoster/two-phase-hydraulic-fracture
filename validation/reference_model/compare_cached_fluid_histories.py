"""Compare saved fluid-work receipts without repeating their evaluations."""
from pathlib import Path
import argparse
import hashlib
import json


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pair', nargs=2, action='append', required=True,
                        metavar=('SCALAR', 'CACHED'))
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    output = E/(args.name+'.json'); assert not output.exists()
    sha = lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    paths = [Path(__file__)]; comparisons = []
    for left, right in args.pair:
        sources = [E/(n+'.json') for n in [left, right]]
        scalar, cached = [json.loads(p.read_text()) for p in sources]
        for result in [scalar, cached]:
            assert result['passed']
            for p,h in result['bindings'].items(): assert sha(p) == h, p
        assert scalar['case'] == cached['case']
        assert scalar['relative_chemical_mass_gate'] == cached['relative_chemical_mass_gate'] == 2e-6
        assert len(scalar['records']) == len(cached['records']) > 0
        maximum = absolute = relative = 0.
        for expected, actual in zip(scalar['records'], cached['records']):
            assert expected['time'] == actual['time'] and expected['passed'] == actual['passed']
            scale = max(abs(expected['energy_rate']), abs(expected['physical_dissipation']),
                        abs(expected['chemical_source_power']), 1e-20)
            keys = [k for k in expected if isinstance(expected[k], float)
                    and k not in ['time', 'relative_chemical_mass_residual']]
            error = max(abs(expected[k]-actual[k]) for k in keys)
            maximum = max(maximum, error/scale); absolute = max(absolute, error)
            relative = max(relative, abs(expected['relative_chemical_mass_residual']-actual['relative_chemical_mass_residual']))
        comparisons.append(dict(case=scalar['case'], scalar=left, cached=right,
            intervals=len(scalar['records']), passed=maximum < 1e-10 and relative < 1e-10,
            maximum_normalized_power_or_remainder_difference=maximum,
            maximum_absolute_power_or_remainder_difference=absolute,
            maximum_relative_mass_work_defect_difference=relative))
        paths += sources
    receipt = dict(scope=__doc__, passed=all(r['passed'] for r in comparisons),
        comparisons=comparisons, comparison_gate=1e-10, original_chemical_mass_gate=2e-6,
        physical_history_acceptance_established=False,
        bindings={str(p):sha(p) for p in paths})
    output.write_text(json.dumps(receipt, indent=2)+'\n')
    print(output, receipt['passed'], flush=True)
    assert receipt['passed'], 'Preserve failed reader comparisons.'


if __name__ == '__main__':
    main()
