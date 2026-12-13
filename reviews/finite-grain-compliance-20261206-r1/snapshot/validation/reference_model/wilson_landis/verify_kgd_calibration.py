"""Compiled small-storage calibrations used in the finite-solid KGD reduction.

The admissible mineral energy requires K < phi_s0 K_s. Approach the
zero-storage boundary from inside this range; do not change the material law.
"""
from pathlib import Path
import argparse, csv, hashlib, json, os, subprocess, sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from model import Data
from generate_material_probe import generate
from kgd import parameters


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--porosity',type=float,default=.001)
    parser.add_argument('--biot',type=float,default=.01)
    parser.add_argument('--name',default='kgd-calibration')
    args=parser.parse_args()
    selected=parameters(porosity=args.porosity,biot=args.biot)
    runtime = Path('.agent-runtime/reference-model/wilson-landis')/args.name
    output = Path('build/reference-model/wilson-landis')/args.name
    runtime.mkdir(parents=True, exist_ok=True)
    output.mkdir(parents=True, exist_ok=True)
    app = Path('moose_app/four_phase_fracture-opt').resolve()
    library = app.parent / 'lib/libfour_phase_fracture-opt.so.0'
    before = hashlib.sha256(library.read_bytes()).hexdigest()
    env = dict(os.environ, LD_PRELOAD=str(library))
    records = []
    for margin in dict.fromkeys((1e-4, 1e-6, 1e-8, selected['calibration_margin'])):
        p = selected
        phi = p['reference_solid_fraction']
        Ks = p['K'] / (phi-margin)
        data = Data(G=np.array([p['G'], 0]), K=np.array([p['K'], 0]),
                    Ks=np.array([Ks, 1]), phi0=np.array([phi, 0]),
                    rho0=np.ones(4), fluid_bulk=np.zeros(2),
                    Gc=np.array([p['Gc']/phi, 0]), ell=np.array([2., 2.]),
                    shape=np.array([1.01, 1.01]),
                    capillary_offset=0, capillary_curvature=0)
        measured = {}
        defects = []
        input_hashes = {}
        states = [('intact_minus', 0., -.01, np.eye(3)),
                  ('intact_plus', 0., .01, np.eye(3)),
                  ('damaged_tension', .5, .0002, np.diag([1.0002, 1.0004, 1.])),
                  ('broken_open', 1., .0002, np.diag([1., 1.01, 1.]))]
        storage = (phi-p['K']/Ks)/Ks
        epsilon = 1e-7
        for sign, suffix in ((-1, 'minus'), (1, 'plus')):
            F = np.eye(3)*(1+sign*epsilon)
            J = np.linalg.det(F)
            mineral_volume = (J-(1-phi))/phi
            pressure = ((p['K']/Ks)*np.log(J)-phi*np.log(mineral_volume))/(storage*mineral_volume)
            states.append(('undrained_'+suffix, 0., pressure, F))
        stresses = {}
        for state, damage, pressure, F in states:
            name = f'margin-{margin:.0e}-{state}'
            deck = runtime / (name+'.i')
            expected = generate(deck, F=F, d=damage, pw=pressure,
                                saturation=0., data=data)
            base = output / name
            with (runtime / (name+'.log')).open('w') as log:
                subprocess.run([str(app), '--n-threads=1', '-i', str(deck),
                                'Outputs/file_base='+str(base)], env=env,
                               stdout=log, stderr=subprocess.STDOUT, check=True)
            row = list(csv.DictReader(Path(str(base)+'.csv').open()))[-1]
            error = max(abs(float(row[k])-v)/max(1., abs(v))
                        for k, v in expected.items())
            assert error < 2e-6, (name, error)
            measured[state] = float(row['fracture_water_reference_mass'])
            stresses[state] = sum(float(row[f'fracture_P{i}{i}']) for i in range(3))
            defects.append(error)
            input_hashes[name] = hashlib.sha256(deck.read_bytes()).hexdigest()
        storage = (phi-p['K']/Ks)/Ks
        measured_storage = (measured['intact_plus']-measured['intact_minus'])/.02
        relative_error = abs(measured_storage-storage)/storage
        assert relative_error < 1e-5, (margin, storage, measured_storage)
        B0 = 1-p['K']/Ks
        undrained_bulk = p['K']+B0*B0/storage
        measured_bulk = (stresses['undrained_plus']-stresses['undrained_minus'])/(18*epsilon)
        bulk_error = abs(measured_bulk/undrained_bulk-1)
        assert bulk_error < 2e-5, (margin, measured_bulk, undrained_bulk)
        undrained_nu = (3*undrained_bulk-2*p['G'])/(2*(3*undrained_bulk+p['G']))
        undrained_E = 9*undrained_bulk*p['G']/(3*undrained_bulk+p['G'])
        assert p['K'] < phi*Ks
        records.append(dict(calibration_margin=margin, K_s=Ks,
                            B0=B0, storage_at_reference=storage,
                            undrained_bulk=undrained_bulk, measured_undrained_bulk=measured_bulk,
                            undrained_bulk_relative_defect=bulk_error,
                            undrained_Eprime=undrained_E/(1-undrained_nu**2),
                            measured_storage=measured_storage,
                            storage_relative_error=relative_error,
                            maximum_compiled_scalar_energy_defect=max(defects),
                            input_sha256=input_hashes))
        print(margin, 'storage', storage, 'undrained bulk', undrained_bulk, 'relative defects', relative_error, bulk_error, flush=True)
    assert before == hashlib.sha256(library.read_bytes()).hexdigest()
    receipt = dict(scope='Compiled constitutive small-storage family, not hydraulic propagation or storage-independence evidence',
                   cases=records, selected_calibration_margin=selected['calibration_margin'],
                   library_sha256=before, app_sha256=hashlib.sha256(app.read_bytes()).hexdigest(),
                   source_sha256={str(f): hashlib.sha256(f.read_bytes()).hexdigest()
                                  for f in (Path(__file__), Path(__file__).with_name('kgd.py'),
                                            Path('validation/reference_model/model.py'),
                                            Path('validation/reference_model/generate_material_probe.py'))})
    Path('validation/evidence/reference-model',args.name+'.json').write_text(json.dumps(receipt, indent=2)+'\n')


if __name__ == '__main__':
    main()
