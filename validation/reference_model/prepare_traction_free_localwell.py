"""Prepare the physical water case with a traction-free exterior and rigid pins.

The clamped physical case supplies the material, mesh, seed and initial guess.
Only essential displacement data change. This is a new equilibrium, not a
transferred qualification or a propagating-flow result.
"""
from pathlib import Path
import argparse
import copy
import json
import os
import subprocess
import sys
import types

import mpi_case_runner as runner
sys.path.insert(0, str(Path(__file__).resolve().parent / 'wilson_landis'))
from verify_kgd_bracket_prefix import checked, sha


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--execute', action='store_true')
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    name = 'localwell-n48-traction-free-preparation-r1'
    runtime = Path('.agent-runtime/reference-model') / name
    config_path = E / (name + '-input-r1.json')
    cohort = Path('.agent-runtime/solid-following-fluid-boundary-cohort-r1')
    app = (cohort / 'moose_app/four_phase_fracture-opt').resolve()
    library = app.parent / 'lib/libfour_phase_fracture-opt.so.0'
    source_name = 'pressure-work-compliant-skeleton-low-permeability-localwell-n48-preparation-r1-prepare'
    source_path = E / (source_name + '.json')
    source = checked(source_path)
    eq_path = E / 'pressure-work-compliant-skeleton-low-permeability-localwell-n48-preparation-r1-equilibrium-r1.json'
    assert checked(eq_path)['passed']
    build_path = cohort / 'build-execution-r1.json'
    build = checked(build_path)
    assert build['compiled'] and sha(library) == build['library_sha256']
    manifest_path = cohort / 'source-manifest.json'
    manifest = checked(manifest_path)
    for relative, digest in manifest['original_source_files_unchanged'].items():
        assert sha(Path(manifest['source']) / relative) == digest
        assert sha(Path(manifest['target']) / relative) == digest
    controls = E / 'solid-following-fluid-boundary-controls-qualified-r1.json'
    assert checked(controls)['passed']
    original = Path(source['command'][source['command'].index('-i') + 1])
    assert sha(original) == source['input_sha256']
    if not args.execute:
        assert not config_path.exists()
        runtime.mkdir(exist_ok=False)
        text = original.read_text()
        # Preserve the generated mesh and seed sets, then append two node sets.
        boundary_start = text.index('[Variables]')
        mesh = text[:boundary_start]
        assert mesh.endswith('[]\n')
        pins = '''  [pin_origin]
    type = BoundingBoxNodeSetGenerator
    input = starter
    new_boundary = pin_origin
    bottom_left = '-1e-10 -1e-10 -1e-10'
    top_right = '1e-10 1e-10 1e-10'
  []
  [pin_rotation]
    type = BoundingBoxNodeSetGenerator
    input = pin_origin
    new_boundary = pin_rotation
    bottom_left = '5.9999999999 -1e-10 -1e-10'
    top_right = '6.0000000001 1e-10 1e-10'
  []
'''
        text = mesh[:-3] + pins + '[]\n' + text[boundary_start:]
        for block, variable, boundary in [('ux_boundary','ux',"'pin_origin'"),
                ('uy_boundary','uy',"'pin_origin pin_rotation'"),
                ('ux','ux',"'pin_origin'"), ('uy','uy',"'pin_origin pin_rotation'")]:
            kind = 'ConstantIC' if block.endswith('_boundary') else 'DirichletBC'
            old = f'  [{block}]\n    type = {kind}\n    variable = {variable}\n    boundary = \'left right top bottom\''
            new = old.replace("'left right top bottom'", boundary)
            assert text.count(old) == 1
            text = text.replace(old, new)
        old_field = 'build/reference-model/pressure-work-compliant-skeleton-low-permeability-n24-preparation-r1-prepare.e'
        new_field = 'build/reference-model/' + source_name + '.e'
        assert text.count(old_field) == 1
        text = text.replace(old_field, new_field)
        assert "boundary = 'left right top bottom'" not in text
        deck = runtime / 'prepare.i'
        deck.write_text(text)
        params = copy.deepcopy(source['parameters'])
        params.update(name=name, app=str(app), preparation_initial_guess=source_name,
            preparation_initial_guess_receipt_sha256=sha(source_path),
            preparation_initial_guess_exodus_sha256=sha(new_field),
            displacement_boundary='ux pinned at (0,0); uy pinned at (0,0) and (6,0); zero natural aggregate traction elsewhere',
            boundary_counterfactual=True, physical_opening_resolution_verified=False,
            mpi_entrypoint_source=str(Path(__file__).resolve()), mpi_entrypoint_sha256=sha(__file__))
        dependencies = [Path(__file__), source_path, eq_path, original, deck,
                        Path(new_field), build_path, manifest_path, controls]
        result = dict(scope=__doc__, input_prepared=True, application_executed=False,
            deck=str(deck), deck_sha256=sha(deck), parameters=params,
            library_sha256=sha(library), wall_cap_seconds=600,
            original_physical_sources_unchanged=True,
            independent_free_exterior_equilibrium_audit_required=True,
            bindings={str(p):sha(p) for p in dependencies})
        config_path.write_text(json.dumps(result, indent=2) + '\n')
        print(config_path)
        return
    config = checked(config_path)
    assert sha(library) == config['library_sha256']
    assert not (E / (name + '-prepare.json')).exists()
    os.sched_setaffinity(0, {14})
    os.nice(10)
    launcher = Path(sys.prefix) / 'bin/mpiexec'
    assert 'Open MPI) 5.0.8' in subprocess.check_output([str(launcher),'--version'], text=True)
    def launch(command, **kwargs):
        command[:] = ['/usr/bin/timeout','600',str(launcher),'--bind-to','none',*command[1:]]
        return subprocess.Popen(command, **kwargs)
    runner.RANKS = 1
    runner.subprocess = types.SimpleNamespace(Popen=launch, STDOUT=subprocess.STDOUT)
    runner.run(app, Path(config['deck']), Path('build/reference-model') / (name + '-prepare'),
        runtime, name + '-prepare', config['parameters'])


if __name__ == '__main__':
    main()
