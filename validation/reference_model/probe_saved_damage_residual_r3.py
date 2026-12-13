"""Export the compiled damage row at a prescribed accepted-history state.

This is a static diagnostic with a prescribed backward-Euler viscous force,
not a restart or a new physical solution. Current and old fields are imported
with separate Q2/Q1/cell readers and retained for independent comparison.
"""
from pathlib import Path
import argparse
import hashlib
import json
import os
import re
import subprocess
import time
from netCDF4 import Dataset
from input_file import block, section
from accepted_history_snapshot import require_closed_history_data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case'); parser.add_argument('--state', required=True, type=int)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    assert args.case == 'physical-water-n24-growth-accepted-snapshot-r1', 'This diagnostic binds the named source deck.'
    E = Path('validation/evidence/reference-model')
    output = E/(args.name+'.json'); assert not output.exists()
    receipt = E/(args.case+'.json'); run = json.loads(receipt.read_text())
    assert require_closed_history_data(run) and run['all_ranks_library_verified']
    assert not run['parameters']['gas'] and run['parameters']['material_interface'] == 'one_solid_s_g_w'
    control_path = E/'saved-state-residual-export-known-Q1-r1.json'
    control = json.loads(control_path.read_text()); assert control['passed']
    sha = lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    for result in [run, control]:
        for p, h in result['bindings'].items(): assert sha(p) == h, p
    field = Path('build/reference-model')/(args.case+'.e')
    with Dataset(field) as f:
        times = f['time_whole'][:]
        assert len(f['eb_prop1']) == 1
        bulk = int(f['eb_prop1'][0])
        assert 1 <= args.state < len(times)
        dt = float(times[args.state]-times[args.state-1])
    parameters = run['parameters']
    original_deck = Path('.agent-runtime/reference-model/physical-grain-water-n24-native-t50-r1/flow.i')
    assert sha(original_deck) == run['input_sha256']
    source = original_deck.read_text()
    active = re.search(r'^  \[active\]\n.*?^  \[\]\n', source, re.M|re.S)
    assert active and 'type = ADReferenceDamageEnergy' in active[0]
    assert f"    beta_s = {parameters['beta_s']}" in active[0]
    runtime = Path('.agent-runtime/reference-model')/args.name; runtime.mkdir(exist_ok=False)
    prefix = runtime/'damage_row'; deck = runtime/'probe.i'; log = runtime/'probe.log'
    text = section('Mesh', [])
    text = text.replace('[Mesh]\n', f'[Mesh]\n  type = FileMesh\n  file = {field.resolve()}\n')
    text += section('Problem', [])
    text = text.replace('[Problem]\n', '[Problem]\n  type = FractureResidualExportProblem\n  export_variables = d\n'
                        f'  export_prefix = {prefix}\n')
    text += section('Variables', [block('d', dict(order='FIRST', scaling=1))])
    auxiliaries = [block(n, dict(order='SECOND' if n in ['ux', 'uy'] else 'FIRST'))
                   for n in ['ux', 'uy', 'pw', 'sg', 'old_damage']]
    auxiliaries.append(block('pressure_cell', dict(family='MONOMIAL', order='CONSTANT')))
    text += section('AuxVariables', auxiliaries)
    groups = [('current_q2', ['ux', 'uy'], args.state+1, 'SECOND'),
              ('current_q1', ['d', 'pw', 'sg'], args.state+1, 'FIRST'),
              ('current_cell', ['pressure_cell'], args.state+1, 'FIRST'),
              ('old_q1', ['d'], args.state, 'FIRST')]
    objects, initial = [], []
    for name, variables, index, order in groups:
        objects.append(block(name, dict(type='SolutionUserObject', mesh=field.resolve(),
            system_variables="'"+' '.join(variables)+"'", timestep=index, nodal_variable_order=order)))
        for variable in variables:
            target = 'old_damage' if name == 'old_q1' else variable
            initial.append(block(target, dict(type='SolutionIC', variable=target,
                solution_uo=name, from_variable=variable, from_subdomains=bulk, block=bulk)))
    text += section('UserObjects', objects)+section('ICs', initial)
    eta = parameters['damage_viscosity']
    known = block('known_viscous_damage_force', dict(type='ADParsedMaterial',
        property_name='known_viscous_damage_force', coupled_variables="'d old_damage'",
        material_property_names='fracture_J',
        expression=f"'{eta:.17g}*fracture_J*(d-old_damage)/{dt:.17g}'"))
    text += '[Materials]\n'+active[0]+known+'\n[]\n'
    text += section('Kernels', [block('damage_energy', dict(type='ADFractureWeakBalance', variable='d',
        local='fracture_damage_force', gradient='fracture_microstress')),
        block('damage_viscosity', dict(type='ADFractureWeakBalance', variable='d', local='known_viscous_damage_force'))])
    text += '''[Executioner]
  type = Steady
  solve_type = NEWTON
  automatic_scaling = false
  nl_abs_tol = 1e-30
  nl_rel_tol = 1e-30
  [Quadrature]
    order = FIFTH
  []
[]
[Outputs]
  exodus = true
  execute_on = INITIAL
[]
'''
    order = parameters.get('quadrature_order', 'FIFTH')
    assert order in ['FIFTH', 'SEVENTH', 'NINTH']
    assert f'    order = {order}' in source
    assert text.count('    order = FIFTH') == 1
    text = text.replace('    order = FIFTH', f'    order = {order}')
    deck.write_text(text)
    cohort = Path('.agent-runtime/saved-damage-residual-cohort-r1')
    built_path = cohort/'build-execution.json'; built = json.loads(built_path.read_text())
    assert built['exit_code'] == 0 and built['source_files_unchanged']
    app = (cohort/'moose_app/four_phase_fracture-opt').resolve()
    library = (app.parent/'lib/libfour_phase_fracture-opt.so.0').resolve()
    assert sha(library) == built['library_sha256']
    base = Path('build/reference-model')/args.name
    command = [str(app), '--n-threads=1', '-i', str(deck), 'Outputs/file_base='+str(base)]
    environment = dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1')
    environment.pop('LD_PRELOAD', None)
    observed = {}
    with log.open('x') as stream:
        child = subprocess.Popen(command, stdout=stream, stderr=subprocess.STDOUT, env=environment)
        while child.poll() is None:
            try:
                loaded = {str(Path(v.split()[-1]).resolve()) for v in Path('/proc', str(child.pid), 'maps').read_text().splitlines()
                          if 'libfour_phase_fracture-opt.so' in v}
                if loaded: observed = {p:sha(p) for p in loaded}
            except (FileNotFoundError, ProcessLookupError):
                pass
            time.sleep(.02)
    exported = Path(str(prefix)+'.d.0.csv')
    marker = 'SAVED_STATE_RESIDUAL_EXPORT_COMPLETE' in log.read_text()
    verified = set(observed) == {str(library)} and set(observed.values()) == {built['library_sha256']}
    paths = [Path(__file__), receipt, control_path, field, original_deck, deck, log,
             built_path, app, library, Path('validation/saved_damage_residual_traceability.yml')]
    paths.extend(p for p in [exported, base.with_suffix('.e')] if p.exists())
    output.write_text(json.dumps(dict(scope=__doc__, case=args.case, saved_state_index=args.state,
        current_saved_time=float(times[args.state]), previous_saved_time=float(times[args.state-1]), dt=dt,
        exit_code=child.returncode, expected_diagnostic_stop=marker,
        nodal_residual_export=str(exported), imported_fields=str(base.with_suffix('.e')),
        mapped_libraries=observed, actual_diagnostic_library_verified=verified,
        diagnostic_export_completed=bool(child.returncode != 0 and marker and exported.exists() and verified),
        field_import_verified=False, physical_solution_or_restart_qualification_established=False,
        command=command, bindings={str(p):sha(p) for p in paths}), indent=2)+'\n')
    print(output, marker, flush=True)
    assert child.returncode != 0 and marker and exported.exists() and verified, 'Preserve failed diagnostic evidence.'


if __name__ == '__main__':
    main()
