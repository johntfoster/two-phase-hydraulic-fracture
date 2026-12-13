"""Retain both section quadratures to estimate profile-sampling uncertainty.

The underlying current-normal material reconstruction and section integrator
remain unchanged. Compare the recorded 8/16-order interpolants phase by phase;
this is a sampling estimate, not a rigorous error bound or mesh convergence.
"""
from pathlib import Path
import argparse
import hashlib
import json
import sys

import measure_deformed_normal_flow as original
from opening_profile_comparison import compare_profiles


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('case'); p.add_argument('--opening', required=True)
    p.add_argument('--name', required=True); p.add_argument('--domain-gate', required=True)
    a = p.parse_args()
    E = Path('validation/evidence/reference-model')
    out = E/(a.name+'.json'); stage = a.name+'-original-profile'
    staged = E/(stage+'.json')
    assert not out.exists() and not staged.exists()
    control = E/'opening-profile-refinement-comparison-controls-r1.json'
    check = json.loads(control.read_text()); assert check['passed']
    sha = lambda path: hashlib.sha256(Path(path).read_bytes()).hexdigest()
    for path, digest in check['bindings'].items(): assert sha(path) == digest, path
    captured = []
    section = original.phase_section

    def capture(*args, **kwargs):
        result = section(*args, **kwargs)
        captured.append(result)
        return result

    original.phase_section = capture
    saved_argv = sys.argv
    try:
        sys.argv = [original.__file__, a.case, '--opening', a.opening,
                    '--name', stage, '--domain-gate', a.domain_gate]
        original.main()
    finally:
        original.phase_section = section
        sys.argv = saved_argv
    result = json.loads(staged.read_text())
    profiles = [r for r in result['records'] if 'profile' in r]
    assert len(captured) == 2*len(profiles)
    comparisons = []
    for index, row in enumerate(profiles):
        coarse, fine = captured[2*index:2*index+2]
        assert coarse['quadrature_order'] == 8 and fine['quadrature_order'] == 16
        assert fine == row['profile']
        comparison = compare_profiles(coarse, fine)
        row['profile_quadrature8'] = coarse
        row['profile_quadrature8_to16_comparison'] = comparison
        comparisons.append(dict(time=row['time'], reference_station=row['reference_station'],
                                interval_kind=row['interval_kind'], comparison=comparison))
    result.update(scope=__doc__, original_profile_receipt=str(staged),
        phase_profiles_at_both_quadratures_retained=True,
        source_profile_sampling_estimates=comparisons,
        source_profile_sampling_error_rigorously_bounded=False,
        physical_viscosity_opening_range_established=False)
    paths = [Path(__file__), Path(original.__file__), staged, control,
             Path(__file__).with_name('opening_profile_comparison.py')]
    result['bindings'].update({str(path): sha(path) for path in paths})
    temporary = out.with_suffix('.tmp')
    temporary.write_text(json.dumps(result, indent=2)+'\n'); temporary.replace(out)
    print(out, flush=True)


if __name__ == '__main__': main()
