"""Check batched constitutive values and complete ledgers against scalar evidence."""
from pathlib import Path
import argparse
import hashlib
import json
import time

import numpy as np
from netCDF4 import Dataset
from verify_kgd_transport_batched import audit, constitutive_batch
from model import Data, evaluate
from integration_rule import rule


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--evidence-name', default='batched-kgd-auditor-regression')
    args = parser.parse_args()
    root = Path('validation/evidence/reference-model')
    rng = np.random.default_rng(7819)
    primitive = []
    for phi, biot, bulk, step in [(.99, .02, 0., .001), (.9, .45, 0., .01),
        (.9, .45, 1/.01364, .01), (.9, .45, np.sqrt(9.375e-7)/.01364, .01),
        (.9999, .000101, 0., 1e-5)]:
        data = Data(G=np.array([.375, 0.]), K=np.array([.625, 0.]),
            Ks=np.array([.625/(1-biot), 1.]), phi0=np.array([phi, 0.]),
            rho0=np.ones(4), fluid_bulk=np.array([0., bulk]),
            Gc=np.array([9.375e-7/phi, 0.]), ell=np.array([2., 2.]),
            shape=np.array([1.01, 1.01]), capillary_offset=0., capillary_curvature=0.)
        count = 80
        F = np.eye(3)[None]+rng.uniform(-step, step, (count, 3, 3))
        damage, gradient = rng.uniform(0, 1, count), rng.uniform(-.1, .1, (count, 3))
        damage[::3], damage[1::3] = 0., 1.
        pressure = rng.uniform(-1e-7, 1e-4, count) if phi > .98 else rng.uniform(-.001, .01, count)
        F[0], damage[0], gradient[0], pressure[0] = np.eye(3), 0., 0., 0.
        values = constitutive_batch(F, np.linalg.inv(F), np.linalg.det(F), damage, gradient, pressure, data)
        errors = []
        for i in range(count):
            scalar = evaluate(F[i], damage[i], gradient[i], pressure[i], 0., data)
            assert scalar['fractions'][1] > 0
            expected = [scalar['masses'][1], scalar['fractions'][1], scalar['energy']]
            errors.append([abs(v[i]-e) for v, e in zip(values, expected)])
        maximum = np.max(errors, axis=0)
        assert np.max(maximum) < 1e-12, maximum
        primitive.append(dict(reference_fraction=phi, biot=biot, fluid_bulk=bulk,
            states=count, maximum_absolute_mass_fraction_energy_errors=maximum.tolist()))
    cases = [
        'merger-printed-fixedband1-h2-Eprime-storagewide-serial-preflight',
        'merger-printed-fixedband1-h1-Eprime-storagewide-serial-preflight',
        'merger-printed-tight-h2-sigma0-mpi4-t0p1',
        'merger-printed-spectralfix-h2-Eprime-mpi4-t0p1',
        'merger-sigma0-step81-tolerance-tight',
        'kgd-printed-toughness-low-storage-R40-h0p5-mpi2-basic-preflight',
        'kgd-printed-viscosity-corner-R40-h0p2-lobatto7-mpi4-bt-preflight',
        'kgd-printed-viscosity-corner-R400-x120-h0p5-mpi4-basic-preflight']
    bindings, reports = {}, []
    for evidence_stem in cases:
        oldfile = root/(evidence_stem+'-mass-power.json')
        original = json.loads(oldfile.read_text())
        case = original['case']
        receipt = root/(case+'.json')
        fields = Path('build/reference-model/wilson-landis')/(case+'.e')
        assert original['execution_receipt_sha256'] == digest(receipt)
        assert original['exodus_sha256'] == digest(fields)
        parameters = json.loads(receipt.read_text())['parameters']
        quadrature_type = parameters.get('quadrature_type', 'GAUSS')
        quadrature_count = len(rule(parameters.get('quadrature_order', 'FIFTH'), quadrature_type)[0])
        started = time.perf_counter()
        current = audit(case, power=True)
        elapsed = time.perf_counter()-started
        target = root/(args.evidence_name+'-'+case+'.json')
        assert not target.exists()
        current['driver_sha256'] = digest(Path('validation/reference_model/wilson_landis/verify_kgd_transport_batched.py'))
        target.write_text(json.dumps(current, indent=2)+'\n')
        for key in ['execution_exit_code', 'accepted_steps', 'final_time', 'requested_end_time',
                    'quadrature_points_per_axis', 'quadrature_type', 'source_rate_basis', 'fluid_bulk']:
            expected = (original.get(key, quadrature_type) if key == 'quadrature_type' else
                original.get(key, quadrature_count) if key == 'quadrature_points_per_axis' else original[key])
            assert expected == current[key], (case, key)
        differences = {k: abs(current[k]-original[k]) for k in
            ['independent_constitutive_mass_defect', 'maximum_global_mass_defect',
             'maximum_element_mass_rate_defect', 'time_integrated_numerical_pressure_work']}
        assert differences['independent_constitutive_mass_defect'] < 2e-12
        assert differences['maximum_global_mass_defect'] < 1e-9
        assert differences['maximum_element_mass_rate_defect'] < 5e-9
        a, b = original['power_diagnostic'], current['power_diagnostic']
        for key in ['injected_pressure_work', 'injected_chemical_work', 'physical_dissipation',
                    'numerical_pressure_work']:
            error = abs(a[key]-b[key])
            assert error < 1e-8*max(abs(a[key]), abs(b[key]))+1e-24, (case, key, error)
        assert abs(a['stored_energy_increment']-b['stored_energy_increment']) < 5e-12
        assert abs(a['integrated_energy_balance_defect']-b['integrated_energy_balance_defect']) < 5e-12
        with Dataset(fields) as mesh:
            old_dt = np.diff(np.asarray(mesh['time_whole'][:]))
        old_delta = np.cumsum([dt*(h['source_chemical_power']-h['physical_dissipation']-
            h['numerical_pressure_work']-h['energy_balance_defect'])
            for dt, h in zip(old_dt, a['history'])])
        new_delta = np.cumsum([dt*(h['source_chemical_power']-h['physical_dissipation']-
            h['numerical_pressure_work']-h['energy_balance_defect'])
            for dt, h in zip(old_dt, b['history'])])
        energy_history_error = float(np.max(abs(old_delta-new_delta)))
        assert energy_history_error < 5e-12
        reports.append(dict(case=case, batch_seconds=elapsed, metric_absolute_differences=differences,
            missing_historical_quadrature_fields=[k for k in ['quadrature_type', 'quadrature_points_per_axis'] if k not in original],
            energy_history_increment_maximum_difference=energy_history_error,
            instantaneous_energy_defect_maximum_difference=max(abs(x['energy_balance_defect']-
                y['energy_balance_defect']) for x, y in zip(a['history'], b['history'])),
            quadrature_type=current['quadrature_type'], quadrature_points_per_axis=current['quadrature_points_per_axis']))
        for p in [oldfile, target, receipt, fields]:
            bindings[str(p)] = digest(p)
        print(case, elapsed, differences, flush=True)
    for p in [Path(__file__), Path('validation/reference_model/model.py'),
        Path('validation/reference_model/wilson_landis/verify_kgd_transport.py'),
        Path('validation/reference_model/wilson_landis/verify_kgd_transport_batched.py')]:
        bindings[str(p)] = digest(p)
    target = root/(args.evidence_name+'.json')
    assert not target.exists()
    target.write_text(json.dumps(dict(scope='Batched single-solid/water reference versus scalar '
        'Brent energy and complete historical ledger/work evidence; original independent mass '
        'and conservation tolerances unchanged. Instantaneous energy-defect differences from '
        'differencing tiny energy increments are measured separately.', primitive_cases=primitive,
        ledger_cases=reports, passed=True, source_sha256=bindings), indent=2)+'\n')


if __name__ == '__main__':
    main()
