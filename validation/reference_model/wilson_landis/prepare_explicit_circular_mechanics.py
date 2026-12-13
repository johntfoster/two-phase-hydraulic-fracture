"""Prepare the current finite material with a circular modal exterior and checkpoint.

This zero-pressure equilibrium supplies native initial data for mechanical
pressure loading. It establishes neither a pressure peak nor fluid transport.
"""
from pathlib import Path
import argparse
import hashlib
import json
import re
import numpy as np
import pressurized_explicit_grain
import circular_fixed_crack as fixed
import prepare_circular_crack as preparation
from model import Data
from rectangular_circular_mesh import quarter_disk
import mpi_case_runner


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name', required=True)
    parser.add_argument('--half-length', type=float, default=5.)
    parser.add_argument('--spacing', type=float, default=.5)
    parser.add_argument('--radius', type=float, default=120.)
    parser.add_argument('--modes', type=int, choices=[2, 4, 8], default=4)
    parser.add_argument('--scale', type=float, default=.01)
    parser.add_argument('--porosity', type=float, default=.001)
    parser.add_argument('--biot', type=float, default=.01)
    parser.add_argument('--ranks', type=int, default=1)
    args = parser.parse_args()
    assert 0 < args.porosity < args.biot < 1
    assert args.scale > 0 and args.half_length > 0 and args.radius > args.half_length+4
    assert args.spacing > 0 and args.ranks > 0
    runtime = Path('.agent-runtime/reference-model')/args.name
    runtime.mkdir(exist_ok=False)
    width = args.half_length+4
    nx, ny = round(width/args.spacing), round(4/args.spacing)
    assert abs(nx*args.spacing-width) < 1e-12 and abs(ny*args.spacing-4) < 1e-12
    mesh, deck = runtime/'disk.msh', runtime/'solid.i'
    points, cells, boundary = quarter_disk(mesh, width, 4., args.radius, nx, ny, 24)
    phi = 1-args.porosity
    Gc = .9375e-6*args.scale**2
    material = Data(G=np.array([.375, 0.]), K=np.array([.625, 0.]),
                    Ks=np.array([.625/(1-args.biot), 1.]), phi0=np.array([phi, 0.]),
                    rho0=np.ones(4), fluid_bulk=np.zeros(2),
                    Gc=np.array([Gc/phi, 0.]), ell=np.full(2, 2.),
                    shape=np.full(2, 1.01), capillary_offset=0., capillary_curvature=0.)
    original_data = fixed.data
    fixed.data = lambda: material
    try:
        coefficients = preparation.make_deck(deck, mesh, args.half_length, args.radius, args.modes)
    finally:
        fixed.data = original_data
    original = deck.read_text()
    match = re.search(r'^  \[active\]\n.*?^  \[\]', original, re.M | re.S)
    assert match
    active = match.group()
    for key in ['G', 'K', 'K_s', 'reference_fraction', 'toughness', 'length', 'degradation_shape']:
        field = re.search(rf'^(    {key} = )\x27([^\x27]+)\x27$', active, re.M)
        assert field
        values = field[2].split()
        assert len(values) == 2
        expected = 1. if key == 'K_s' else (float(values[0]) if key in ['length', 'degradation_shape'] else 0.)
        assert float(values[1]) == expected
        active = active.replace(field.group(), field[1]+"'"+values[0]+"'")
    assert active.count("reference_density = '1.0 1.0 1.0 1.0'") == 1
    active = active.replace("reference_density = '1.0 1.0 1.0 1.0'", "reference_density = '1 1 1'")
    active = active.replace('    type = ADReferenceDamageEnergy\n',
                            '    type = ADReferenceDamageEnergy\n    beta_s = 0\n')
    text = original[:match.start()]+active+original[match.end():]
    start, stop = text.index('[Variables]\n'), text.index('[AuxVariables]\n')
    variables = text[start:stop]
    for name in ['ux', 'uy', 'd', 'amplitudes']:
        marker = '  ['+name+']\n'
        assert variables.count(marker) == 1
        scale = args.scale**(-2 if name == 'd' else -1)
        variables = variables.replace(marker, marker+f'    scaling = {scale:.17g}\n')
    text = text[:start]+variables+text[stop:]
    text = text.replace('  nl_abs_tol = 1e-13\n', '  nl_abs_tol = 1e-12\n')
    text = text.replace('  nl_rel_tol = 1e-11\n', '  nl_rel_tol = 1e-10\n')
    text = text.replace('  nl_max_its = 40\n', '  nl_max_its = 60\n')
    quadrature = '  [Quadrature]\n    order = NINTH\n'
    assert text.count(quadrature) == 1
    text = text.replace(quadrature, '  [Quadrature]\n    order = FIFTH\n')
    text = text.replace('[Postprocessors]\n', '[Postprocessors]\n  [energy]\n'
                        '    type = ADElementIntegralMaterialProperty\n'
                        '    mat_prop = fracture_reference_energy\n  []\n')
    assert '  checkpoint = true\n' in text
    deck.write_text(text)
    app = Path('.agent-runtime/damaged-grain-compliance-cohort-r1/moose_app/four_phase_fracture-opt').resolve()
    assert sha(app.parent/'lib/libfour_phase_fracture-opt.so.0') == 'f79f04a964e664433c6c673316f7dcf7b783399ac11807743939f6bba34284a5'
    manifest = runtime/'preparation-manifest.json'
    checkpoint_manifest = runtime/'checkpoint-manifest.json'
    parameters = dict(vars(args), app=str(app), stage='mechanical_preparation',
        material_interface='one_solid_s_g_w', beta_s=0., grain_compliance_choice='explicit_zero',
        G=.375, K=.625, K_s=float(material.Ks[0]), reference_solid_fraction=phi,
        Gc=Gc, ell_s=2., opening_scale=args.scale, exterior_G=.375, exterior_K=.625,
        exterior_pressure_perturbation=0., remote_total_stress=0.,
        exterior_faces=sum(b[0] == 4 for b in boundary), initial_half_length=args.half_length,
        quadrature_order='FIFTH', quadrature_type='GAUSS', reference_coefficients=coefficients,
        reference_mesh_runtime_path=str(mesh), physical_case_manifest=str(manifest),
        checkpoint_manifest=str(checkpoint_manifest), mpi_entrypoint_source=str(Path(__file__).resolve()))
    sources = [Path(__file__), Path(fixed.__file__), Path(preparation.__file__), mesh, deck]
    sources += [Path(__file__).with_name(n+'.py') for n in
                ['rectangular_circular_mesh', 'verify_loaded_finite_patch',
                 'verify_circular_finite_solid', 'exterior_phase_properties']]
    sources += [Path(__file__).parents[1]/n for n in ['model.py', 'input_file.py']]
    manifest.write_text(json.dumps(dict(scope=__doc__, parameters=parameters,
        bindings={str(p): sha(p) for p in sources}), indent=2)+'\n')
    base = Path('build/reference-model/wilson-landis')/args.name
    mpi_case_runner.RANKS = args.ranks
    mpi_case_runner.run(app, deck, base, runtime, args.name, parameters)
    pieces = sorted(p for p in base.parent.joinpath(base.name+'_cp').rglob('*') if p.is_file())
    assert pieces
    receipt = Path('validation/evidence/reference-model')/(args.name+'.json')
    checkpoint_manifest.write_text(json.dumps(dict(case=args.name,
        native_variable_order='d ux uy amplitudes; unchanged during any native continuation',
        loading_and_initial_transfer_verified=False,
        bindings={str(p): sha(p) for p in [receipt, deck, *pieces]}), indent=2)+'\n')
    print(checkpoint_manifest, flush=True)


if __name__ == '__main__':
    main()
