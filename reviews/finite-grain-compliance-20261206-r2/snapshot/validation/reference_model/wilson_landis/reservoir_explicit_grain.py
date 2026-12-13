"""Current one-solid diffuse-surface consolidation with explicit beta_s=0.

Retain the preserved reservoir generator's recorded boundary assumptions and
printed legacy shear specialization. Only the material interface changes.
This covers diffuse-surface curves in Fig4(c,d), not its geometry schematics.
"""
from pathlib import Path
import argparse, hashlib, re
import reservoir_consolidation as source
import mpi_case_runner


def generate(path, cells, steps, width, toughness, motion_penalty):
    parameters = source.generate(path, cells, steps, width, toughness, True, motion_penalty)
    old = path.read_text(); text = old; changes = []
    match = re.search(r'^  \[active\]\n.*?^  \[\]', text, re.M | re.S); assert match
    active = match.group(); converted = active
    for key, expected_dead in [('G', '0'), ('K', '0'), ('K_s', '1'),
                               ('reference_fraction', '0'), ('toughness', '0'),
                               ('length', None), ('degradation_shape', None)]:
        pattern = rf'^(    {key} = )\x27([^\x27]+)\x27$'
        field = re.search(pattern, converted, re.M); assert field, key
        values = field[2].split(); assert len(values) == 2
        if expected_dead is not None: assert float(values[1]) == float(expected_dead)
        else: assert values[0] == values[1]
        before, after = field.group(), field[1]+"'"+values[0]+"'"
        converted = converted.replace(before, after); changes.append((before, after))
    before, after = "    reference_density = '1 1 1 1'", "    reference_density = '1 1 1'"
    assert converted.count(before) == 1
    converted = converted.replace(before, after); changes.append((before, after))
    marker = '    type = ADReferenceDamageEnergy\n'; assert converted.count(marker) == 1
    converted = converted.replace(marker, marker+'    beta_s = 0\n')
    text = text[:match.start()]+converted+text[match.end():]
    restored = text.replace('    beta_s = 0\n', '')
    for before, after in reversed(changes): restored = restored.replace(after, before)
    assert restored == old
    path.write_text(text)
    return dict(parameters, beta_s=0., material_interface='one_solid_s_g_w',
                grain_compliance_choice='explicit_zero', source_generator_sha256=sha(source.__file__),
                input_port_changes='one-solid material interface and explicit zero compliance only')


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--name', required=True); p.add_argument('--cells', type=int, default=80)
    p.add_argument('--steps', type=int, default=12); p.add_argument('--width', type=float, default=10.)
    p.add_argument('--toughness', type=float, default=1e-8)
    p.add_argument('--motion-penalty', type=float, default=1.)
    p.add_argument('--app', default='.agent-runtime/damaged-grain-compliance-cohort-r1/moose_app/four_phase_fracture-opt')
    a = p.parse_args(); runtime = Path('.agent-runtime/reference-model')/a.name
    runtime.mkdir(exist_ok=False); deck = runtime/'flow.i'
    parameters = generate(deck, a.cells, a.steps, a.width, a.toughness, a.motion_penalty)
    parameters.update(name=a.name, app=str(Path(a.app).resolve()),
                      mpi_entrypoint_source=str(Path(__file__).resolve()))
    mpi_case_runner.RANKS = 1
    mpi_case_runner.run(a.app, deck, Path('build/reference-model/wilson-landis')/a.name,
                        runtime, a.name, parameters)


if __name__ == '__main__':
    main()
