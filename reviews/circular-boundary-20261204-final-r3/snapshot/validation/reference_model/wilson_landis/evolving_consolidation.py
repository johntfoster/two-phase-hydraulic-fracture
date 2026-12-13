"""Evolving solid-side damage with a condensed, pressurized reservoir.

This extends the prescribed-profile diagnostic, not the source's explicit
negative-X reservoir. The toughness and load are recorded sensitivity data:
Section 4.2 does not specify their ratio. No damage viscosity is introduced.
"""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import os
import subprocess
import sys

import numpy as np
from netCDF4 import Dataset, chartostring
from scipy.optimize import root

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from input_file import block, section
from model import Data, evaluate
from diffuse_consolidation import generate as prescribed_generate, rewrite
from consolidation import reference


def generate(path, cells=400, steps=80, p0=1e-4, toughness=1e-4):
    if toughness <= 0:
        raise ValueError('Evolving damage requires positive constituent toughness')
    p = prescribed_generate(path, cells, steps, p0)
    x = np.linspace(0, p['L'], 2*cells+1)
    damage = np.exp(-x/2)
    data = Data(G=np.array([1., 0.]), K=np.array([p['K'], 0.]),
                Ks=np.array([p['Ks'], 1.]), phi0=np.array([.9, 0.]),
                rho0=np.ones(4), fluid_bulk=np.array([0., p['Kfluid']]),
                Gc=np.array([toughness, 0.]), ell=np.array([2., 2.]),
                capillary_offset=0, capillary_curvature=0)
    stretches = np.full_like(x, p['initial_stretch'])
    pressures = np.full_like(x, p['initial_pressure'])
    guess = np.array([(p['initial_stretch']-1)/p0, p['initial_pressure']/p0])
    defects = []
    for i, X in enumerate(x):
        if X > 40:
            continue
        q = np.array([-damage[i]/2, 0., 0.])

        def residual(z):
            F = np.diag([1+p0*z[0], 1., 1.])
            h = 1e-6
            perturb = np.diag([h, 0., 0.])
            plus = evaluate(F+perturb, damage[i], q, p0*z[1], 0., data)
            minus = evaluate(F-perturb, damage[i], q, p0*z[1], 0., data)
            current = evaluate(F, damage[i], q, p0*z[1], 0., data)
            return np.array([(plus['potential']-minus['potential'])/(2*h)+p0,
                             current['masses'][1]-.1])/p0

        sol = root(residual, guess, tol=1e-8)
        defect = float(np.max(abs(residual(sol.x)))*p0)
        assert defect < 1e-9, (X, sol.message, defect)
        guess = sol.x
        stretches[i], pressures[i] = 1+p0*sol.x[0], p0*sol.x[1]
        defects.append(defect)
    integral = np.r_[0., np.cumsum(np.diff(x)*(.5*(stretches[1:]+stretches[:-1])-1))]
    displacement = integral-integral[-1]
    values = lambda a: "'"+' '.join(f'{v:.17g}' for v in a)+"'"
    functions = {
        'initial_u': {'type': 'PiecewiseLinear', 'axis': 'x', 'x': values(x), 'y': values(displacement)},
        'initial_p': {'type': 'PiecewiseLinear', 'axis': 'x', 'x': values(x), 'y': values(pressures)},
        'damage_profile': {'type': 'ParsedFunction', 'expression': "'exp(-x/2)'"},
        'load': {'type': 'ConstantFunction', 'value': p0}}
    text = path.read_text()
    # Move damage from the auxiliary system to the nonlinear system.
    text = text.replace('[Variables]\n', '[Variables]\n'+block('damage', {})+'\n', 1)
    text = rewrite(text, 'AuxVariables', section('AuxVariables', [block('bounds_dummy', {})]))
    text = rewrite(text, 'Functions', section('Functions', [block(k, v) for k, v in functions.items()]))
    old = "    toughness = '0 0'"
    assert text.count(old) == 1
    text = text.replace(old, f"    toughness = '{toughness:.17g} 0'")
    text = text.replace('[Kernels]\n', '[Kernels]\n'+block('damage', {
        'type': 'ADFractureWeakBalance', 'variable': 'damage',
        'local': 'fracture_damage_force', 'gradient': 'fracture_microstress'})+'\n', 1)
    text = text.replace('[BCs]\n', '[BCs]\n'+block('reservoir_damage', {
        'type': 'DirichletBC', 'variable': 'damage', 'boundary': 'left', 'value': 1})+'\n', 1)
    bounds = {
        'lower': {'type': 'VariableOldValueBounds', 'variable': 'bounds_dummy',
                  'bounded_variable': 'damage', 'bound_type': 'lower'},
        'upper': {'type': 'ConstantBounds', 'variable': 'bounds_dummy',
                  'bounded_variable': 'damage', 'bound_type': 'upper', 'bound_value': 1}}
    text = '[Problem]\n  type = FractureProblem\n[]\n'+text
    text += section('Bounds', [block(k, v) for k, v in bounds.items()])
    text += section('Dampers', [block('damage', {
        'type': 'MaxIncrement', 'variable': 'damage', 'max_increment': .05})])
    text = text.replace("petsc_options_iname = '-ksp_type -pc_type -pc_factor_mat_solver_type'",
                        "petsc_options_iname = '-ksp_type -pc_type -pc_factor_mat_solver_type -snes_type -snes_linesearch_type'")
    text = text.replace("petsc_options_value = 'preonly lu mumps'",
                        "petsc_options_value = 'preonly lu mumps vinewtonrsls basic'")
    text = text.replace('nl_max_its = 15', 'nl_max_its = 40')
    path.write_text(text)
    p.update(toughness=toughness, damage_evolution='rate independent with accepted-state lower bound',
             initial_damage='exp(-X/(2 ell0)), ell0=1',
             reservoir='condensed at X=0; explicit negative-X reservoir remains untested',
             source_parameter_match=False,
             maximum_local_initial_equilibrium_defect=max(defects),
             initial_diffuse_surface_displacement=float(displacement[0]),
             initial_profile={'x': x.tolist(), 'displacement': displacement.tolist(),
                              'pressure': pressures.tolist()})
    p.pop('prescribed_damage')
    return p


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--cells', type=int, default=400)
    parser.add_argument('--steps', type=int, default=80)
    parser.add_argument('--toughness', type=float, default=1e-4)
    parser.add_argument('--pressure', type=float, default=1e-4)
    parser.add_argument('--generate-only', action='store_true')
    parser.add_argument('--app', type=Path, default=Path('moose_app/four_phase_fracture-opt'))
    args = parser.parse_args()
    tag = f'{args.toughness:g}'.replace('.', 'p').replace('-', 'm')
    name = f'consolidation-eg-evolving-n{args.cells}-t{args.steps}-Gc{tag}'
    if args.pressure != 1e-4:
        name += '-p'+f'{args.pressure:g}'.replace('.', 'p').replace('-', 'm')
    runtime = Path('.agent-runtime/reference-model/wilson-landis')
    output = Path('build/reference-model/wilson-landis')
    runtime.mkdir(parents=True, exist_ok=True)
    output.mkdir(parents=True, exist_ok=True)
    path, base = runtime/(name+'.i'), output/name
    if args.pressure <= 0:
        raise ValueError('A positive pressure scale is required')
    p = generate(path, args.cells, args.steps, p0=args.pressure, toughness=args.toughness)
    if args.generate_only:
        print(path)
        return
    app = args.app.resolve()
    library = app.parent/'lib/libfour_phase_fracture-opt.so.0'
    digest = lambda file: hashlib.sha256(file.read_bytes()).hexdigest()
    hashes = {str(file): digest(file) for file in (path, app, library, Path(__file__))}
    with (runtime/(name+'.log')).open('w') as log:
        result = subprocess.run([str(app), '--n-threads=1', '-i', str(path), 'Outputs/file_base='+str(base)],
                                env=dict(os.environ, LD_PRELOAD=str(library)), stdout=log, stderr=subprocess.STDOUT)
    rows = list(csv.DictReader(base.with_suffix('.csv').open())) if base.with_suffix('.csv').exists() else []
    receipt = dict(scope='evolving solid-side damage, condensed reservoir; verification prerequisite, not matched Figure 4',
                   parameters=p, exit_code=result.returncode, history=rows, sha256=hashes,
                   files_unchanged=all(digest(Path(f)) == h for f, h in hashes.items()))
    if len(rows)>1:
        times = np.array([float(r['time']) for r in rows])
        mass = np.array([float(r['water_mass']) for r in rows])
        outflow = np.array([float(r['water_outflow']) for r in rows])
        receipt['maximum_global_water_mass_defect'] = float(np.max(abs(mass[1:]-mass[0]+np.cumsum(np.diff(times)*outflow[1:]))))
        with Dataset(base.with_suffix('.e')) as mesh:
            names = list(chartostring(mesh['name_nod_var'][:]))
            d = np.asarray(mesh[f'vals_nod_var{names.index("damage")+1}'][:])
            receipt['minimum_damage_increment'] = float(np.min(np.diff(d, axis=0)))
            receipt['maximum_damage'] = float(np.max(d))
            receipt['maximum_damage_growth'] = float(np.max(d[-1]-d[0]))
        receipt['records'] = []
        for r in rows[1:]:
            tau = p['diffusivity']*float(r['time'])/(4*p['L']**2)
            uref, pref = reference(tau, p)
            receipt['records'].append(dict(tau=tau, settlement=float(r['surface_displacement'])/(p['pressure_load']*p['L']/(p['Ku']+4/3)),
                                           pressure=float(r['pressure_right'])/p['pressure_load'], reference_settlement=uref, reference_pressure=pref))
    Path('validation/evidence/reference-model', name+'.json').write_text(json.dumps(receipt, indent=2)+'\n')
    assert result.returncode == 0, runtime/(name+'.log')
    assert receipt['files_unchanged']
    assert receipt['maximum_global_water_mass_defect'] < 1e-7
    assert receipt['minimum_damage_increment'] > -1e-10
    assert receipt['maximum_damage'] <= 1+1e-10
    print(name, 'mass defect', receipt['maximum_global_water_mass_defect'],
          'maximum damage growth', receipt['maximum_damage_growth'])


if __name__ == '__main__':
    main()
