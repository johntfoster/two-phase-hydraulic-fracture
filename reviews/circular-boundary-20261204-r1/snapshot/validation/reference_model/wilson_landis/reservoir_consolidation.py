"""Single-mesh pressurized reservoir for Wilson--Landis Figure 4.

Pressure and full damage are prescribed throughout negative X. Reservoir
solid motion is extended constantly from X=0 using nodal equality penalties;
its trace displacement remains an unknown. Source-unspecified data and this
reservoir assumption remain explicit. No new constitutive object is used.
"""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import os
import re
import subprocess
import sys

import numpy as np
from netCDF4 import Dataset, chartostring

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from input_file import block, section
from evolving_consolidation import generate as solid_generate
from diffuse_consolidation import rewrite
from consolidation import reference


def remove_object(text, section_name, name):
    pattern = r'^\['+section_name+r'\]\n.*?^\[\]\n'
    match = re.search(pattern, text, re.M | re.S)
    assert match, section_name
    modified, count = re.subn(r'^  \['+name+r'\]\n.*?^  \[\]\n?', '', match.group(), flags=re.M | re.S)
    assert count == 1, (section_name, name)
    return text[:match.start()]+modified+text[match.end():]


def generate(path, cells=400, steps=80, width=10., toughness=1e-8, printed_trace=True, motion_penalty=1.):
    if motion_penalty <= 0:
        raise ValueError('Reservoir motion equality penalty must be positive')
    p = solid_generate(path, cells, steps, toughness=toughness)
    spacing = p['L']/cells
    reservoir_cells = round(width/spacing)
    if reservoir_cells < 1 or abs(reservoir_cells*spacing-width) > 1e-10:
        raise ValueError('Reservoir width must be a positive whole number of solid cell widths')
    mesh = {
        'grid': {'type': 'GeneratedMeshGenerator', 'dim': 1, 'nx': cells+reservoir_cells,
                 'xmin': -width, 'xmax': p['L'], 'elem_type': 'EDGE3'},
        'solid': {'type': 'SubdomainBoundingBoxGenerator', 'input': 'grid',
                  'bottom_left': "'0 -1 -1'", 'top_right': f"'{p['L']+1} 1 1'", 'block_id': 1},
        'reservoir_nodes': {'type': 'BoundingBoxNodeSetGenerator', 'input': 'solid',
                            'bottom_left': f"'{-width-1} -1 -1'", 'top_right': "'1e-10 1 1'", 'new_boundary': 'reservoir'}}
    text = rewrite(path.read_text(), 'Mesh', section('Mesh', [block(k, v) for k, v in mesh.items()]))
    profile = p['initial_profile']
    positive = np.array(profile['x'])
    negative = np.linspace(-width, 0, 2*reservoir_cells+1)
    x = np.r_[negative, positive[1:]]
    u = np.r_[np.full(len(negative), profile['displacement'][0]), profile['displacement'][1:]]
    pressure = np.r_[np.full(len(negative), p['pressure_load']), profile['pressure'][1:]]
    values = lambda a: "'"+' '.join(f'{v:.17g}' for v in a)+"'"
    functions = {
        'initial_u': {'type': 'PiecewiseLinear', 'axis': 'x', 'x': values(x), 'y': values(u)},
        'initial_p': {'type': 'PiecewiseLinear', 'axis': 'x', 'x': values(x), 'y': values(pressure)},
        'damage_profile': {'type': 'ParsedFunction', 'expression': "'exp(-max(x,0)/2)'"},
        'load': {'type': 'ConstantFunction', 'value': p['pressure_load']}}
    text = rewrite(text, 'Functions', section('Functions', [block(k, v) for k, v in functions.items()]))
    text = remove_object(text, 'Variables', 'pressure_gauge')
    text = remove_object(text, 'Kernels', 'pressure_gauge')
    text = rewrite(text, 'ScalarKernels', '')
    text = remove_object(text, 'Postprocessors', 'integral_pressure_cell')
    text = remove_object(text, 'Postprocessors', 'water_outflow')
    for name in ('open_pw', 'open_pressure_cell', 'reservoir_damage'):
        text = remove_object(text, 'BCs', name)
    text = text.replace('[BCs]\n', '[BCs]\n'+block('reservoir_pressure', {
        'type': 'DirichletBC', 'variable': 'pw', 'boundary': 'reservoir', 'value': p['pressure_load']})+'\n', 1)
    text = text.replace('[AuxVariables]\n', '[AuxVariables]\n'+block('bounds_cell', {
        'family': 'MONOMIAL', 'order': 'CONSTANT'})+'\n', 1)
    for kind in ('lower', 'upper'):
        text = text.replace('[Bounds]\n', '[Bounds]\n'+block('reservoir_enrichment_'+kind, {
            'type': 'ConstantBounds', 'variable': 'bounds_cell', 'bounded_variable': 'pressure_cell',
            'bound_type': kind, 'bound_value': 0, 'block': 0})+'\n', 1)
    text += section('Constraints', [block(v, {
        'type': 'EqualValueBoundaryConstraint', 'variable': v, 'secondary': 'reservoir',
        'primary_node_coord': "'0 0 0'", 'formulation': 'penalty', 'penalty': motion_penalty}) for v in ('u', 'vs')])
    text = text.replace('[Postprocessors]\n', '[Postprocessors]\n'+block('water_mass_solid', {
        'type': 'ADElementIntegralMaterialProperty', 'mat_prop': 'fracture_water_reference_mass',
        'block': 1, 'execute_on': "'INITIAL TIMESTEP_END'"})+'\n', 1)
    if printed_trace:
        text = text.replace('  [flow]\n', '  [flow]\n    wilson_landis_trace_form = printed_one_third\n', 1)
        text = text.replace('  [transport]\n', '  [transport]\n    bulk_coefficient = fracture_flow_bulk_coefficient_w\n', 1)
    path.write_text(text)
    p.update(reservoir='negative-X region on the same mesh; prescribed full damage and EG pressure',
             reservoir_width=width, reservoir_cells=reservoir_cells,
             reservoir_solid_motion='constant extension of the unknown X=0 displacement and velocity; nodal equality penalties',
             reservoir_motion_penalty=motion_penalty,
             pressure_decomposition='reservoir continuous pressure=p0, reservoir enrichment=0; no global gauge',
             reservoir_mass='constrained rows supply pressure-reservoir reactions; audit unconstrained solid cells separately',
             printed_trace=printed_trace,
             initial_profile={'x': x.tolist(), 'displacement': u.tolist(), 'pressure': pressure.tolist()},
             initial_pressure_trace='prescribed p0 at X=0; positive-side undrained initial pressure interpolates over the first cell')
    return p


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--cells', type=int, default=400)
    parser.add_argument('--steps', type=int, default=80)
    parser.add_argument('--width', type=float, default=10.)
    parser.add_argument('--toughness', type=float, default=1e-8)
    parser.add_argument('--motion-penalty', type=float, default=1.)
    parser.add_argument('--deviatoric', action='store_true')
    parser.add_argument('--generate-only', action='store_true')
    parser.add_argument('--app', type=Path, default=Path('.agent-runtime/source-time-refinement-cohort/moose_app/four_phase_fracture-opt'))
    args = parser.parse_args()
    tag = lambda a: f'{a:g}'.replace('.', 'p').replace('-', 'm')
    name = f'consolidation-reservoir-n{args.cells}-t{args.steps}-R{tag(args.width)}-Gc{tag(args.toughness)}-'+('deviatoric' if args.deviatoric else 'printed')
    name += '-rigid'+tag(args.motion_penalty)
    runtime = Path('.agent-runtime/reference-model/wilson-landis')
    output = Path('build/reference-model/wilson-landis')
    runtime.mkdir(parents=True, exist_ok=True)
    output.mkdir(parents=True, exist_ok=True)
    path, base = runtime/(name+'.i'), output/name
    p = generate(path, args.cells, args.steps, args.width, args.toughness, not args.deviatoric, args.motion_penalty)
    if args.generate_only:
        print(path)
        return
    digest = lambda f: hashlib.sha256(f.read_bytes()).hexdigest()
    app = args.app.resolve()
    library = app.parent/'lib/libfour_phase_fracture-opt.so.0'
    sources = [path, app, library, Path(__file__), Path(__file__).with_name('evolving_consolidation.py'),
               Path(__file__).with_name('diffuse_consolidation.py'), Path(__file__).with_name('consolidation.py'),
               Path(__file__).resolve().parents[1]/'model.py',
               Path(__file__).resolve().parents[1]/'input_file.py']
    hashes = {str(f): digest(f) for f in sources}
    with (runtime/(name+'.log')).open('w') as log:
        result = subprocess.run([str(app), '--n-threads=1', '-i', str(path), 'Outputs/file_base='+str(base)],
                                env=dict(os.environ, LD_PRELOAD=str(library)), stdout=log, stderr=subprocess.STDOUT)
    rows = list(csv.DictReader(Path(str(base)+'.csv').open())) if Path(str(base)+'.csv').exists() else []
    receipt = dict(scope='single-mesh prescribed pressure/damage reservoir; source-unspecified width, motion and material data recorded',
                   parameters=p, exit_code=result.returncode, history=rows, source_sha256=hashes,
                   files_unchanged=all(digest(Path(f)) == h for f, h in hashes.items()))
    if len(rows)>1:
        with Dataset(Path(str(base)+'.e')) as mesh:
            names = list(chartostring(mesh['name_nod_var'][:]))
            d = np.asarray(mesh[f'vals_nod_var{names.index("damage")+1}'][:])
            receipt['minimum_damage_increment'] = float(np.min(np.diff(d, axis=0)))
            receipt['maximum_damage_growth'] = float(np.max(d[-1]-d[0]))
        receipt['records'] = []
        for row in rows[1:]:
            tau = p['diffusivity']*float(row['time'])/(4*p['L']**2)
            ur, pr = reference(tau, p)
            receipt['records'].append(dict(tau=tau, settlement=float(row['surface_displacement'])/(p['pressure_load']*p['L']/(p['Ku']+4/3)),
                                           pressure=float(row['pressure_right'])/p['pressure_load'], reference_settlement=ur, reference_pressure=pr))
    Path('validation/evidence/reference-model', name+'.json').write_text(json.dumps(receipt, indent=2)+'\n')
    assert result.returncode == 0, runtime/(name+'.log')
    assert receipt['files_unchanged']
    assert receipt['minimum_damage_increment'] > -1e-10
    print('Completed', name, 'independent reservoir and cell-flux audit still required')


if __name__ == '__main__':
    main()
