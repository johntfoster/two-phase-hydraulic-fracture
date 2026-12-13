"""Check admissible finite-compression histories against a 90-digit mass reference."""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import os
import re
import subprocess

import mpmath as mp
import numpy as np

from generate_material_probe import generate
from model import Data


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--app', default='.agent-runtime/stable-storage-cohort/moose_app/four_phase_fracture-opt')
    parser.add_argument('--evidence-name', default='finite-storage-compression-original')
    parser.add_argument('--require-pass', action='store_true')
    args = parser.parse_args()
    folder = Path('.agent-runtime')/args.evidence_name
    folder.mkdir(exist_ok=False)
    app = Path(args.app).resolve()
    library = app.parent/'lib/libfour_phase_fracture-opt.so.0'
    before = digest(library)
    data = Data(mass=np.array([.55, .8]), Gc=np.zeros(2), capillary_offset=0., capillary_curvature=0.)
    F0 = np.diag([1.02, .99, 1.01])
    mp.mp.dps = 90

    def reference(F, pressure):
        J = mp.mpf(1)
        for value in np.diag(F):
            J *= mp.mpf(float(value))
        damage = mp.mpf(.35)
        chi = damage**2*(3-2*damage)
        solid = mp.mpf(0)
        for s in range(2):
            phi, K, Ks = map(mp.mpf, map(float, [data.phi0[s], data.K[s], data.Ks[s]]))
            b = (phi-K/Ks)/Ks*(1-chi)*mp.mpf(float(pressure))
            target = K/Ks*(1-chi)*mp.log(J)
            z = target/phi-mp.lambertw(b/phi*mp.exp(target/phi))
            solid += mp.mpf(float(data.mass[s]))/mp.mpf(float(data.rho0[s]))*mp.exp(z)
        pore_volume = J-solid
        assert 0 < pore_volume < J
        masses = [pore_volume*mp.mpf(fraction)*mp.mpf(float(data.rho0[f+2]))*
            (1+mp.mpf(float(pressure))/mp.mpf(float(data.fluid_bulk[f])))
            for f, fraction in enumerate([.25, .75])]
        return masses, float(pore_volume/J)

    initial_F = np.eye(3)+(F0-np.eye(3))
    old_mass, _ = reference(initial_F, .3)
    records = []
    for stretch in [.3, .001, 1e-6]:
        name = 'stretch-'+str(stretch)
        path, log = folder/(name+'.i'), folder/(name+'.log')
        generate(path, F=F0, d=.35, pw=.3, saturation=.25, data=data)
        text = path.read_text()
        for i, axis in enumerate(['x', 'y', 'z']):
            pattern = r'(\[u'+axis+r'_function\]\n.*?expression = \x27)(.*?)(\x27)'
            expression = f'((1-t)*({F0[i,i]-1:.17g})+t*({stretch-1:.17g}))*{axis}'
            text, count = re.subn(pattern, lambda m: m[1]+expression+m[3], text, flags=re.S)
            assert count == 1
        pressure = 1e5/stretch**3
        text = text.replace('[Functions]\n', '[Functions]\n  [pressure_history]\n    type = ParsedFunction\n'+
            f"    expression = '(1-t)*.3+t*({pressure:.17g})'\n  []\n")
        kernels = []
        for field, function in [('ux', 'ux_function'), ('uy', 'uy_function'),
                                ('uz', 'uz_function'), ('pw', 'pressure_history')]:
            kernels += [f'  [{field}_history]', '    type = FunctionAux', f'    variable = {field}',
                        f'    function = {function}', "    execute_on = 'INITIAL TIMESTEP_BEGIN'", '  []']
        text = text.replace('[AuxKernels]\n', '[AuxKernels]\n'+'\n'.join(kernels)+'\n')
        posts = []
        for phase in ['gas', 'water']:
            prop = 'fracture_'+phase+'_mass_rate'
            posts += [f'  [{prop}]', '    type = ADElementAverageMaterialProperty',
                      f'    mat_prop = {prop}', "    execute_on = 'INITIAL TIMESTEP_END'", '  []']
        text = text.replace('[Postprocessors]\n', '[Postprocessors]\n'+'\n'.join(posts)+'\n')
        text = text.replace('  type = Steady', '  type = Transient\n  scheme = implicit-euler\n  dt = 1\n  dtmin = 1\n  end_time = 1')
        text = text.replace('  csv = true', '  [csv]\n    type = CSV\n    precision = 17\n  []')
        path.write_text(text)
        expected_F = np.eye(3)*(1+float(stretch-1))
        new_mass, pore_fraction = reference(expected_F, pressure)
        with log.open('w') as output:
            child = subprocess.run([str(app), '--n-threads=1', '-i', str(path),
                'Outputs/file_base='+str(folder/name)], stdout=output, stderr=subprocess.STDOUT,
                env=dict(os.environ, LD_PRELOAD=str(library), OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1'))
        errors = {}
        if child.returncode == 0:
            rows = list(csv.DictReader((folder/(name+'.csv')).open()))
            assert len(rows) == 2 and float(rows[-1]['time']) == 1
            for f, phase in enumerate(['gas', 'water']):
                exact_rate = new_mass[f]-old_mass[f]
                computed = mp.mpf(float(rows[-1]['fracture_'+phase+'_mass_rate']))
                errors[phase] = float(abs(computed-exact_rate)/max(abs(exact_rate), mp.mpf('1e-30')))
        passed = child.returncode == 0 and max(errors.values(), default=1.) < 5e-8
        records.append(dict(stretch=stretch, pressure=pressure, reference_pore_fraction=pore_fraction,
            reference_state_admissible=True, execution_exit_code=child.returncode,
            relative_rate_errors=errors, passed=passed,
            input_sha256=digest(path), log_sha256=digest(log)))
        print(stretch, child.returncode, errors, flush=True)
    assert digest(library) == before
    target = Path('validation/evidence/reference-model')/(args.evidence_name+'.json')
    assert not target.exists()
    target.write_text(json.dumps(dict(scope='Prescribed 3D finite-compression/pressure jumps in '
        'two-solid/two-fluid material; independent 90-digit mineral and EOS masses. No PDE '
        'solution or claim of physical relevance to KGD loads. Relative tolerance5e-8 allows '
        'finite-element gradient roundoff when I+grad u is close to singular.', cases=records,
        library_sha256=before, source_sha256={str(p): digest(p) for p in [Path(__file__),
            Path('validation/reference_model/generate_material_probe.py'),
            app.parent/'src/materials/ADReferenceDamageEnergy.C',
            app.parent/'include/materials/ADReferenceDamageEnergy.h']}), indent=2)+'\n')
    if args.require_pass:
        assert all(r['passed'] for r in records), records


if __name__ == '__main__':
    main()
