"""Refine saved-section quadrature without changing the finite-element fields.

Trace ct-flow-relative-gradient and ct-flow-viscous-dissipation through the
qualified explicit-compliance reader. This check measures integration and
sampled-profile sensitivity; it establishes neither physical walls nor mesh
resolution of a propagating opening.
"""
from pathlib import Path
import argparse
import hashlib
import json
import sys

import numpy as np
import measure_compliant_flow_profiles as entry


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('baseline')
    p.add_argument('--order', type=int, required=True)
    p.add_argument('--name', required=True)
    a = p.parse_args()
    assert a.order >= 32 and a.order % 2 == 0
    E = Path('validation/evidence/reference-model')
    baseline_path = E/(a.baseline+'.json')
    baseline = json.loads(baseline_path.read_text())
    sha = lambda path: hashlib.sha256(Path(path).read_bytes()).hexdigest()
    for path, digest in baseline['bindings'].items():
        assert sha(path) == digest, path
    assert baseline['grain_compliance_choice'] == 'physical'
    original = entry.workflow.phase_section

    def refined(*args, order):
        assert order in (8, 16)
        return original(*args, order=a.order//2 if order == 8 else a.order)

    entry.workflow.phase_section = refined
    opening = next(Path(path).stem for path in baseline['bindings']
                   if path.endswith('-opening.json'))
    sys.argv = [sys.argv[0], baseline['case'], '--opening', opening,
                '--name', a.name]
    try:
        entry.main()
    finally:
        entry.workflow.phase_section = original
    target = E/(a.name+'.json')
    result = json.loads(target.read_text())
    def key(row):
        return row['time'], row['reference_station'], row.get('interval_kind')
    old = {key(row): row for row in baseline['records']}
    comparisons = []
    for row in result['records']:
        if 'profile' not in row:
            continue
        previous = old[key(row)]
        assert previous['profile']['quadrature_order'] == 16
        assert row['profile']['quadrature_order'] == a.order
        row['sample_quadrature_integral_differences'] = row.pop(
            'sample_quadrature8_to16_integral_differences')
        row['sample_quadrature_orders'] = [a.order//2, a.order]
        changes = {}
        for quantity, values in row['profile']['integrated'].items():
            before = np.asarray(previous['profile']['integrated'][quantity])
            after = np.asarray(values)
            changes[quantity] = dict(previous=before.tolist(), refined=after.tolist(),
                                     difference=(after-before).tolist())
        localization = []
        for before, after in zip(previous['phase_diagnostics'], row['phase_diagnostics']):
            assert before['phase'] == after['phase']
            localization.append(dict(phase=after['phase'], **{
                field: dict(previous=before[field]['span_5_95'],
                            refined=after[field]['span_5_95'])
                for field in ['velocity_gradient_localization',
                              'shear_heating_localization', 'volume_flux_localization']}))
        comparisons.append(dict(time=row['time'], reference_station=row['reference_station'],
                                interval_kind=row['interval_kind'], integrals=changes,
                                sampled_localization=localization))
    result.update(quadrature_refinement_scope=__doc__, baseline=str(baseline_path),
                  baseline_quadrature_order=16, refined_quadrature_order=a.order,
                  comparisons=comparisons, mesh_convergence_verified=False)
    result['bindings'].update({str(path): sha(path) for path in [Path(__file__), baseline_path]})
    target.write_text(json.dumps(result, indent=2)+'\n')
    print(target, 'refined order', a.order, flush=True)


if __name__ == '__main__':
    main()
