"""Check scaled input templates and the active finite potential's small-opening limit."""
from pathlib import Path
import argparse
import json
import re
import numpy as np
from circular_fixed_crack import data, sha
from prepare_circular_crack import make_deck as reference_deck
from prepare_scaled_circular_crack import make_deck
from pressure_case_data import constitutive_data
from rectangular_circular_mesh import quarter_disk
from model import evaluate


def limiting_potential(A, damage, gradient, pressure, base):
    strain = (A+A.T)/2
    values = np.linalg.eigvalsh(strain); trace = np.trace(strain)
    G, K, Ks, phi, ell = [float(getattr(base, key)[0]) for key in ['G', 'K', 'Ks', 'phi0', 'ell']]
    lam = K-2*G/3
    plus = lam/2*max(trace, 0)**2+G*np.sum(np.maximum(values, 0)**2)
    minus = lam/2*min(trace, 0)**2+G*np.sum(np.minimum(values, 0)**2)
    shape = float(base.shape[0])
    g = shape*(1-((shape-1)/shape)**((1-damage)**2))
    chi = damage*damage*(3-2*damage)
    B = 1-K/Ks*(1-chi)
    compliance = (phi-K/Ks)/Ks*(1-chi)
    fracture = phi*base.Gc[0]/2*(damage*damage/ell+ell*(gradient@gradient))
    return float(g*plus+minus-B*trace*pressure-compliance*pressure*pressure/2+fracture)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    runtime = Path('.agent-runtime/reference-model/wilson-landis')/args.name
    out = Path('validation/evidence/reference-model')/(args.name+'.json')
    assert not runtime.exists() and not out.exists(); runtime.mkdir(parents=True)
    mesh = runtime/'disk.msh'; quarter_disk(mesh, 9., 4., 30., 18, 8, 24)
    baseline_deck = runtime/'reference.i'
    coefficients = reference_deck(baseline_deck, mesh, 5., 30., 4)
    pattern = r"(?m)^    toughness = '([^']*)'$"
    original = baseline_deck.read_text()
    base = data(); paths = [mesh, baseline_deck]; templates = []
    for eta in [1., .5, .25, .125]:
        deck = runtime/f'eta-{eta:g}.i'
        assert make_deck(deck, mesh, 5., 30., 4, eta) == coefficients
        text = deck.read_text()
        assert re.sub(pattern, 'TOUGHNESS', text) == re.sub(pattern, 'TOUGHNESS', original)
        if eta == 1:
            assert text == original
        values = np.array([float(value) for value in re.findall(pattern, text)[0].split()])
        np.testing.assert_allclose(values, base.Gc*eta**2, rtol=2e-16, atol=0)
        selected = constitutive_data(dict(parameters=dict(opening_scale=eta)))
        for key in base.__dataclass_fields__:
            if key != 'Gc':
                assert np.array_equal(getattr(base, key), getattr(selected, key)), key
        templates.append(dict(eta=eta, intrinsic_toughness=values.tolist(), other_template_lines_identical=True))
        paths.append(deck)
    rejected = []
    for eta in [0., -.1, 1.1, float('nan'), float('inf')]:
        try:
            constitutive_data(dict(parameters=dict(opening_scale=eta)))
        except AssertionError:
            rejected.append(str(eta))
        else:
            raise AssertionError(eta)
    states = dict(tension=np.diag([.0012, .0005, 0.]), compression=np.diag([-.0012, -.0005, 0.]),
                  mixed=np.array([[.0012, .0003, 0.], [.0001, -.0005, 0.], [0., 0., 0.]]))
    gradient = np.array([.12, -.07, 0.]); pressure = .0001
    records = []
    for name, A in states.items():
        for damage in [.25, .65]:
            target = limiting_potential(A, damage, gradient, pressure, base)
            samples = []
            for eta in [1., .5, .25, .125, .0625]:
                scaled = constitutive_data(dict(parameters=dict(opening_scale=eta)))
                state = evaluate(np.eye(3)+eta*A, damage, gradient, eta*pressure, 0., scaled)
                potential = (state['potential']+eta*(1-base.phi0.sum())*pressure)/eta**2
                samples.append(dict(eta=eta, corrected_potential=float(potential), absolute_error=abs(float(potential)-target)))
            assert samples[-1]['absolute_error'] < samples[0]['absolute_error']/12
            assert all(b['absolute_error'] < a['absolute_error'] for a, b in zip(samples, samples[1:]))
            eta = samples[-1]['eta']
            wrong = evaluate(np.eye(3)+eta*A, damage, gradient, eta*pressure, 0., base)
            wrong_value = (wrong['potential']+eta*(1-base.phi0.sum())*pressure)/eta**2
            wrong_error = abs(float(wrong_value)-target)
            assert wrong_error > 100*samples[-1]['absolute_error']
            records.append(dict(state=name, damage=damage, limit=target, samples=samples,
                                unscaled_toughness_negative_control_error=wrong_error))
    paths += [Path(__file__)]
    paths += [Path(__file__).with_name(name) for name in ['pressure_case_data.py', 'prepare_scaled_circular_crack.py',
               'prepare_circular_crack.py', 'circular_fixed_crack.py', 'rectangular_circular_mesh.py']]
    paths.append(Path(__file__).parents[1]/'model.py')
    out.write_text(json.dumps(dict(scope=__doc__, passed=True, templates=templates, rejected_scales=rejected,
        scalar_limit_checks=records, authority=['eq:ct-native-wl-scaling', 'eq:ct-native-wl-limit-energy'],
        finite_element_propagation_limit_established=False,
        bindings={str(path): sha(path) for path in paths}), indent=2)+'\n')
    print(out, 'four templates and six scalar limiting states passed', flush=True)


if __name__ == '__main__':
    main()
