"""Compare batched bracketed energies and masses with the independent scalar reference.

Exercise both compliance endpoints, suction, partial/full damage, capillarity,
compressible/incompressible fluid combinations and scalar/batched evaluation.
Timing is diagnostic and is not an acceptance threshold.
"""
from pathlib import Path
import argparse
import copy
import hashlib
import json
import time
import numpy as np
from generate_one_solid_probe import reference_data
from damaged_grain_reference import evaluate as scalar
from batched_bracketed_compliant_reference import evaluate as mass_only


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    output = Path('validation/evidence/reference-model')/(args.name+'.json')
    assert not output.exists()
    rng = np.random.default_rng(20261206)
    maximum = 0.; batch_error = 0.; records = []
    for bulk in [(1., 2.), (0., 2.), (1., 0.), (0., 0.)]:
        data = copy.deepcopy(reference_data())
        data.fluid_bulk = np.array(bulk)
        for beta in [0., 1/data.Ks[0]]:
            inputs = []
            for i in range(64):
                F = np.eye(3)+rng.normal(0., .02, (3, 3))
                damage = [0., .35, .8, 1.][i % 4]
                gradient = rng.normal(0., .02, 3)
                pressure = rng.uniform(-.1, .3)
                saturation = [0., .25, .75, 1.][(i // 4) % 4]
                inputs.append((F, damage, gradient, pressure, saturation))
            started = time.perf_counter()
            expected = [scalar(*values, data, beta) for values in inputs]
            scalar_seconds = time.perf_counter()-started
            started = time.perf_counter()
            actual = [mass_only(*values, data, beta) for values in inputs]
            mass_seconds = time.perf_counter()-started
            error = max(float(np.max(abs(a[key]-b[key])))
                        for a, b in zip(expected, actual)
                        for key in ['J', 'r', 'C', 'h', 'pE', 'pg', 'pore', 'fractions', 'masses', 'energy', 'potential', 'solid_fraction'])
            batch = mass_only(*[np.asarray([v[j] for v in inputs]) for j in range(5)], data, beta)
            batch_difference = max(float(np.max(abs(batch[key]-np.asarray([v[key] for v in actual]))))
                                   for key in ['J', 'r', 'C', 'h', 'pE', 'pg', 'pw', 'pore', 'fractions', 'masses', 'energy', 'potential', 'solid_fraction'])
            maximum = max(maximum, error); batch_error = max(batch_error, batch_difference)
            records.append(dict(fluid_bulk=list(bulk), beta_s=float(beta), states=len(inputs),
                                maximum_absolute_difference=error, scalar_seconds=scalar_seconds,
                                mass_only_seconds=mass_seconds, batch_scalar_difference=batch_difference))
    paths = [Path(__file__), Path(__file__).with_name('batched_bracketed_compliant_reference.py'),
             Path(__file__).with_name('damaged_grain_field_reference.py'),
             Path(__file__).with_name('damaged_grain_reference.py'),
             Path(__file__).with_name('generate_one_solid_probe.py'), Path(__file__).with_name('model.py')]
    passed = maximum < 1e-12 and batch_error < 1e-13
    output.write_text(json.dumps(dict(scope=__doc__, passed=passed, states=512,
        maximum_absolute_difference=maximum, maximum_batch_scalar_difference=batch_error,
        absolute_gate=1e-12, batch_gate=1e-13, records=records,
        full_transport_ledger_qualified=False, full_work_ledger_qualified=False,
        mineral_root_method='independent log-volume bracketing and bisection; no Lambert W',
        bindings={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}), indent=2)+'\n')
    print(output, passed, maximum, batch_error, flush=True)
    assert passed


if __name__ == '__main__':
    main()
