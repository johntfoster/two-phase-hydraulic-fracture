"""Isolate mechanical tangent checks near zero principal logarithmic strain."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import re
import subprocess
import time

from input_file import block, section


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--app', default='.agent-runtime/jacobian-action-row-cohort/moose_app/four_phase_fracture-opt')
    parser.add_argument('--evidence-name', default='near-identity-spectral-tangent-original')
    parser.add_argument('--three-dimensional', action='store_true')
    args = parser.parse_args()
    app = Path(args.app).resolve()
    library = app.parent/'lib/libfour_phase_fracture-opt.so.0'
    before = digest(library)
    folder = Path('.agent-runtime')/args.evidence_name
    folder.mkdir(exist_ok=False)
    cases = []
    components = ['ux', 'uy', 'uz'] if args.three_dimensional else ['ux', 'uy']
    for name, strain, damage, steps in [
        ('near_tension', 1e-9, .65, '1e-12 3e-13'),
        ('near_compression', -1e-9, .65, '1e-12 3e-13'),
        ('separated_tension', 1e-6, .65, '1e-9 3e-10'),
        ('intact_near', 1e-9, 0., '1e-12 3e-13')]:
        path, log = folder/(name+'.i'), folder/(name+'.log')
        objects = {
            'Problem': dict(type='FractureJacobianProbeProblem', probe_variables='ux',
                probe_steps="'"+steps+"'", probe_row_blocks='true'),
            'Mesh': dict(type='GeneratedMesh', dim=len(components), nx=1, ny=1,
                         elem_type='HEX27' if args.three_dimensional else 'QUAD9'),
            'Variables': {v: dict(order='SECOND') for v in components},
            'AuxVariables': {'d': dict(initial_condition=damage), 'pw': {}, 'sg': {}},
            'Functions': {'extension': dict(type='ParsedFunction', expression=f"'{strain:.17g}*x'")},
            'ICs': {'extension': dict(type='FunctionIC', variable='ux', function='extension')},
            'Materials': {'active': dict(type='ADReferenceDamageEnergy', displacements="'"+' '.join(components)+"'",
                damage='d', pressure_w='pw', gas_saturation='sg', G="'.375 0'", K="'.625 0'",
                K_s="'1e14 1'", reference_fraction="'.8 0'", reference_density="'1 1 1 1'",
                fluid_bulk="'0 0'", toughness="'0 0'", length="'2 2'", degradation_shape="'1.01 1.01'",
                capillary_offset=0, capillary_curvature=0)},
            'Kernels': {v: dict(type='ADFractureMixtureMomentum', variable=v, component=i,
                include_inertia='false', fluid_phases="''") for i, v in enumerate(components)},
            'Executioner': dict(type='Steady', solve_type='NEWTON', nl_abs_tol='1e-30', nl_rel_tol='1e-20'),
            'Outputs': dict(csv='true')}
        if args.three_dimensional:
            objects['Mesh']['nz'] = 1
        simple = {'Problem', 'Mesh', 'Executioner', 'Outputs'}
        path.write_text(''.join(section(title, [f'  {k} = {v}' for k, v in values.items()]) if title in simple
                               else section(title, [block(k, v) for k, v in values.items()])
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
        content = log.read_text()
        assert 'JACOBIAN_ACTION_PROBE_COMPLETE' in content and child.returncode != 0, log
        rows = [dict(variable=a, step=float(b), action_norm=float(c), fd_norm=float(d),
                     error_norm=float(e), relative_error=float(f)) for a, b, c, d, e, f in re.findall(
            r'JACOBIAN_ACTION variable=(\w+) step=(\S+) action_norm=(\S+) fd_norm=(\S+) error_norm=(\S+) relative_error=(\S+)', content)]
        blocks = [dict(column=a, row=b, step=float(c), action_norm=float(d), error_norm=float(e))
            for a, b, c, d, e in re.findall(
                r'JACOBIAN_ROW column=(\w+) row=(\w+) step=(\S+) action_norm=(\S+) error_norm=(\S+)', content)]
        assert len(rows) == 2 and len(blocks) == 2*len(components) and maps
        cases.append(dict(case=name, base_strain=strain, damage=damage, rows=rows, row_blocks=blocks,
            input_sha256=digest(path), log_sha256=digest(log), mapped_libraries=maps))
    assert digest(library) == before
    result = dict(scope='Single-element production elastic tangent at one near-zero principal strain and two zero strains; fixed damage, zero pressure/toughness, no fluid stress; numerical measurements only',
        dimension=len(components), cases=cases, library_sha256=before,
        source_sha256={str(p): digest(p) for p in [Path(__file__),
            app.parent/'src/materials/ADReferenceDamageEnergy.C',
            app.parent/'include/utils/ReferenceDamageConstitutive.h',
            app.parent/'src/problems/FractureJacobianProbeProblem.C']})
    target = Path('validation/evidence/reference-model')/(args.evidence_name+'.json')
    assert not target.exists()
    target.write_text(json.dumps(result, indent=2)+'\n')
    for case in cases:
        print(case['case'], [(v['step'], v['relative_error']) for v in case['rows']])


if __name__ == '__main__':
    main()
