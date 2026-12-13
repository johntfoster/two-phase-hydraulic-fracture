"""Compiled material checks at states sampled beside a loaded damage vertex.

Trace ct-mineral-pressure-residual and active-constituent-damage-force in the
reference configuration. Freeze the sampled F and pressure in a small affine
patch, with the sampled damage gradient. Compare average local damage force
and reference microstress with independent envelope derivatives. This isolates
material values; it is neither a reassembled saved-field residual nor a solver,
field-repeatability, propagation or opening-resolution certificate.
"""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import os
import subprocess
import time

import numpy as np
from netCDF4 import Dataset, chartostring

from model import Data
from generate_one_solid_probe import one_solid_probe
from damaged_grain_field_reference import directional
from wilson_landis.circular_kgd_fields import basis


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case')
    parser.add_argument('--node', type=int, required=True)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    evidence = Path('validation/evidence/reference-model')
    source = evidence/(args.case+'.json')
    run = json.loads(source.read_text())
    assert run['exit_code'] == 0 and run['all_ranks_library_verified']
    for path, digest in run['bindings'].items():
        assert sha(path) == digest, path
    params = run['parameters']; m = params['material']; beta = params['beta_s']
    assert params['material_interface'] == 'one_solid_s_g_w'
    assert params['gas'] == 0 and beta == m['beta_s'] == 1/m['K_s']
    app = Path(params['app']).resolve()
    library = (app.parent/'lib/libfour_phase_fracture-opt.so.0').resolve()
    digest = sha(library); assert digest == run['library_sha256']
    runtime = Path('.agent-runtime/reference-model')/args.name
    output = Path('build/reference-model')/args.name
    receipt = evidence/(args.name+'.json')
    assert not runtime.exists() and not output.exists() and not receipt.exists()
    runtime.mkdir(); output.mkdir()
    data = Data(G=np.array([m['G'], 0.]), K=np.array([m['K'], 0.]),
        Ks=np.array([m['K_s'], 1.]), phi0=np.array([m['reference_solid_fraction'], 0.]),
        rho0=np.array([m['reference_density'][0], 1., *m['reference_density'][1:]]),
        Gc=np.array([m['toughness'], 0.]), ell=np.array([m['length'], 1.]),
        shape=np.array([m['degradation_shape'], 1.01]),
        fluid_bulk=np.array([m['gas_bulk'], m['water_bulk']]),
        capillary_offset=m['capillary_offset'], capillary_curvature=m['capillary_curvature'])
    field = Path('build/reference-model')/(args.case+'.e')
    with Dataset(field) as f:
        conn = np.asarray(f['connect1'][:], int)-1
        points = np.asarray(np.column_stack([f['coordx'][:], f['coordy'][:]]), float)
        names = list(chartostring(f['name_nod_var'][:]))
        nod = {n: np.asarray(f['vals_nod_var'+str(names.index(n)+1)][-1])
               for n in ['ux', 'uy', 'd', 'pw']}
        names = list(chartostring(f['name_elem_var'][:]))
        cell = np.asarray(f['vals_elem_var'+str(names.index('pressure_cell')+1)+'eb1'][-1])
        saved_time = float(f['time_whole'][-1])
    elements = np.flatnonzero(np.any(conn[:, :4] == args.node, axis=1))
    assert 1 <= len(elements) <= 4
    _, G, P, B = [v[0] for v in basis(0., 0.)]
    records = []; dependencies = [source, field, app, library, Path(__file__)]
    env = dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1')
    env.pop('LD_PRELOAD', None)
    span = 1e-6
    q, w = np.polynomial.legendre.leggauss(3)
    for element in elements:
        nodes = conn[element]; jac = points[nodes].T@G; inverse = np.linalg.inv(jac)
        F = np.eye(3)
        F[:2, :2] += np.column_stack([nod['ux'][nodes], nod['uy'][nodes]]).T@(G@inverse)
        damage = float(nod['d'][nodes[:4]]@P)
        gradient = np.zeros(3); gradient[:2] = nod['d'][nodes[:4]]@(B@inverse)
        pressure = float(nod['pw'][nodes[:4]]@P+cell[element])
        intercept = damage-span*sum(gradient[:2])/2
        label = 'element-'+str(element); deck = runtime/(label+'.i')
        one_solid_probe(deck, data=data, F=F, d=intercept, q=gradient,
                        pw=pressure, saturation=0.)
        text = deck.read_text()
        text = text.replace('  nx = 1\n', f'  nx = 1\n  xmax = {span}\n  ymax = {span}\n')
        assert text.count('    type = ADReferenceDamageEnergy\n') == 1
        text = text.replace('    type = ADReferenceDamageEnergy\n',
                            f'    type = ADReferenceDamageEnergy\n    beta_s = {beta:.17g}\n')
        deck.write_text(text)
        expected = np.zeros(3)
        for i, xi in enumerate(q):
            for j, eta in enumerate(q):
                d = intercept+gradient[:2]@(span*(np.array([xi, eta])+1)/2)
                directions = [(1., np.zeros(3)), (0., np.array([1., 0., 0.])),
                              (0., np.array([0., 1., 0.]))]
                for k, (dd, dg) in enumerate(directions):
                    expected[k] += w[i]*w[j]/4*directional(
                        F, d, gradient, pressure, data, np.zeros((3, 3)), dd, dg, beta)
        base = output/label; log = runtime/(label+'.log'); observed = None
        with log.open('x') as stream:
            child = subprocess.Popen([str(app), '--n-threads=1', '-i', str(deck),
                'Outputs/file_base='+str(base)], env=env, stdout=stream, stderr=subprocess.STDOUT)
            while child.poll() is None:
                try:
                    proc = Path('/proc', str(child.pid))
                    libs = {line.split()[-1] for line in (proc/'maps').read_text().splitlines()
                            if 'libfour_phase_fracture-opt.so.' in line}
                    if libs:
                        observed = dict(pid=child.pid, libraries={p: sha(p) for p in libs})
                except OSError:
                    pass
                time.sleep(.01)
        assert child.returncode == 0, log
        assert observed and set(observed['libraries'].values()) == {digest}
        actual = list(csv.DictReader(base.with_suffix('.csv').open()))[-1]
        keys = ['fracture_damage_force', 'microstress_0', 'microstress_1']
        values = np.array([float(actual[k]) for k in keys])
        errors = abs(values-expected)
        record = dict(element=int(element), F=F.tolist(), damage=damage,
            damage_gradient=gradient.tolist(), pressure=pressure, patch_side=span,
            properties=keys, compiled=values.tolist(), independent=expected.tolist(),
            absolute_errors=errors.tolist(), maximum_scaled_error=float(np.max(errors/np.maximum(1., abs(expected)))),
            observed_process=observed)
        record['passed'] = record['maximum_scaled_error'] < 2e-6
        records.append(record); dependencies += [deck, log, base.with_suffix('.csv')]
        print(label, record['maximum_scaled_error'], flush=True)
    dependencies += [Path(__file__).with_name(n) for n in ['generate_one_solid_probe.py',
        'generate_material_probe.py', 'damaged_grain_field_reference.py', 'model.py']]
    dependencies += [Path(__file__).parent/'wilson_landis'/n for n in
                     ['pressure_potential_direction.py', 'batched_pressure_potential.py', 'circular_kgd_fields.py']]
    passed = all(r['passed'] for r in records) and sha(library) == digest
    receipt.write_text(json.dumps(dict(scope=__doc__, passed=passed, case=args.case,
        node=args.node, time=saved_time, beta_s=beta, records=records,
        unchanged_material_value_gate=2e-6, library_sha256=digest,
        full_weak_residual_or_replay_accuracy_established=False,
        bindings={str(p): sha(p) for p in dependencies}), indent=2)+'\n')
    print(receipt, passed, flush=True); assert passed


if __name__ == '__main__':
    main()
