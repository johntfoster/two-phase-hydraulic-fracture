"""Measure production material storage accuracy for tiny prescribed strains."""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import os
import subprocess
import time

import mpmath as mp

from input_file import block, section


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--app', default='moose_app/four_phase_fracture-opt')
    parser.add_argument('--evidence-name', default='storage-small-increment-original')
    args = parser.parse_args()
    app = Path(args.app).resolve()
    library = app.parent/'lib/libfour_phase_fracture-opt.so.0'
    before = digest(library)
    folder = Path('.agent-runtime')/args.evidence_name
    folder.mkdir(exist_ok=False)
    mp.mp.dps = 90
    records = []
    dt, base_strain = .001, 1e-12
    for label, damage, phi0, saturation, densities in [
        ('damaged_water', 1., .99, 0., [1., 1.]),
        ('intact_water', 0., .99, 0., [1., 1.]),
        ('damaged_two_fluids', 1., .9, .25, [.8, 1.2])]:
        for increment in [1e-12, 1e-14, 1e-16]:
            name = label+'-'+str(increment)
            path, log = folder/(name+'.i'), folder/(name+'.log')
            Ks = .625/.98 if phi0 == .99 else .625/.55
            objects = {
                'Problem': dict(solve='false'),
                'Mesh': dict(type='GeneratedMesh', dim=2, nx=1, ny=1, elem_type='QUAD9'),
                'AuxVariables': {'ux': dict(order='SECOND'), 'uy': dict(order='SECOND'),
                    'damage': dict(initial_condition=damage), 'pw': {},
                    'sg': dict(initial_condition=saturation)},
                'Functions': {'strain': dict(type='ParsedFunction',
                    expression=f"'({base_strain:.17g}+({increment/dt:.17g})*t)*x'")},
                'AuxKernels': {'ux': dict(type='FunctionAux', variable='ux', function='strain',
                    execute_on="'INITIAL TIMESTEP_BEGIN'")},
                'Materials': {'active': dict(type='ADReferenceDamageEnergy', displacements="'ux uy'",
                    damage='damage', pressure_w='pw', gas_saturation='sg', G="'.375 0'", K="'.625 0'",
                    K_s=f"'{Ks:.17g} 1'", reference_fraction=f"'{phi0:.17g} 0'",
                    reference_density=f"'1 1 {densities[0]:.17g} {densities[1]:.17g}'",
                    fluid_bulk="'4 8'", toughness="'0 0'", length="'2 2'",
                    degradation_shape="'1.01 1.01'")},
                'Postprocessors': {},
                'Executioner': dict(type='Transient', scheme='implicit-euler', dt=dt, end_time=dt),
                'Outputs': {'csv': dict(type='CSV', precision=17)}}
            for phase in ['gas', 'water']:
                for suffix in ['reference_mass', 'mass_rate']:
                    prop = 'fracture_'+phase+'_'+suffix
                    objects['Postprocessors'][prop] = dict(type='ADElementAverageMaterialProperty',
                        mat_prop=prop, execute_on="'INITIAL TIMESTEP_END'")
            simple = {'Problem', 'Mesh', 'Executioner'}
            path.write_text(''.join(section(title, [f'  {k} = {v}' for k, v in values.items()])
                if title in simple else section(title, [block(k, v) for k, v in values.items()])
                for title, values in objects.items()))
            maps = {}
            with log.open('w') as output:
                child = subprocess.Popen([str(app), '--n-threads=1', '-i', str(path),
                    'Outputs/file_base='+str(folder/name)], stdout=output, stderr=subprocess.STDOUT,
                    env=dict(os.environ, LD_PRELOAD=str(library), OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1'))
                while child.poll() is None:
                    try:
                        loaded = set(v.split()[-1] for v in Path('/proc', str(child.pid), 'maps').read_text().splitlines()
                                     if 'libfour_phase_fracture-opt.so' in v)
                        if loaded:
                            assert all(Path(v).resolve() == library.resolve() for v in loaded)
                            maps = {v: digest(v) for v in loaded}
                    except FileNotFoundError:
                        pass
                    time.sleep(.1)
            assert child.returncode == 0 and maps, log
            csvfile = folder/(name+'.csv')
            rows = list(csv.DictReader(csvfile.open()))
            assert len(rows) == 2 and abs(float(rows[-1]['time'])-dt) < 1e-15
            exponent = mp.mpf(.625)/mp.mpf(Ks)/mp.mpf(phi0)*(1-mp.mpf(damage)**2*(3-2*mp.mpf(damage)))

            def pore(strain):
                J = 1+strain
                return J-mp.mpf(phi0)*J**exponent

            change = pore(mp.mpf(base_strain)+mp.mpf(increment))-pore(mp.mpf(base_strain))
            errors = {}
            for phase, fraction, density in [('gas', saturation, densities[0]),
                                               ('water', 1-saturation, densities[1])]:
                exact = change*mp.mpf(fraction)*mp.mpf(density)/mp.mpf(dt)
                computed = float(rows[-1]['fracture_'+phase+'_mass_rate'])
                errors[phase] = dict(exact_rate=float(exact), computed_rate=computed,
                    absolute_rate_error=float(abs(mp.mpf(computed)-exact)),
                    relative_rate_error=float(abs(mp.mpf(computed)-exact)/abs(exact)) if exact else None)
            records.append(dict(case=label, increment=increment, base_strain=base_strain, damage=damage,
                solid_reference_fraction=phi0, saturation=saturation, phases=errors,
                mapped_libraries=maps, sha256={str(p): digest(p) for p in [path, log, csvfile]}))
            print(label, increment, {k: v['relative_rate_error'] for k, v in errors.items()}, flush=True)
    assert digest(library) == before
    target = Path('validation/evidence/reference-model')/(args.evidence_name+'.json')
    assert not target.exists()
    target.write_text(json.dumps(dict(scope='Prescribed affine material history only, zero pressure '
        'and fracture energy; exact finite pore-volume law at fixed intact/full damage with 90-digit '
        'increments. Measures arithmetic accuracy, not a PDE residual floor or its causal role.',
        precision_digits=90, dt=dt, cases=records, library_sha256=before,
        source_sha256={str(p): digest(p) for p in [Path(__file__),
            app.parent/'src/materials/ADReferenceDamageEnergy.C',
            app.parent/'include/utils/ReferenceDamageConstitutive.h',
            Path('validation/reference_model/input_file.py')]}), indent=2)+'\n')


if __name__ == '__main__':
    main()
