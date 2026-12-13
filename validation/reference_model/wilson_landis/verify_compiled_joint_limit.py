"""Compare the compiled finite material with the joint benchmark parameter family.

Prescribed homogeneous states test energy, pore volume, mineral volume, Piola
stress and damage force against a high-precision scalar potential. This does
not establish coupled KGD propagation, transient storage or mesh convergence.
The zero fully damaged grain compliance is specific to the matched benchmark.
"""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import os
import subprocess
import time

import mpmath as mp


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def deck(F, d, p, G, K, Ks, solid, Gcs):
    lines = ['[Mesh]', '  type = GeneratedMesh', '  dim = 2',
             '  nx = 1', '  ny = 1', '  elem_type = QUAD9', '[]',
             '[Problem]', '  solve = false', '[]', '[AuxVariables]']
    for i, axis in enumerate(['x', 'y']):
        lines += [f'  [u{axis}]', '    family = LAGRANGE', '    order = SECOND',
                  '    [InitialCondition]', '      type = FunctionIC',
                  f'      function = u{axis}', '    []', '  []']
    for name, value in [('damage', d), ('pw', p), ('sg', 0)]:
        lines += [f'  [{name}]', '    family = LAGRANGE', '    order = FIRST',
                  f'    initial_condition = {float(value):.17g}', '  []']
    lines += ['[]', '[Functions]']
    for i, axis in enumerate(['x', 'y']):
        expr = '+'.join(f'({float(F[i,j]-(i==j)):.17g})*{a}' for j, a in enumerate(['x', 'y']))
        lines += [f'  [u{axis}]', '    type = ParsedFunction', f"    expression = '{expr}'", '  []']
    lines += ['[]', '[Materials]', '  [active]', '    type = ADReferenceDamageEnergy',
              "    displacements = 'ux uy'", '    damage = damage',
              '    pressure_w = pw', '    gas_saturation = sg', '    beta_s = 0']
    for key, value in [('G', G), ('K', K), ('K_s', Ks), ('reference_fraction', solid),
                       ('toughness', Gcs), ('length', 2), ('degradation_shape', 1.01)]:
        lines += [f"    {key} = '{float(value):.17g}'"]
    lines += ["    reference_density = '1 1 1'", "    fluid_bulk = '0 0'",
              '    capillary_offset = 0', '    capillary_curvature = 0', '  []', '[]', '[Postprocessors]']
    keys = ['fracture_J', 'fracture_reference_energy', 'fracture_water_fraction',
            'fracture_gas_fraction', 'fracture_water_reference_mass',
            'fracture_mineral_volume', 'fracture_damage_force']
    keys += [f'fracture_P{i}{j}' for i in range(3) for j in range(3)]
    for key in keys:
        lines += [f'  [{key}]', '    type = ADElementAverageMaterialProperty',
                  f'    mat_prop = {key}', '    execute_on = INITIAL', '  []']
    lines += ['[]', '[Executioner]', '  type = Steady', '  [Quadrature]',
              '    order = FIFTH', '  []', '[]', '[Outputs]',
              '  [csv]', '    type = CSV', '    precision = 17', '  []', '[]']
    return '\n'.join(lines) + '\n'


def scalar(F, d, p, G, K, Ks, solid, Gcs):
    J = mp.det(F)
    chi = d*d*(3-2*d)
    C = (solid-K/Ks)/Ks*(1-chi)
    x = K/Ks*(1-chi)
    h = Gcs*d*d/4
    r0 = mp.exp(x*mp.log(J)/solid)
    z = C*(p+h)*r0/solid
    r = r0 if z == 0 else r0*mp.lambertw(z)/z
    e = [mp.log(v)/2 for v in mp.eigsy(F.T*F, eigvals_only=True)]
    tr = sum(e)
    plus = (K-2*G/3)/2*max(tr, 0)**2+G*sum(max(v, 0)**2 for v in e)
    minus = (K-2*G/3)/2*min(tr, 0)**2+G*sum(min(v, 0)**2 for v in e)
    W = G/2*sum(mp.expm1(2*(v-tr/3))-2*(v-tr/3) for v in e)+K/2*mp.log(J)**2
    gd = mp.mpf('1.01')*(1-(mp.mpf('.01')/mp.mpf('1.01'))**((1-d)**2))
    elastic = W*(gd*plus+minus)/(plus+minus)
    volume = J-solid*r
    energy = elastic+C*(p+h)**2*r*r/2+solid*r*h
    return dict(J=J, r=r, volume=volume, energy=energy, potential=energy-p*volume)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name', required=True)
    parser.add_argument('--app', required=True)
    parser.add_argument('--cpu', type=int, default=4)
    a = parser.parse_args()
    root = Path('.agent-runtime/reference-model/wilson-landis')/a.name
    output = Path('build/reference-model/wilson-landis')/a.name
    receipt = Path('validation/evidence/reference-model')/(a.name+'.json')
    assert not root.exists() and not output.exists() and not receipt.exists()
    root.mkdir(); output.mkdir()
    os.sched_setaffinity(0, {a.cpu})
    mp.mp.dps = 70
    exact = lambda v: mp.mpf(format(float(v), '.17g'))
    G, K, Ghat = map(mp.mpf, ['.375', '.625', '.0000009375'])
    app = Path(a.app).resolve(); lib = app.parent/'lib/libfour_phase_fracture-opt.so.0'
    digest = sha(lib)
    env = dict(os.environ, LD_PRELOAD=str(lib), OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1')
    paths = [Path(__file__), app, lib, app.parent/'src/materials/ADReferenceDamageEnergy.C',
             app.parent/'include/materials/ADReferenceDamageEnergy.h',
             Path('sections/coupled_theory.tex'), Path('agent_workflows/joint-impermeable-benchmark-limit.md')]
    records = []
    for power in [2, 4, 6]:
        eta = mp.mpf(10)**(-power)
        porosity = mp.mpf('.01')*mp.sqrt(eta); storage = mp.mpf('.001')*eta
        B = porosity+2*K*storage/(1-porosity+mp.sqrt((1-porosity)**2-4*K*storage))
        Ks = exact(K/(1-B)); solid = exact(1-porosity); Gcs = exact(Ghat*eta**2/solid)
        assert solid-K/Ks > 0
        for strain in ['extension', 'mixed']:
            H = mp.diag([mp.mpf('.02'), mp.mpf('.01') if strain == 'extension' else mp.mpf('-.01'), 0])
            # Use exactly the input displacement-gradient data in the reference.
            F = mp.eye(3)+mp.matrix([[exact(eta*H[i,j]) for j in range(3)] for i in range(3)])
            for damage in ['0', '.35', '1']:
                d = exact(damage)
                for pressure in ['.001', '-.0003']:
                    p = exact(eta*mp.mpf(pressure)); label = f'eta1e-{power}-{strain}-d{damage}-p{pressure}'.replace('.', 'p')
                    input_path = root/(label+'.i'); input_path.write_text(deck(F, d, p, G, K, Ks, solid, Gcs))
                    ref = scalar(F, d, p, G, K, Ks, solid, Gcs)
                    expected = dict(fracture_J=ref['J'], fracture_reference_energy=ref['energy'],
                                    fracture_water_fraction=ref['volume']/ref['J'], fracture_gas_fraction=0,
                                    fracture_water_reference_mass=ref['volume'], fracture_mineral_volume=ref['r'])
                    eps = mp.mpf('1e-22')
                    potential = lambda f, damage: scalar(f, damage, p, G, K, Ks, solid, Gcs)['potential']
                    for i in range(3):
                        for j in range(3):
                            delta = mp.zeros(3); delta[i,j] = eps
                            expected[f'fracture_P{i}{j}'] = (potential(F+delta, d)-potential(F-delta, d))/(2*eps)
                    expected['fracture_damage_force'] = (potential(F, d+eps)-potential(F, d-eps))/(2*eps)
                    base = output/label; log = root/(label+'.log'); observed = None
                    with log.open('x') as stream:
                        child = subprocess.Popen([str(app), '--n-threads=1', '-i', str(input_path),
                                                  'Outputs/file_base='+str(base)], env=env, stdout=stream, stderr=subprocess.STDOUT)
                        while child.poll() is None:
                            try:
                                proc = Path('/proc', str(child.pid))
                                loaded = {v.split()[-1] for v in proc.joinpath('maps').read_text().splitlines()
                                          if 'libfour_phase_fracture-opt.so.' in v}
                                if loaded and observed is None:
                                    observed = dict(pid=child.pid, birth_ticks=int(proc.joinpath('stat').read_text().rsplit(')',1)[1].split()[19]),
                                                    libraries={v: sha(v) for v in loaded})
                            except (FileNotFoundError, ProcessLookupError):
                                pass
                            time.sleep(.01)
                    assert child.returncode == 0, f'Preserve failed execution: {log}'
                    assert observed and set(observed['libraries'].values()) == {digest}
                    actual = {key: mp.mpf(value) for key, value in list(csv.DictReader(base.with_suffix('.csv').open()))[-1].items()}
                    # Normalize by the physical small-opening scales, rather than unity.
                    scales = {key: eta if key.startswith('fracture_P') or key in
                              ['fracture_water_fraction', 'fracture_water_reference_mass'] else mp.mpf(1) for key in expected}
                    scales.update(fracture_reference_energy=eta**2, fracture_damage_force=eta**2)
                    defects = {key: float(abs(actual[key]-value)/scales[key]) for key, value in expected.items()}
                    passed = max(defects.values()) < 2e-6 and actual['fracture_water_fraction'] > 0 and actual['fracture_gas_fraction'] == 0
                    records.append(dict(case=label, eta=float(eta), reference_porosity=float(1-solid), K_s=float(Ks),
                                        actual_storage=float((solid-K/Ks)/Ks), passed=passed,
                                        maximum_normalized_defect=max(defects.values()), component_defects=defects,
                                        minimum_pore_fraction=float(actual['fracture_water_fraction']), observed_process=observed))
                    paths += [input_path, log, base.with_suffix('.csv')]
                    print(label, passed, max(defects.values()), flush=True)
    result = dict(scope=__doc__, passed=all(r['passed'] for r in records), records=records,
                  decimal_reference_precision=70, scalar_derivative_step='1e-22', normalized_gate=2e-6,
                  library_sha256=digest, library_unchanged=sha(lib) == digest,
                  material_parameters_vary_between_runs=True, constitutive_model_changed=False,
                  transient_storage_verified=False, coupled_KGD_verified=False, physical_opening_range_verified=None,
                  bindings={str(path): sha(path) for path in paths})
    result['passed'] = result['passed'] and result['library_unchanged']
    receipt.write_text(json.dumps(result, indent=2)+'\n'); print(receipt, result['passed'], flush=True)
    assert result['passed'], 'Preserve failed compiled material evidence.'


if __name__ == '__main__':
    main()
