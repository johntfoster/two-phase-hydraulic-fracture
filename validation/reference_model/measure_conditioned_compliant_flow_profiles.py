"""Measure saved intrinsic profiles using qualified thin-cell reconstruction.

Retain the original section quadrature, trace accounting, opening candidates
and slit limitations. The conditioned inverse and tensor-line derivatives
alter only evaluation of the same saved finite-element polynomials.
"""
from pathlib import Path
import argparse
import hashlib
import json
import types

import conditioned_opening_geometry as geometry
import measure_intrinsic_flow_profiles as workflow
from conditioned_compliant_flow_profiles import reconstruct


def conditioned_phase_section():
    original = workflow.phase_section
    context = dict(original.__globals__, inverse_map=geometry.inverse_map,
                   mesh_section=geometry.mesh_section)
    return types.FunctionType(original.__code__, context, argdefs=original.__defaults__)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case')
    parser.add_argument('--opening', required=True)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    run_path = E/(args.case+'.json')
    run = json.loads(run_path.read_text())
    params = run['parameters']
    assert run['exit_code'] == 0 and run['all_ranks_library_verified']
    beta = params['beta_s']
    choice = params['grain_compliance_choice']
    assert beta == params['material']['beta_s'] == (1/params['material']['K_s'] if choice == 'physical' else 0.)
    sha = lambda path: hashlib.sha256(Path(path).read_bytes()).hexdigest()
    controls = [E/(stem+'.json') for stem in
                ['conditioned-current-opening-map-inverse-r1',
                 'conditioned-compliant-flow-reconstruction-r2',
                 'finite-grain-compliance-field-reference-r1',
                 'conditioned-current-section-profiles-controls-r1']]
    for path in [run_path, *controls]:
        data = json.loads(path.read_text())
        if path != run_path: assert data['passed']
        for source, digest in data['bindings'].items(): assert sha(source) == digest, source
    workflow.phase_section = conditioned_phase_section()
    workflow.inverse_map = geometry.inverse_map
    workflow.reconstruct = lambda *values: reconstruct(*values, beta_s=beta)
    workflow.main()
    out = E/(args.name+'.json')
    result = json.loads(out.read_text())
    paths = [Path(__file__), Path(geometry.__file__),
             Path(__file__).with_name('conditioned_compliant_flow_profiles.py'), *controls]
    result.update(conditioned_profile_scope=__doc__, beta_s=beta, grain_compliance_choice=choice,
                  flow_closure='phase-volume-weighted intrinsic Newtonian shear',
                  numerical_evaluation='conditioned current inverse and tensor-line polynomial derivatives',
                  physical_viscosity_opening_range_established=False,
                  geometry_and_reconstruction_controls=[str(path) for path in controls])
    result['bindings'].update({str(path): sha(path) for path in paths})
    out.write_text(json.dumps(result,indent=2)+'\n')


if __name__ == '__main__':
    main()
