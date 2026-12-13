"""Compare the batched pressure potential with scalar Brent mineral equilibria."""
from pathlib import Path
import argparse
import json
import numpy as np
from batched_pressure_potential import evaluate as batch
from circular_fixed_crack import sha
from model import evaluate
from pressure_case_data import constitutive_data


def main():
    parser = argparse.ArgumentParser(description=__doc__); parser.add_argument('--name', required=True)
    args = parser.parse_args(); out = Path('validation/evidence/reference-model')/(args.name+'.json')
    assert not out.exists()
    rng = np.random.default_rng(73191)
    F = np.eye(3)+rng.normal(size=(48, 3, 3))*.01
    F[:4] = [np.eye(3), np.diag([1.01, 1.02, 1.]), np.diag([.99, .98, 1.]),
             np.array([[1., .01, 0.], [0., 1., 0.], [0., 0., 1.]])]
    damage = rng.uniform(0, 1, len(F)); damage[:4] = [0., 1., .5, .25]
    gradient = rng.normal(size=(len(F), 3))*.2
    pressure = rng.uniform(-.0003, .0003, len(F))
    records = []
    for eta in [1., .5, .25]:
        data = constitutive_data(dict(parameters=dict(opening_scale=eta)))
        result = batch(F, damage, gradient, pressure, data)
        errors = dict(relative_energy=0., relative_potential=0., mineral_volume=0., water_volume=0.)
        for i in range(len(F)):
            scalar = evaluate(F[i], damage[i], gradient[i], pressure[i], 0., data)
            for key in ['energy', 'potential']:
                error = abs(float(result[key][i])-scalar[key])/max(abs(scalar[key]), 1e-12)
                errors['relative_'+key] = max(errors['relative_'+key], float(error))
            errors['mineral_volume'] = max(errors['mineral_volume'], abs(float(result['mineral_volume'][i])-scalar['volumes'][0]))
            water = np.linalg.det(F[i])*sum(scalar['fractions'])
            errors['water_volume'] = max(errors['water_volume'], abs(float(result['water_volume'][i])-water))
        residual = float(np.max(abs(result['mineral_residual'])))
        assert errors['relative_energy'] < 5e-10 and errors['relative_potential'] < 5e-10
        assert max(errors['mineral_volume'], errors['water_volume']) < 5e-13 and residual < 5e-14
        records.append(dict(eta=eta, states=len(F), errors=errors, maximum_mineral_residual=residual))
    paths = [Path(__file__), Path(__file__).with_name('batched_pressure_potential.py'),
             Path(__file__).with_name('pressure_case_data.py'), Path(__file__).with_name('circular_fixed_crack.py'),
             Path(__file__).parents[1]/'model.py']
    out.write_text(json.dumps(dict(scope=__doc__, passed=True, records=records,
        authority=['eq:ct-reference-pressure-transform', 'eq:ct-constituent-energy'],
        production_material_changed=False, complete_pressure_work_audit_established=False,
        bindings={str(path): sha(path) for path in paths}), indent=2)+'\n')
    print(out, records, flush=True)


if __name__ == '__main__':
    main()
