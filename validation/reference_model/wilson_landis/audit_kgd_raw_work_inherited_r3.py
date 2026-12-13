"""Reassemble raw KGD work on new intervals and retain an exact audited prefix.

Keep the original work-audit bytecode and all exterior checks. Require the previously qualified two-history controls. An optional complete
full-reassembly comparison verifies additional target histories. A target
physical suite is not assumed complete before this raw-work stage. A raw failed work row stays failed; its separate
constraint-work correction remains necessary.
"""
from pathlib import Path
import argparse
import builtins
import json
import os
import re
import types

import audit_direct_circular_precision_stricter_damage as direct
import verify_circular_kgd_work as original
from circular_kgd_fields import Fields
from run_clock_qualified_kgd_audit_r2 import qualify_clock
from verify_kgd_bracket_prefix import checked, sha, compare_prefix


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case')
    parser.add_argument('--source', required=True)
    parser.add_argument('--mass', required=True)
    parser.add_argument('--compare-full')
    parser.add_argument('--cpu', required=True, type=int)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    os.sched_setaffinity(0, {args.cpu})
    E = Path('validation/evidence/reference-model')
    B = Path('build/reference-model/wilson-landis')
    output = E / (args.name + '.json')
    assert not output.exists()
    paths = [Path(__file__), Path(original.__file__), Path(direct.__file__),
             Path('validation/reference_model/wilson_landis/run_clock_qualified_kgd_audit_r2.py')]

    def read(name):
        path = E / (name + '.json')
        value = checked(path)
        paths.append(path)
        return value

    source_run, target_run = read(args.source), read(args.case)
    assert source_run['exit_code'] == target_run['exit_code'] == 0
    assert source_run['all_ranks_library_verified'] and target_run['all_ranks_library_verified']
    assert source_run['library_sha256'] == target_run['library_sha256']
    for key in ['G', 'K', 'K_s', 'Gc', 'ell_s', 'reference_solid_fraction',
                'beta_s', 'opening_scale', 'time_scale', 'water_bulk', 'printed_trace',
                'apparent_viscosity_geometry', 'modes', 'radius', 'exterior_G',
                'exterior_K', 'exterior_faces']:
        assert source_run['parameters'][key] == target_run['parameters'][key], key
    prefix = compare_prefix(B / (args.source + '.e'), B / (args.case + '.e'))
    first, total = prefix['prefix_frames'], prefix['complete_frames']
    assert total > first > 1
    source_suite = read(args.source + '-constraint-audits-r3-execution')
    assert source_suite['passed'] and source_suite['physical_tolerances_unchanged']
    control = read('KGD-inherited-raw-work-two-history-qualification-r1')
    assert control['passed'], 'The two full-reassembly controls must remain qualified.'
    source_raw_path = Path(source_suite['original_short_run_work'])
    source_raw = checked(source_raw_path)
    paths.append(source_raw_path)
    source_mass_path = Path(next(r['receipt'] for r in source_suite['stages'] if r['label'] == 'mass'))
    source_mass = checked(source_mass_path)
    paths.append(source_mass_path)
    mass = read(args.mass)
    assert mass['passed'] and mass['case'] == args.case
    assert mass['scalar_precision_qualification']['passed']
    assert mass['original_mass_audit_bytecode_unchanged']
    assert len(source_raw['records']) == first - 1
    assert mass['power_components'].keys() == source_mass['power_components'].keys()
    for key, values in source_mass['power_components'].items():
        assert values == mass['power_components'][key][:first], key
    clock_checks = []

    class ClockFields(direct.DirectExtendedFields):
        def __init__(self, case):
            run = checked(E / (case + '.json'))
            p = run['parameters']
            assert run['exit_code'] == 0 and run['all_ranks_library_verified']
            assert p['beta_s'] == 0 and p['stage'] == 'coupled_loading'
            assert p['grain_compliance_choice'] == 'explicit_zero'
            Fields.__init__(self, case)
            deck = Path(run['command'][run['command'].index('-i') + 1])
            values = re.findall(r'^  timestep_tolerance = (.+)$', deck.read_text(), re.M)
            assert len(values) == 1 and float(values[0]) == p['timestep_tolerance']
            clock_checks.append(qualify_clock(float(self.times[-1]), p['end'],
                                            float(values[0]), p['time_scale']))
            assert sha(self.exodus) == run['bindings'][str(self.exodus)]

    def selected_range(*values):
        if values == (1, total):
            return builtins.range(first, total)
        return builtins.range(*values)

    context = dict(original.audit.__globals__, Fields=ClockFields, range=selected_range)
    audit = types.FunctionType(original.audit.__code__, context)
    assert audit.__code__.co_code == original.audit.__code__.co_code
    result = audit(args.case, args.mass)
    fresh = result['records']
    assert len(fresh) == total - first
    result['records'] = [*source_raw['records'], *fresh]
    assert len(result['records']) == total - 1
    result['passed'] = bool(result['passed'] and all(r['passed'] for r in source_raw['records']))
    full = None
    compared = []
    if args.compare_full:
        full = read(args.compare_full)
        assert full['case'] == args.case
        for key, value in result.items():
            if key != 'bindings':
                assert value == full[key], key
                compared.append(key)
    assert compare_prefix(B / (args.source + '.e'), B / (args.case + '.e')) == prefix
    qualification = direct.qualify(ClockFields(args.case).data)
    assert qualification['passed']
    paths.extend([B / (args.source + '.e'), B / (args.case + '.e')])
    result.update(scope=__doc__, optimization_qualification_passed=bool(full), inherited_coverage_verified=True,
        original_work_audit_bytecode_unchanged=True,
        audit_bytecode_unchanged=True,
        exterior_assembly_and_checks_run_on_every_state=True,
        original_work_acceptance_gate_unchanged=True,
        raw_failure_status_preserved=(result['passed'] == full['passed']) if full else None,
        coverage_mode='exact qualified prefix plus original bulk assembly on new intervals',
        source_case=args.source, inherited_intervals=first - 1,
        freshly_assembled_intervals=total - first, prefix_proof=prefix,
        scalar_precision_qualification=qualification, endpoint_clock_checks=clock_checks,
        complete_physical_result_equality=(dict(passed=True, keys=compared,
            full_interval_count=total - 1, all_record_values_exact=True) if full else None),
        target_suite_qualification_claimed=False,
        target_suite_not_assumed_passed_before_raw_work=True,
        physical_tolerances_changed=False,
        full_KGD_agreement_verified=False)
    result['bindings'].update({str(path): sha(path) for path in paths})
    output.write_text(json.dumps(result, indent=2) + '\n')
    print(output, 'full-result comparison', bool(full), 'raw work passed', result['passed'], flush=True)


if __name__ == '__main__':
    main()
