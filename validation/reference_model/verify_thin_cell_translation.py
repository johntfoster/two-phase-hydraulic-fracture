"""Measure rigid-translation sensitivity of the current material on thin Q2 cells.

All patches prescribe the same affine displacement gradient. Constant
displacement translations must leave deformation and stress unchanged in
exact arithmetic. Report observed floating-point variation, without assigning
a cause to a coupled solve or changing its scientific tolerances.
"""
from pathlib import Path
import argparse, csv, hashlib, json, os, re, subprocess, time
import numpy as np
from generate_one_solid_probe import one_solid_probe, reference_data


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--name', required=True)
    p.add_argument('--app', default='.agent-runtime/damaged-grain-compliance-cohort-r1/moose_app/four_phase_fracture-opt')
    a = p.parse_args()
    runtime = Path('.agent-runtime/reference-model')/a.name
    output = Path('build/reference-model')/a.name
    out = Path('validation/evidence/reference-model')/(a.name+'.json')
    assert not runtime.exists() and not output.exists() and not out.exists()
    runtime.mkdir(); output.mkdir()
    sha = lambda path: hashlib.sha256(Path(path).read_bytes()).hexdigest()
    app = Path(a.app).resolve(); lib = (app.parent/'lib/libfour_phase_fracture-opt.so.0').resolve()
    digest = sha(lib); paths = [Path(__file__), app, lib]
    data = reference_data(); data.G = np.array([1., 0.]); data.K = np.array([2.5, 0.])
    data.Ks = np.array([25., 1.]); data.Gc[:] = 0.
    data.fluid_bulk = np.array([1e5/1.2e9, 2.2e9/1.2e9])
    beta = 1/25.; width = .0625
    gradients = [np.zeros((3, 3)), np.array([[2e-5, 3e-5, 0.], [-1e-5, 4e-5, 0.], [0., 0., 0.]])]
    env = dict(os.environ, LD_PRELOAD=str(lib), OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1')
    records = []
    for index, gradient in enumerate(gradients):
        template = runtime/f'template{index}.i'
        one_solid_probe(template, data=data, F=np.eye(3)+gradient, d=.8,
                        pw=0., saturation=0.)
        original = template.read_text(); paths.append(template)
        for aspect in [1., 1e2, 1e4, 1e6, 1e7]:
            for origin in [(0., 0.), (3.5, 3.)]:
                for translation in [0., 1e-6, 1e-4]:
                    label = f'case{len(records):03d}'
                    deck = runtime/(label+'.i'); base = output/label; log = runtime/(label+'.log')
                    height = width/aspect
                    text = original.replace('  nx = 1\n',
                        f'  nx = 1\n  xmin = {origin[0]:.17g}\n  xmax = {origin[0]+width:.17g}\n'
                        f'  ymin = {origin[1]:.17g}\n  ymax = {origin[1]+height:.17g}\n')
                    text = text.replace('    type = ADReferenceDamageEnergy\n',
                                        f'    type = ADReferenceDamageEnergy\n    beta_s = {beta:.17g}\n')
                    for i, name in enumerate(['ux', 'uy']):
                        value = translation*(1 if i == 0 else -1)
                        expression = (f'{value:.17g}+({gradient[i,0]:.17g})*(x-({origin[0]:.17g}))'
                                      f'+({gradient[i,1]:.17g})*(y-({origin[1]:.17g}))')
                        pattern = rf'(  \[{name}_function\]\n    type = ParsedFunction\n    expression = ).*'
                        text, n = re.subn(pattern, lambda m: m[1]+"'"+expression+"'", text); assert n == 1
                    extra = ''
                    for prop in ['fracture_J', 'fracture_P00', 'fracture_P01', 'fracture_P10', 'fracture_P11']:
                        for extreme in ['min', 'max']:
                            extra += (f'  [{prop}_{extreme}]\n    type = ADElementExtremeMaterialProperty\n'
                                      f'    mat_prop = {prop}\n    value_type = {extreme}\n'
                                      '    execute_on = INITIAL\n  []\n')
                    text = text.replace('[Postprocessors]\n', '[Postprocessors]\n'+extra)
                    deck.write_text(text)
                    command = [str(app), '--n-threads=1', '-i', str(deck), 'Outputs/file_base='+str(base)]
                    observed = {}
                    with log.open('x') as stream:
                        child = subprocess.Popen(command, stdout=stream, stderr=subprocess.STDOUT, env=env)
                        while child.poll() is None:
                            try:
                                proc = Path('/proc', str(child.pid))
                                libraries = {line.split()[-1] for line in (proc/'maps').read_text().splitlines()
                                             if 'libfour_phase_fracture-opt.so.' in line}
                                if libraries and not observed:
                                    observed = dict(pid=child.pid,
                                        birth_ticks=int((proc/'stat').read_text().rsplit(')', 1)[1].split()[19]),
                                        libraries={path: sha(path) for path in libraries})
                            except (FileNotFoundError, ProcessLookupError):
                                pass
                            time.sleep(.003)
                    verified = bool(observed) and set(observed['libraries'].values()) == {digest}
                    row = dict(gradient_case=index, aspect_ratio=aspect, origin=origin,
                               displacement_translation=translation, exit_code=child.returncode,
                               library_verified=verified, observed_process=observed)
                    if child.returncode == 0:
                        csvpath = base.with_suffix('.csv')
                        values = list(csv.DictReader(csvpath.open()))[-1]
                        row['properties'] = {key: float(value) for key, value in values.items() if key != 'time'}
                        paths.append(csvpath)
                    paths += [deck, log]; records.append(row)
                    progress = dict(scope=__doc__, records=records, execution_only=True)
                    (runtime/'progress.json').write_text(json.dumps(progress, indent=2)+'\n')
                    assert child.returncode == 0 and verified, row
    comparisons = []
    for row in records:
        reference = next(v for v in records if v['gradient_case'] == row['gradient_case']
            and v['aspect_ratio'] == row['aspect_ratio'] and v['origin'] == row['origin']
            and v['displacement_translation'] == 0.)
        errors = {key: abs(value-reference['properties'][key]) for key, value in row['properties'].items()}
        comparisons.append(dict(gradient_case=row['gradient_case'], aspect_ratio=row['aspect_ratio'],
            origin=row['origin'], displacement_translation=row['displacement_translation'],
            maximum_J_extreme_translation_change=max(errors['fracture_J_'+v] for v in ['min', 'max']),
            maximum_Piola_extreme_translation_change=max(value for key, value in errors.items() if key.startswith('fracture_P'))))
    result = dict(scope=__doc__, execution_passed=True, completed_cases=len(records), records=records,
        comparisons=comparisons, beta_s=beta, library_sha256=digest, library_unchanged=sha(lib) == digest,
        coupled_failure_cause_established=False, scientific_tolerances_changed=False,
        bindings={str(path): sha(path) for path in paths})
    out.write_text(json.dumps(result, indent=2)+'\n'); print(out, flush=True)


if __name__ == '__main__':
    main()
