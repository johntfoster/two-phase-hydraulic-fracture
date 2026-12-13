"""Measure the same affine gradient diagnostic with hierarchical Q2 displacement.

Constant deformation, pressure, damage and saturation give zero fraction
gradients. Sample every seventh-order quadrature point before element
averaging and compare rigid displacement translations on thin Q2 cells.
This diagnostic does not establish a coupled solver's failure mechanism.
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
import numpy as np
from generate_one_solid_probe import one_solid_probe, reference_data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name', required=True)
    parser.add_argument('--app', default='.agent-runtime/vi-field-split-cohort-r3/moose_app/four_phase_fracture-opt')
    args = parser.parse_args(); runtime = Path('.agent-runtime/reference-model')/args.name
    root = Path('build/reference-model')/args.name
    output = Path('validation/evidence/reference-model')/(args.name+'.json')
    assert not runtime.exists() and not root.exists() and not output.exists()
    runtime.mkdir(); root.mkdir(); sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    app = Path(args.app).resolve(); library = (app.parent/'lib/libfour_phase_fracture-opt.so.0').resolve()
    digest = sha(library); paths = [Path(__file__), app, library]
    data = reference_data(); data.G = np.array([1., 0.]); data.K = np.array([2.5, 0.])
    data.Ks = np.array([25., 1.]); data.Gc[:] = 0.
    data.fluid_bulk = np.array([1e5/1.2e9, 2.2e9/1.2e9])
    H = np.array([[2e-5, 3e-5, 0.], [-1e-5, 4e-5, 0.], [0., 0., 0.]])
    template = runtime/'template.i'
    one_solid_probe(template, data=data, F=np.eye(3)+H, d=.8, pw=.04, saturation=0.)
    original = template.read_text()
    for name in ['ux', 'uy']:
        before = '  ['+name+']\n    family = LAGRANGE\n'
        after = '  ['+name+']\n    family = HIERARCHIC\n'
        assert original.count(before) == 1
        original = original.replace(before, after)
    paths.append(template); records = []
    for height in [.0625, 1.9687170086601924e-5, 9.843585043078917e-6, 5.46e-6]:
        for translation in [0., 1e-4]:
            label = f'case{len(records):02d}'; deck = runtime/(label+'.i'); log = runtime/(label+'.log')
            text = original.replace('  nx = 1\n',
                f'  nx = 1\n  xmin = 3.5\n  xmax = 3.5625\n  ymin = 3\n  ymax = {3+height:.17g}\n')
            text = text.replace('    type = ADReferenceDamageEnergy\n',
                                '    type = ADReferenceDamageEnergy\n    beta_s = 0.04\n')
            text = text.replace('    order = FIFTH\n', '    order = SEVENTH\n')
            for i, name in enumerate(['ux', 'uy']):
                value = translation*(1 if i == 0 else -1)
                expression = (f'{value:.17g}+({H[i,0]:.17g})*(x-3.5)'
                              f'+({H[i,1]:.17g})*(y-3)')
                pattern = rf'(  \[{name}_function\]\n    type = ParsedFunction\n    expression = ).*'
                text, n = re.subn(pattern, lambda m: m[1]+"'"+expression+"'", text); assert n == 1
            variables, kernels, postprocessors = [], [], []
            for qp in range(16):
                for axis in range(2):
                    name = f'water_gradient_q{qp}_c{axis}'
                    variables.append(f'  [{name}]\n    family = MONOMIAL\n    order = CONSTANT\n  []\n')
                    kernels.append(f'  [{name}]\n    type = ADMaterialRealVectorValueAux\n'
                        f'    variable = {name}\n    property = fracture_water_fraction_gradient\n'
                        f'    component = {axis}\n    selected_qp = {qp}\n    execute_on = INITIAL\n  []\n')
                    postprocessors.append(f'  [{name}]\n    type = ElementAverageValue\n'
                        f'    variable = {name}\n    execute_on = INITIAL\n  []\n')
            text = text.replace('[AuxVariables]\n', '[AuxVariables]\n'+''.join(variables))
            text = text.replace('[AuxKernels]\n', '[AuxKernels]\n'+''.join(kernels))
            text = text.replace('[Postprocessors]\n', '[Postprocessors]\n'+''.join(postprocessors))
            deck.write_text(text); base = root/label; observed = None
            with log.open('x') as stream:
                child = subprocess.Popen([str(app), '--n-threads=1', '-i', str(deck), 'Outputs/file_base='+str(base)],
                    stdout=stream, stderr=subprocess.STDOUT,
                    env=dict(os.environ, LD_PRELOAD=str(library), OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1'))
                while child.poll() is None:
                    try:
                        proc = Path('/proc', str(child.pid))
                        loaded = {v.split()[-1] for v in (proc/'maps').read_text().splitlines()
                                  if 'libfour_phase_fracture-opt.so' in v}
                        if loaded and observed is None:
                            observed = dict(pid=child.pid,
                                birth_ticks=int((proc/'stat').read_text().rsplit(')', 1)[1].split()[19]),
                                libraries={p: sha(p) for p in loaded})
                    except FileNotFoundError: pass
                    time.sleep(.005)
            assert child.returncode == 0 and observed and set(observed['libraries'].values()) == {digest}, log
            values = list(csv.DictReader(base.with_suffix('.csv').open()))[-1]
            pointwise = [[float(values[f'water_gradient_q{qp}_c{axis}']) for axis in range(2)] for qp in range(16)]
            records.append(dict(reference_height=height, displacement_translation=translation,
                maximum_pointwise_fraction_gradient=float(np.max(np.abs(pointwise))),
                element_average_fraction_gradient=[float(values['water_gradient_'+str(i)]) for i in range(2)],
                pointwise_components=pointwise, observed_process=observed))
            paths += [deck, log, base.with_suffix('.csv')]
            (runtime/'progress.json').write_text(json.dumps(records, indent=2)+'\n')
    assert max(r['maximum_pointwise_fraction_gradient'] for r in records if r['reference_height'] == .0625) < 1e-10
    assert sha(library) == digest
    paths += [Path(__file__).with_name('measure_thin_cell_fraction_gradient.py')]
    paths += [Path(__file__).with_name(n) for n in ['generate_one_solid_probe.py', 'generate_material_probe.py', 'model.py']]
    result = dict(scope=__doc__, execution_passed=True, expected_exact_fraction_gradient=0.,
        records=records, beta_s_nondimensional=0.04, unit_pressure_Pa=1.2e9, unit_length_m=.001, quadrature_order='SEVENTH', quadrature_points_per_cell=16,
        gradient_units='inverse nondimensional reference length',
        sampled_before_element_averaging=True, displacement_family='HIERARCHIC', displacement_order='SECOND',
        material_and_pressure_damage_saturation_spaces_unchanged=True, coupled_solver_failure_cause_established=False,
        nonlinear_or_work_tolerances_changed=False, physical_opening_resolution_verified=False,
        bindings={str(p): sha(p) for p in paths})
    output.write_text(json.dumps(result, indent=2)+'\n'); print(output, flush=True)


if __name__ == '__main__': main()
