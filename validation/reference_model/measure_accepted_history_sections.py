"""Measure diagnostic opening and flow sections from immutable accepted data.

Use the qualified centered geometry and finite-compliance reconstruction.
Exact completed-history controls are required before adopting a snapshot
measurement. Closed work and physical opening resolution remain separate.
"""
from pathlib import Path
import argparse
import hashlib
import json
import sys
import types

from accepted_history_snapshot import require_closed_history_data
from accepted_history_section_readers import load
import conditioned_opening_geometry as geometry
from conditioned_compliant_flow_profiles import reconstruct


def main():
    parser = argparse.ArgumentParser(description=__doc__, add_help=False)
    parser.add_argument('--mode', choices=['opening', 'flow'], required=True)
    parser.add_argument('--domain-gate', required=True)
    parser.add_argument('--reference')
    args, remaining = parser.parse_known_args()
    case = remaining[0]
    assert '--name' in remaining
    name = remaining[remaining.index('--name')+1]
    E = Path('validation/evidence/reference-model')
    output = E/(name+'.json')
    assert not output.exists()
    run_path = E/(case+'.json')
    run = json.loads(run_path.read_text())
    assert require_closed_history_data(run) and run['all_ranks_library_verified']
    params = run['parameters']
    assert params['grain_compliance_choice'] == 'physical'
    beta = params['beta_s']
    assert beta == params['material']['beta_s'] == 1/params['material']['K_s']
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    domain_path = E/(args.domain_gate+'.json')
    controls = [E/(stem+'.json') for stem in [
        'conditioned-current-opening-map-inverse-r1',
        'centered-reference-opening-map-controls-r1',
        'centered-gradient-opening-reader-controls-r1',
        'conditioned-compliant-flow-reconstruction-r2',
        'finite-grain-compliance-field-reference-r1',
        'conditioned-current-section-profiles-controls-r1']]
    for path in [run_path, domain_path, *controls]:
        record = json.loads(path.read_text())
        if path != run_path:
            assert record['passed']
        for p, h in record['bindings'].items():
            assert sha(p) == h, p
    assert json.loads(domain_path.read_text())['case'] == case
    if args.mode == 'opening':
        module, manifest = load('measure_centered_gradient_opening')
        module.inverse_map, module.mesh_section = geometry.inverse_map, geometry.mesh_section
    else:
        module, manifest = load('measure_intrinsic_flow_profiles')
        original = module.phase_section
        context = dict(original.__globals__, inverse_map=geometry.inverse_map, mesh_section=geometry.mesh_section)
        module.phase_section = types.FunctionType(original.__code__, context, argdefs=original.__defaults__)
        module.inverse_map = geometry.inverse_map
        module.reconstruct = lambda *values: reconstruct(*values, beta_s=beta)
    sys.argv = [str(module.__file__), *remaining]
    module.main()
    result = json.loads(output.read_text())
    paths = [Path(__file__), manifest, run_path, domain_path, Path(geometry.__file__),
             Path(__file__).with_name('conditioned_compliant_flow_profiles.py'), *controls]
    exact = False
    if args.reference:
        reference_path = E/(args.reference+'.json')
        reference = json.loads(reference_path.read_text())
        for p, h in reference['bindings'].items():
            assert sha(p) == h, p
        assert reference['records'] == result['records'], 'Completed-case section records differ.'
        paths.append(reference_path)
        exact = True
    result.update(accepted_history_section_scope=__doc__,
        accepted_history_snapshot=run.get('accepted_history_snapshot', False),
        source_run_completion_verified=False, snapshot_restart_qualified=False,
        full_physics_acceptance_verified=False, beta_s=beta,
        grain_compliance_choice=params['grain_compliance_choice'],
        flow_closure='phase-volume-weighted intrinsic Newtonian shear',
        numerical_evaluation='centered reference map, conditioned current inverse and tensor-line derivatives',
        completed_reference_records_exactly_reproduced=exact,
        physical_viscosity_opening_range_established=False)
    result['bindings'].update({str(p): sha(p) for p in paths})
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(output, 'exact completed reference:', exact, flush=True)


if __name__ == '__main__':
    main()
