"""Verify compressible-water metadata against sealed finite-law material probes.

This is a reference-state tangent check, not a propagation or source-figure
verification. Historical receipts remain immutable; corrections are sidecars.
"""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import os
import subprocess
import sys
import time

import numpy as np
from scipy.optimize import brentq

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from model import Data, evaluate
from generate_material_probe import generate as generate_probe
from merger import generate as generate_merger


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def tangent(p):
    porosity = 1-p['reference_solid_fraction']
    mineral = (p['reference_solid_fraction']-p['K']/p['K_s'])/p['K_s']
    fluid = porosity/p['water_bulk'] if p['water_bulk'] > 0 else 0.
    total = mineral+fluid
    B = 1-p['K']/p['K_s']
    bulk = p['K']+B*B/total
    nu = (3*bulk-2*p['G'])/(2*(3*bulk+p['G']))
    E = 9*bulk*p['G']/(3*bulk+p['G'])
    return dict(reference_storage=mineral, fluid_reference_storage=fluid,
                total_reference_storage=total, undrained_bulk=bulk,
                undrained_nu=nu, undrained_Eprime=E/(1-nu*nu))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--name', default='merger-fluid-storage-metadata-r1')
    parser.add_argument('--app', default='.agent-runtime/active-property-cohort/moose_app/four_phase_fracture-opt')
    args = parser.parse_args()
    evidence = Path('validation/evidence/reference-model')/(args.name+'.json')
    runtime = Path('.agent-runtime/reference-model/wilson-landis')/args.name
    output = Path('build/reference-model/wilson-landis')/args.name
    assert not evidence.exists() and not runtime.exists() and not output.exists()
    runtime.mkdir(parents=True)
    output.mkdir(parents=True)
    app = Path(args.app).resolve()
    library = (app.parent/'lib/libfour_phase_fracture-opt.so.0').resolve()
    app_hash, library_hash = sha(app), sha(library)
    baseline_path = Path('.archive/20261203-previous-work/merger-fluid-storage-metadata/baseline.json')
    baseline = json.loads(baseline_path.read_text())
    env = dict(os.environ, LD_PRELOAD=str(library), OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1')
    cases = []
    for unit in ('Eprime', 'sigma0', 'incompressible_control'):
        deck = runtime/(unit+'-merger.i')
        p = generate_merger(deck, compressibility_unit='Eprime' if unit == 'incompressible_control' else unit,
                            printed_trace=True)
        if unit != 'incompressible_control':
            assert deck.read_bytes() == Path(baseline['cases'][unit]['input']).read_bytes()
            expected = tangent(p)
            for key, value in expected.items():
                np.testing.assert_allclose(p[key], value, rtol=1e-13)
        else:
            p['water_bulk'] = 0.
            expected = tangent(p)
        data = Data(G=np.array([p['G'], 0.]), K=np.array([p['K'], 0.]),
                    Ks=np.array([p['K_s'], 1.]), phi0=np.array([p['reference_solid_fraction'], 0.]),
                    rho0=np.ones(4), fluid_bulk=np.array([0., p['water_bulk']]),
                    Gc=np.array([p['Gc']/p['reference_solid_fraction'], 0.]),
                    ell=np.array([2., 2.]), shape=np.array([1.01, 1.01]),
                    capillary_offset=0., capillary_curvature=0.)
        initial_mass = evaluate(np.eye(3), 0., np.zeros(3), 0., 0., data)['masses'][1]
        probes = []
        epsilon = 1e-5
        for sign in (-1, 1):
            F = np.eye(3)*(1+sign*epsilon/3)
            pressure = brentq(lambda pw: evaluate(F, 0., np.zeros(3), pw, 0., data)['masses'][1]-initial_mass,
                              -.001, .001, xtol=1e-15)
            name = unit+('-minus' if sign < 0 else '-plus')
            deck = runtime/(name+'.i')
            reference = generate_probe(deck, F=F, d=0., pw=pressure, saturation=0., data=data)
            base = output/name
            command = [str(app), '--n-threads=1', '-i', str(deck), 'Outputs/file_base='+str(base)]
            log_path = runtime/(name+'.log')
            observed = set()
            with log_path.open('w') as log:
                child = subprocess.Popen(command, env=env, stdout=log, stderr=subprocess.STDOUT)
                while child.poll() is None:
                    try:
                        maps = Path(f'/proc/{child.pid}/maps').read_text()
                    except FileNotFoundError:
                        maps = ''
                    for line in maps.splitlines():
                        if 'libfour_phase_fracture-opt.so' in line:
                            observed.add(str(Path(line.split()[-1]).resolve()))
                    time.sleep(.02)
            assert child.returncode == 0, (name, log_path)
            assert observed == {str(library)}, (name, observed)
            csv_path = Path(str(base)+'.csv')
            with csv_path.open() as source:
                row = list(csv.DictReader(source))[-1]
            defect = max(abs(float(row[k])-v)/max(1., abs(v)) for k, v in reference.items())
            assert defect < 2e-6, (name, defect)
            mass_defect = abs(float(row['fracture_water_reference_mass'])-initial_mass)
            assert mass_defect < 2e-12, (name, mass_defect)
            stress = sum(float(row[f'fracture_P{i}{i}'])*F[i, i] for i in range(3))/(3*np.linalg.det(F))
            probes.append(dict(sign=sign, pressure=pressure, mean_cauchy_stress=stress,
                               compiled_scalar_defect=defect, mass_defect=mass_defect,
                               input=str(deck), input_sha256=sha(deck), command=command, exit_code=child.returncode,
                               actual_libraries=sorted(observed), csv=str(csv_path), csv_sha256=sha(csv_path),
                               log=str(log_path), log_sha256=sha(log_path)))
        measured = (probes[1]['mean_cauchy_stress']-probes[0]['mean_cauchy_stress'])/(2*epsilon)
        relative_defect = abs(measured/expected['undrained_bulk']-1)
        assert relative_defect < 2e-6, (unit, measured, expected)
        cases.append(dict(unit=unit, expected=expected, measured_bulk=measured,
                          relative_bulk_defect=relative_defect, probes=probes,
                          generated_input_unchanged=unit != 'incompressible_control'))
        print(unit, measured, relative_defect, flush=True)
    historical = []
    for path in sorted(evidence.parent.glob('merger*.json')):
        record = json.loads(path.read_text())
        p = record.get('parameters', {})
        if p.get('regime') != 'merger' or 'water_bulk' not in p:
            continue
        corrected = tangent(p)
        historical.append(dict(receipt=str(path), receipt_sha256=sha(path),
                               recorded={k: p.get(k) for k in corrected}, corrected=corrected))
    assert sha(app) == app_hash and sha(library) == library_hash
    sources = [Path(__file__), Path(__file__).with_name('merger.py'), Path(__file__).with_name('kgd.py'),
               Path('validation/reference_model/model.py'), Path('validation/reference_model/generate_material_probe.py')]
    evidence.write_text(json.dumps(dict(
        scope='Reference-state sealed single-solid/water finite-law tangent and metadata-only correction; no propagation, convergence or figure-match claim.',
        equations='Wilson-Landis Eqs2.53 and2.65; active constituent mineral law and fluid EOS at intact reference state.',
        app=str(app), app_sha256=app_hash, library=str(library), library_sha256=library_hash,
        baseline=str(baseline_path), baseline_sha256=sha(baseline_path), cases=cases,
        historical_metadata_sidecars=historical,
        historical_receipts_unchanged=True, source_sha256={str(p): sha(p) for p in sources}), indent=2)+'\n')


if __name__ == '__main__':
    main()
