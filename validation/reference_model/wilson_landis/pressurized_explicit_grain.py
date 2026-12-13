"""Current one-solid prescribed-pressure mechanical fixture, explicit beta_s=0.

Retain the historical fixture's geometry, loading and integration controls.
This fixture solves no fluid transport and does not establish the published
circular exterior boundary or complete Figure 5 recovery.
"""
from pathlib import Path
import argparse
import hashlib
import json
import re

import pressurized_crack as source
import mpi_case_runner


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def generate(path, **options):
    parameters = source.generate(path, **options)
    original = path.read_text()
    match = re.search(r'^  \[active\]\n.*?^  \[\]', original, re.M | re.S)
    assert match
    active = match.group()
    changes = []
    for key, dead in [('G', 0), ('K', 0), ('K_s', 1),
                      ('reference_fraction', 0), ('toughness', 0),
                      ('length', None), ('degradation_shape', None)]:
        field = re.search(rf'^(    {key} = )\x27([^\x27]+)\x27$', active, re.M)
        assert field, key
        values = field[2].split()
        assert len(values) == 2
        assert (float(values[1]) == dead if dead is not None
                else values[0] == values[1]), key
        before, after = field.group(), field[1]+"'"+values[0]+"'"
        active = active.replace(before, after)
        changes.append((before, after))
    before = "    reference_density = '1 1 1 1'"
    after = "    reference_density = '1 1 1'"
    assert active.count(before) == 1
    active = active.replace(before, after)
    changes.append((before, after))
    marker = '    type = ADReferenceDamageEnergy\n'
    assert active.count(marker) == 1
    active = active.replace(marker, marker+'    beta_s = 0\n')
    text = original[:match.start()]+active+original[match.end():]
    restored = text.replace('    beta_s = 0\n', '')
    for before, after in reversed(changes):
        restored = restored.replace(after, before)
    assert restored == original
    path.write_text(text)
    return dict(parameters, beta_s=0., grain_compliance_choice='explicit_zero',
                material_interface='one_solid_s_g_w',
                flow='Prescribed uniform water pressure; no fluid mass or velocity solve.',
                input_port_changes='One-solid material data and explicit zero grain compliance only.',
                source_generator_sha256=sha(source.__file__),
                authority=['eq:ct-damaged-grain-compliance',
                           'eq:active-constituent-piola',
                           'eq:active-constituent-damage-force',
                           'eq:ct-total-momentum'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name', required=True)
    parser.add_argument('--half-length', type=float, default=5.)
    parser.add_argument('--spacing', type=float, default=.2)
    parser.add_argument('--radius', type=float, default=120.)
    parser.add_argument('--scale', type=float, default=1.)
    parser.add_argument('--steps', type=int, default=160)
    parser.add_argument('--end-time', type=float, default=1.)
    parser.add_argument('--target-opening', type=float, default=.004242640687119286)
    parser.add_argument('--quadrature-order', choices=['FIFTH', 'NINTH', 'ELEVENTH', 'FIFTEENTH'], default='ELEVENTH')
    parser.add_argument('--quadrature-type', choices=['GAUSS', 'GAUSS_LOBATTO'], default='GAUSS_LOBATTO')
    parser.add_argument('--ranks', type=int, default=1)
    parser.add_argument('--app', default='.agent-runtime/damaged-grain-compliance-cohort-r1/moose_app/four_phase_fracture-opt')
    args = parser.parse_args()
    assert args.half_length > 0 and args.spacing > 0 and args.scale > 0
    assert args.radius > args.half_length+4 and args.steps > 0 and args.ranks > 0
    assert 0 < args.end_time <= 1 and args.target_opening > 0
    runtime = Path('.agent-runtime/reference-model')/args.name
    runtime.mkdir(exist_ok=False)
    deck = runtime/'solid.i'
    parameters = generate(deck, a=args.half_length, spacing=args.spacing,
                          radius=args.radius, steps=args.steps, scale=args.scale,
                          target_opening=args.target_opening, null_pivots=True,
                          stop_probe='propagation_damage', stop_tip_damage=.98,
                          line_search='basic', quadrature_order=args.quadrature_order,
                          quadrature_type=args.quadrature_type, end_time=args.end_time)
    app = Path(args.app).resolve()
    library = app.parent/'lib/libfour_phase_fracture-opt.so.0'
    assert sha(library) == 'f79f04a964e664433c6c673316f7dcf7b783399ac11807743939f6bba34284a5'
    paths = [Path(__file__), Path(source.__file__),
             Path(source.__file__).parents[1]/'input_file.py',
             Path(source.__file__).parents[1]/'integration_rule.py', deck]
    manifest = runtime/'port-manifest.json'
    manifest.write_text(json.dumps(dict(scope=__doc__, parameters=parameters,
        material_library_sha256=sha(library),
        bindings={str(p): sha(p) for p in paths}), indent=2)+'\n')
    parameters.update(name=args.name, app=str(app),
                      physical_case_manifest=str(manifest),
                      mpi_entrypoint_source=str(Path(__file__).resolve()))
    mpi_case_runner.RANKS = args.ranks
    mpi_case_runner.run(app, deck, Path('build/reference-model/wilson-landis')/args.name,
                        runtime, args.name, parameters)


if __name__ == '__main__':
    main()
