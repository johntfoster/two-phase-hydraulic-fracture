"""Known-solution tests for opt-in recoverable material-domain residuals.

The active material supplies rho_w=1+p. The numerical test equation is
integral(log(rho_w)*test)=0, not a phase mass balance. Its unique uniform
root is p=0; starting at9 makes the first full Newton trial inadmissible.
"""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import os
import re
import subprocess
import time

from netCDF4 import Dataset, chartostring
import numpy as np

from input_file import block, section


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def generate(path, recover, initial=9., line_search='bt', distributed=False, vi=False):
    groups = {
        'Problem': dict(type='FractureProblem', recover_function_domain_errors=str(recover).lower()),
        'Mesh': dict(type='GeneratedMesh', dim=2, nx=2 if distributed else 1, ny=1, elem_type='QUAD9'),
        'Variables': {'p': dict(initial_condition=initial)},
        'AuxVariables': {'ux': dict(order='SECOND'), 'uy': dict(order='SECOND'), 'd': dict(initial_condition=1)},
        'Materials': {
            'active': dict(type='ADReferenceDamageEnergy', displacements="'ux uy'", damage='d', pressure_w='p',
                G="'.375 0'", K="'.625 0'", K_s="'10 1'", reference_fraction="'.9 0'",
                reference_density="'1 1 1 1'", fluid_bulk="'0 1'", toughness="'0 0'",
                length="'2 2'", degradation_shape="'1.01 1.01'"),
            'density_from_inventory': dict(type='ADParsedMaterial', property_name='known_intrinsic_density',
                material_property_names="'fracture_water_reference_mass fracture_J fracture_water_fraction'",
                expression="'fracture_water_reference_mass/(fracture_J*fracture_water_fraction)'", enable_jit='true'),
            'known_residual': dict(type='ADParsedMaterial', property_name='known_log_density',
                material_property_names='known_intrinsic_density',
                expression="'log(known_intrinsic_density)'", enable_jit='true')},
        'Kernels': {'known_equation': dict(type='ADFractureWeakBalance', variable='p', local='known_log_density')},
        'Postprocessors': {'pressure': dict(type='ElementAverageValue', variable='p'),
            'density': dict(type='ADElementIntegralMaterialProperty', mat_prop='known_intrinsic_density')},
        'Executioner': dict(type='Steady', solve_type='NEWTON', nl_abs_tol='1e-11', nl_rel_tol='1e-11', nl_max_its=30,
            petsc_options_iname="'-snes_type -snes_linesearch_type -ksp_type -pc_type -pc_factor_mat_solver_type'",
            petsc_options_value=f"'newtonls {line_search} preonly lu mumps'"),
        'Outputs': dict(csv='true', exodus='true')}
    if distributed:
        groups['Variables']['p'].pop('initial_condition')
        groups['Functions'] = {'initial_pressure': dict(type='ParsedFunction', expression="'if(x<0.25,9,0)'")}
        groups['ICs'] = {'pressure': dict(type='FunctionIC', variable='p', function='initial_pressure')}
    if vi:
        groups['AuxVariables'].pop('d')
        groups['Variables']['d'] = dict(initial_condition=1)
        groups['AuxVariables']['bounds_dummy'] = {}
        groups['Materials']['fixed_damage_residual'] = dict(type='ADParsedMaterial',
            property_name='known_damage_constraint', coupled_variables='d', expression="'d-1'", enable_jit='true')
        groups['Kernels']['fixed_damage_equation'] = dict(type='ADFractureWeakBalance',
            variable='d', local='known_damage_constraint')
        groups['Bounds'] = {name: dict(type='ConstantBounds', variable='bounds_dummy',
            bounded_variable='d', bound_type=name, bound_value=1) for name in ('lower', 'upper')}
        groups['Dampers'] = {'pressure': dict(type='MaxIncrement', variable='p', max_increment=20)}
        groups['Executioner']['petsc_options_value'] = groups['Executioner']['petsc_options_value'].replace('newtonls', 'vinewtonrsls')
    simple = {'Problem', 'Mesh', 'Executioner', 'Outputs'}
    path.write_text(''.join(section(name, [f'  {k} = {v}' for k, v in entries.items()]) if name in simple
                           else section(name, [block(k, v) for k, v in entries.items()])
                           for name, entries in groups.items()))


def run_case(name, app, recover, initial=9., line_search='bt', distributed=False, vi=False):
    directory = Path('.agent-runtime/domain-recovery')
    directory.mkdir(exist_ok=True)
    output = Path('build/reference-model/domain-recovery')
    output.mkdir(exist_ok=True)
    input_path, log = directory/(name+'.i'), directory/(name+'.log')
    saved = directory/(name+'-result.json')
    if saved.exists():
        result = json.loads(saved.read_text())
        expected = directory/(name+'-replay.i')
        generate(expected, recover, initial, line_search, distributed, vi)
        assert expected.read_bytes() == input_path.read_bytes()
        assert result['input_sha256']==digest(input_path) and result['log_sha256']==digest(log)
        assert result['library_sha256']==digest(app.parent/'lib/libfour_phase_fracture-opt.so.0')
        values = None
        if result['exit_code']==0:
            exodus = output/(name+'.e')
            assert result['exodus_sha256']==digest(exodus)
            with Dataset(exodus) as mesh:
                names = list(chartostring(mesh['name_nod_var'][:]))
                values = np.asarray(mesh[f'vals_nod_var{names.index("p")+1}'][-1])
        print(json.dumps(result, indent=2), flush=True)
        return result, values
    assert not log.exists(), 'Preserve existing control runs'
    generate(input_path, recover, initial, line_search, distributed, vi)
    base = output/name
    library = app.parent/'lib/libfour_phase_fracture-opt.so.0'
    before = digest(library)
    command = [str(app), '--n-threads=1', '-i', str(input_path), 'Outputs/file_base='+str(base)]
    env = dict(os.environ, OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1')
    env.pop('LD_PRELOAD', None)
    env['LD_LIBRARY_PATH'] = str(library.parent)+':'+env.get('LD_LIBRARY_PATH', '')
    if distributed:
        command = ['.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh', 'run', '--',
                   'mpiexec', '--bind-to', 'none', '-n', '2']+command
    bindings = {}
    with log.open('w') as stream:
        child = subprocess.Popen(command, stdout=stream, stderr=subprocess.STDOUT, env=env)
        deadline = time.monotonic()+45
        while child.poll() is None and len(bindings) < (2 if distributed else 1) and time.monotonic() < deadline:
            for proc in Path('/proc').iterdir():
                if not proc.name.isdigit():
                    continue
                try:
                    cmd = proc.joinpath('cmdline').read_bytes().decode().replace('\0', ' ')
                    if not cmd.startswith(str(app)) or 'Outputs/file_base='+str(base) not in cmd:
                        continue
                    loaded = set(s.split()[-1] for s in proc.joinpath('maps').read_text().splitlines()
                                 if 'libfour_phase_fracture-opt.so' in s)
                    if loaded:
                        assert all(Path(p).resolve()==library.resolve() for p in loaded)
                        bindings[proc.name] = sorted(loaded)
                except (FileNotFoundError, ProcessLookupError):
                    continue
            time.sleep(.02)
        code = child.wait()
    text = re.sub(r'\x1b\[[0-9;]*m', '', log.read_text(errors='replace'))
    result = dict(case=name, recover=recover, initial_pressure=initial, line_search=line_search,
        mpi_ranks=2 if distributed else 1, variational_inequality=vi, exit_code=code,
        actual_active_material_domain_errors=text.count('Fluid pressure gives nonpositive intrinsic density.'),
        recoverable_rejections=text.count('FractureProblem: rejected residual-domain trial; PETSc may backtrack.'),
        nonlinear_residual_norms=[float(x) for x in re.findall(r'Nonlinear \|R\| = ([\deE+\-.]+)', text)],
        input_sha256=digest(input_path), log_sha256=digest(log), library_sha256=before,
        library_unchanged=before==digest(library), mapped_libraries=bindings, command=command)
    assert result['library_unchanged']
    assert len(bindings) == (2 if distributed else 1), 'Execution binding was not observed'
    values = None
    if code == 0:
        with base.with_suffix('.csv').open() as stream:
            rows = list(csv.DictReader(stream))
        result['final_pressure_mean'] = float(rows[-1]['pressure'])
        result['final_density_integral'] = float(rows[-1]['density'])
        with Dataset(base.with_suffix('.e')) as mesh:
            names = list(chartostring(mesh['name_nod_var'][:]))
            values = np.asarray(mesh[f'vals_nod_var{names.index("p")+1}'][-1])
        result['maximum_final_nodal_pressure_error'] = float(np.max(abs(values)))
        assert result['maximum_final_nodal_pressure_error'] < 2e-9
        assert abs(result['final_density_integral']-1) < 2e-9
        result['exodus_sha256'] = digest(base.with_suffix('.e'))
    print(json.dumps(result, indent=2), flush=True)
    saved.write_text(json.dumps(result, indent=2)+'\n')
    return result, values


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--app', default='moose_app/four_phase_fracture-opt')
    parser.add_argument('--with-vi', action='store_true')
    args = parser.parse_args()
    app = Path(args.app).resolve()
    cases = []
    baseline, old = run_case('positive-default', app, False, .25)
    enabled, new = run_case('positive-enabled', app, True, .25)
    assert baseline['exit_code'] == enabled['exit_code'] == 0
    assert np.array_equal(old, new) and baseline['nonlinear_residual_norms'] == enabled['nonlinear_residual_norms']
    cases += [baseline, enabled]
    for name, recover, initial, search, distributed, expected_success in [
            ('domain-default', False, 9., 'bt', False, False),
            ('domain-enabled', True, 9., 'bt', False, True),
            ('domain-basic', True, 9., 'basic', False, False),
            ('invalid-initial', True, -2., 'bt', False, False),
            ('domain-mpi2', True, 9., 'bt', True, True)]:
        result, _ = run_case(name, app, recover, initial, search, distributed)
        assert (result['exit_code']==0) == expected_success, name
        assert result['actual_active_material_domain_errors'] > 0, name
        if expected_success:
            assert result['recoverable_rejections'] > 0, name
        cases.append(result)
    if args.with_vi:
        result, _ = run_case('domain-vi', app, True, vi=True)
        assert result['exit_code']==0 and result['actual_active_material_domain_errors']>0
        assert result['recoverable_rejections']>0
        cases.append(result)
    proof = dict(scope='Known-solution residual-domain recovery with the sole active material; not a fluid mass balance or fracture verification',
        exact_solution='p=0, intrinsic water density1',
        full_uniform_Newton_trial='9-10 log(10)=-14.02585093, outside density domain p>-1',
        positive_case_fields_and_iteration_history_bit_preserved=True, cases=cases,
        driver_sha256=digest(__file__),
        source_sha256={str(p): digest(p) for p in [Path('moose_app/src/problems/FractureProblem.C'),
            Path('moose_app/include/problems/FractureProblem.h'), Path('moose_app/src/materials/ADReferenceDamageEnergy.C')]},
        limitation='An opt-in numerical globalization control; coupled mass/work, bounded saturation, damage VI and all-time pore checks remain required.')
    output = Path('provenance/revision-20261203')/('domain-recovery-known-solution-vi.json' if args.with_vi else 'domain-recovery-known-solution.json')
    assert not output.exists()
    output.write_text(json.dumps(proof, indent=2)+'\n')


if __name__ == '__main__':
    main()
