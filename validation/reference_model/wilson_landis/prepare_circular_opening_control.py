"""Fresh circular equilibrium with the eventual opening-control variables.

Constrain pressure to zero during preparation. Declare FE pressure before
scalar modes and load, and preserve that order for native continuation.
The material and geometry come from a closed audited current preparation.
"""
from pathlib import Path
import argparse
import copy
import hashlib
import json
import re
import shutil
import pressurized_explicit_grain
from input_file import block
from verify_circular_scalar_pressure_control import replace_section
import mpi_case_runner


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name', required=True)
    parser.add_argument('--template', default='current-circular-mechanical-preparation-a5-h0p5-R30-r1')
    parser.add_argument('--ranks', type=int, default=1)
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    source = E/(args.template+'.json')
    original = json.loads(source.read_text())
    assert original['exit_code'] == 0 and original['all_ranks_library_verified']
    p = copy.deepcopy(original['parameters'])
    assert p['stage'] == 'mechanical_preparation' and p['beta_s'] == 0
    assert p['material_interface'] == 'one_solid_s_g_w' and args.ranks > 0
    sha = lambda path: hashlib.sha256(Path(path).read_bytes()).hexdigest()
    qualification = Path('provenance/circular-scalar-pressure-compiled-qualification-20261207-r1.json')
    for record in [original, json.loads(qualification.read_text())]:
        if 'passed' in record:
            assert record['passed']
        for path, digest in record['bindings'].items():
            assert sha(path) == digest, path
    original_deck = Path(original['command'][original['command'].index('-i')+1])
    runtime = Path('.agent-runtime/reference-model')/args.name
    runtime.mkdir(exist_ok=False)
    mesh, deck = runtime/'disk.msh', runtime/'solid.i'
    old_mesh = Path(p['reference_mesh_runtime_path'])
    shutil.copy2(old_mesh, mesh)
    text = original_deck.read_text().replace(str(old_mesh.resolve()), str(mesh.resolve()))
    text = replace_section(text, 'Mesh', lambda s: s+block('control_node', dict(
        type='BoundingBoxNodeSetGenerator', input='starter_nodes', new_boundary='control',
        bottom_left="'-1e-9 1.999999999 0'", top_right="'1e-9 2.000000001 0'"))+'\n')
    def variables(s):
        marker = '  [amplitudes]\n'
        assert s.count(marker) == 1
        s = s.replace(marker, block('pw', dict(order='FIRST', scaling=p['opening_scale']**-1))+'\n'+marker)
        return s+block('pressure_load', dict(family='SCALAR', order='FIRST',
                                            scaling=p['opening_scale']**-1))+'\n'
    text = replace_section(text, 'Variables', variables)
    def auxiliary(s):
        s, count = re.subn(r'^  \[pw\]\n.*?^  \[\]\n', '', s, flags=re.M | re.S)
        assert count == 1
        return s
    text = replace_section(text, 'AuxVariables', auxiliary)
    text = replace_section(text, 'Kernels', lambda s: s+block('uniform_pressure', dict(
        type='ADUniformScalarField', variable='pw', uniform_value='pressure_load'))+'\n')
    text = replace_section(text, 'ScalarKernels', lambda s: s+block('load_control', dict(
        type='PrescribedNodalValue', variable='pressure_load', field='pw',
        boundary='control', target='remote_p'))+'\n')
    def boundary(s):
        assert s.count('    exterior = exterior\n') == 2
        return s.replace('    exterior = exterior\n',
                         '    exterior = exterior\n    remote_pressure_scalar = pressure_load\n')
    text = replace_section(text, 'BCs', boundary)
    text = replace_section(text, 'Postprocessors', lambda s: s+block('pressure_load', dict(
        type='ScalarVariable', variable='pressure_load'))+'\n')
    material = r'^\[Materials\]\n.*?^\[\]\n'
    assert re.search(material, text, re.M | re.S)[0] == re.search(material, original_deck.read_text(), re.M | re.S)[0]
    deck.write_text(text)
    app = Path('.agent-runtime/circular-scalar-pressure-cohort-r1/moose_app/four_phase_fracture-opt').resolve()
    assert sha(app.parent/'lib/libfour_phase_fracture-opt.so.0') == '58f91d5f540f23e6540ad0b38a9b467e033ed16420980c3d173f0334389765a7'
    manifest = runtime/'preparation-manifest.json'
    checkpoints = runtime/'checkpoint-manifest.json'
    order = ['d', 'ux', 'uy', 'pw', 'amplitudes', 'pressure_load']
    p.update(name=args.name, app=str(app), stage='mechanical_preparation', water_bulk=0.,
             opening_control_variables_declared=True, native_variable_order=order,
             reference_mesh_runtime_path=str(mesh), checkpoint_manifest=str(checkpoints),
             physical_case_manifest=str(manifest), mpi_entrypoint_source=str(Path(__file__).resolve()),
             template_case=args.template, fresh_preparation_no_native_state_reused=True)
    paths = [Path(__file__), source, original_deck, old_mesh, mesh, deck, qualification,
             Path(__file__).with_name('verify_circular_scalar_pressure_control.py')]
    manifest.write_text(json.dumps(dict(scope=__doc__, parameters=p,
        bindings={str(path): sha(path) for path in paths}), indent=2)+'\n')
    base = Path('build/reference-model/wilson-landis')/args.name
    mpi_case_runner.RANKS = args.ranks
    mpi_case_runner.run(app, deck, base, runtime, args.name, p)
    files = sorted(path for path in base.parent.joinpath(base.name+'_cp').rglob('*') if path.is_file())
    assert files
    receipt = E/(args.name+'.json')
    checkpoints.write_text(json.dumps(dict(case=args.name, native_variable_order=order,
        native_opening_control_loading_verified=False,
        bindings={str(path): sha(path) for path in [receipt, deck, *files]}), indent=2)+'\n')
    print(checkpoints, flush=True)


if __name__ == '__main__':
    main()
