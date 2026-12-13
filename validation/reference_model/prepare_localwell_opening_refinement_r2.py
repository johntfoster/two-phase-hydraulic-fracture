"""Prepare a nested intermediate mesh with the same physical-water recipe.

Retain its material/library, numerical equations, static solver and tolerances.
Input-only mode executes no application. Actual execution requires that exact
input preflight; a separate owner enforces resources and independent audits.
"""
from pathlib import Path
import argparse
import json
import sys

import mpi_case_runner as runner
import prepared_intrinsic_pressure_gradient_elided_preparation as entry
from wilson_landis.verify_kgd_bracket_prefix import checked, sha


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--level', type=int, choices=[14,106,658], required=True)
    parser.add_argument('--guess-equilibrium', required=True)
    parser.add_argument('--guess-domain', required=True)
    parser.add_argument('--name', required=True)
    parser.add_argument('--guess', default='pressure-work-compliant-skeleton-low-permeability-localwell-n48-preparation-r1-prepare')
    parser.add_argument('--mpi-ranks', type=int, default=4)
    parser.add_argument('--input-only', action='store_true')
    parser.add_argument('--preflight')
    a = parser.parse_args()
    assert a.input_only or a.preflight
    E = Path('validation/evidence/reference-model')
    source_name = 'pressure-work-compliant-skeleton-low-permeability-localwell-n48-preparation-r1-prepare'
    source_path = E/(source_name+'.json'); source = checked(source_path)
    equilibrium_path = E/'pressure-work-compliant-skeleton-low-permeability-localwell-n48-preparation-r1-equilibrium-r1.json'
    assert checked(equilibrium_path)['passed']
    guess_path = E/(a.guess+'.json'); guess = checked(guess_path)
    assert guess['exit_code'] == 0 and guess['all_ranks_library_verified']
    assert guess['parameters']['material'] == source['parameters']['material']
    assert guess['library_sha256'] == source['library_sha256']
    guess_checks = [E/(n+'.json') for n in [a.guess_equilibrium,a.guess_domain]]
    for path in guess_checks:
        check = checked(path)
        assert check['passed'] and check['case'] == a.guess
    plan_path = E/'localwell-normal-preparation-hierarchy-r1.json'
    import_path = E/'localwell-n48-water-t1-normal8-16-import-r1.json'
    plan, imported = checked(plan_path), checked(import_path); assert imported['passed']
    assert plan['passed'] and plan['all_levels_nested'] and plan['final_mesh_identical_to_original_target']
    target = next(r for r in plan['records'] if r['level'] == a.level)
    app = Path(source['parameters']['app']).resolve()
    assert sha(app.parent/'lib/libfour_phase_fracture-opt.so.0') == source['library_sha256']
    manifest_path = Path(source['parameters']['physical_case_manifest'])
    assert sha(manifest_path) == source['parameters']['physical_case_manifest_sha256']
    data_path = Path('.agent-runtime/localwell-normal-refinement-physical-data-r1.json')
    content = json.dumps(checked(manifest_path)['prescribed_SI'],indent=2)+'\n'
    if data_path.exists(): assert data_path.read_text() == content
    else: data_path.write_text(content)
    original_run = runner.run
    def run(app,deck,base,runtime,name,parameters):
        assert parameters['stage'] == 'mechanical_preparation'
        assert parameters['material'] == source['parameters']['material']
        assert parameters['unit_scales_SI'] == source['parameters']['unit_scales_SI']
        assert parameters['beta_s'] == 1/parameters['material']['K_s']
        assert parameters['reference_mesh_sha256'] == target['mesh_sha256']
        dependencies = [Path(__file__),source_path,equilibrium_path,guess_path,plan_path,import_path,manifest_path,data_path,deck,*guess_checks]
        if a.input_only:
            output = E/(a.name+'-input-only.json'); assert not output.exists()
            output.write_text(json.dumps(dict(scope=__doc__,application_executed=False,
                input_prepared=True,parameters=parameters,deck=str(deck),deck_sha256=sha(deck),
                bindings={str(p):sha(p) for p in dependencies}),indent=2)+'\n')
            print(output,flush=True)
            return
        preflight_path = E/(a.preflight+'.json'); preflight = checked(preflight_path)
        assert preflight['input_prepared'] and not preflight['application_executed']
        assert preflight['deck_sha256'] == sha(deck), 'Actual input must equal the qualified preflight.'
        parameters = dict(parameters,opening_refinement_preflight=str(preflight_path),
            opening_refinement_plan=str(plan_path),normal_preparation_level=a.level,
            intermediate_level_is_not_resolution_evidence=True,
            opening_refinement_driver_source=str(Path(__file__)),
            opening_refinement_driver_sha256=sha(__file__))
        return original_run(app,deck,base,runtime,name,parameters)
    runner.run = run
    sys.argv = [sys.argv[0],'--name',a.name,'--prepare-only','--preparation-initial-guess',a.guess,
        '--grain-compliance','physical','--mpi-ranks',str(a.mpi_ranks),'--cells','48','--gas','0',
        '--physical-data-json',str(data_path),'--scale-pressure','1000000','--scale-time','1',
        '--mesh-file',target['mesh'],'--well-half-width','.125','--rate','.01','--dt','.05',
        '--end','1','--source-start-time','.05','--quadrature-order','SEVENTH','--app',str(app)]
    entry.main()


if __name__ == '__main__': main()
