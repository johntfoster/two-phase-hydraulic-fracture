"""Source-style aperture geometry with Q2 vertices and complete Q2 solid energy."""
from pathlib import Path
import argparse, csv, hashlib, json, os, re, subprocess
import numpy as np
from model import Data, evaluate
from input_file import block, section


def expected_map(F, warp, angle):
    R = np.array([[np.cos(angle), -np.sin(angle)], [np.sin(angle), np.cos(angle)]])
    X = np.array([[0., 0.], [1., 0.], [1., 1.], [0., 1.]])
    current = X@F.T
    current[:, 1] += warp*X[:, 0]*X[:, 1]
    current = current@R.T
    area = .5*abs(sum(np.linalg.det(np.array([current[i], current[(i+1)%4]])) for i in range(4)))
    cross = lambda a, b: float(a[0]*b[1]-a[1]*b[0])
    right, top, bottom, left = current[2]-current[3], current[2]-current[1], current[1]-current[0], current[3]-current[0]
    corners = [cross(bottom, left), cross(bottom, top), cross(right, top), cross(right, left)]
    return .7*area+.3*max(corners), R


def generate(path, order=2, bubble=0., warp=.03, angle=0., vertex=True):
    F = np.array([[1.01, .02], [.01, 1.04]])
    stretch, R = expected_map(F, warp, angle)
    linear = R@F-np.eye(2)
    functions = {}
    for i, v in enumerate(('ux', 'uy')):
        expression = f'{linear[i,0]:.17g}*x+({linear[i,1]:.17g})*y+({R[i,1]*warp:.17g})*x*y+({R[i,1]*bubble:.17g})*16*x*(1-x)*y*(1-y)'
        functions[v] = {'type': 'ParsedFunction', 'expression': "'"+expression+"'"}
    variables = {v: {'order': 'SECOND' if order == 2 else 'FIRST'} for v in ('ux', 'uy')}
    variables.update({'d': {'initial_condition': .3}, 'pw': {}, 'sg': {}})
    data = Data(G=np.array([.375, 0]), K=np.array([.625, 0]), Ks=np.array([2., 1.]),
                phi0=np.array([.8, 0]), rho0=np.ones(4), fluid_bulk=np.zeros(2),
                Gc=np.zeros(2), shape=np.array([1.01, 1.01]), capillary_offset=0, capillary_curvature=0)
    material = {'type': 'ADReferenceDamageEnergy', 'displacements': "'ux uy'", 'damage': 'd', 'pressure_w': 'pw',
                'G': "'.375 0'", 'K': "'.625 0'", 'K_s': "'2 1'", 'reference_fraction': "'.8 0'",
                'reference_density': "'1 1 1 1'", 'fluid_bulk': "'0 0'", 'toughness': "'0 0'", 'length': "'.6 .8'", 'degradation_shape': "'1.01 1.01'"}
    text = '[Mesh]\n  type = GeneratedMesh\n  dim = 2\n  elem_type = QUAD9\n[]\n[Problem]\n  solve = false\n[]\n'
    objects = [('AuxVariables', variables), ('Functions', functions),
               ('ICs', {v: {'type': 'FunctionIC', 'variable': v, 'function': v} for v in ('ux', 'uy')}),
               ('Materials', {'solid': material, 'aperture': {'type': 'ADQ1ApparentViscosityStretch', 'displacement_x': 'ux', 'displacement_y': 'uy', 'use_vertex_reconstruction': str(vertex).lower()}}),
               ('Postprocessors', {name: {'type': 'ADElementAverageMaterialProperty', 'mat_prop': prop, 'execute_on': "'INITIAL TIMESTEP_END'"} for name, prop in [('stretch', 'fracture_apparent_viscosity_stretch'), ('energy', 'fracture_reference_energy')]})]
    for title, entries in objects:
        text += section(title, [block(k, v) for k, v in entries.items()])
    text += '[Executioner]\n  type = Steady\n  [Quadrature]\n    order = FIFTH\n  []\n[]\n[Outputs]\n  csv = true\n[]\n'
    path.write_text(text)
    points, weights = np.polynomial.legendre.leggauss(3)
    energy = 0.
    for u, wu in zip((points+1)/2, weights/2):
        for v, wv in zip((points+1)/2, weights/2):
            gradient = F.copy()
            gradient[1] += [warp*v+bubble*16*(1-2*u)*v*(1-v), warp*u+bubble*16*u*(1-u)*(1-2*v)]
            actual = np.eye(3)
            actual[:2, :2] = R@gradient
            energy += wu*wv*evaluate(actual, .3, np.zeros(3), 0., 0., data)['energy']
    return stretch, energy


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--app', default='.agent-runtime/corner-aperture-cohort/moose_app/four_phase_fracture-opt')
    args = parser.parse_args()
    runtime, output = Path('.agent-runtime/reference-model/corner-aperture'), Path('build/reference-model/corner-aperture')
    runtime.mkdir(parents=True, exist_ok=True)
    output.mkdir(parents=True, exist_ok=True)
    app = Path(args.app).resolve()
    library = app.parent/'lib/libfour_phase_fracture-opt.so.0'
    before = hashlib.sha256(library.read_bytes()).hexdigest()
    env = dict(os.environ, LD_PRELOAD=str(library))
    cases = [('q1-default', dict(order=1, vertex=False)), ('q2-vertices', {}),
             ('q2-interior-bubble', dict(bubble=.003)), ('q2-rotated', dict(angle=.6)),
             ('q2-affine', dict(warp=0.)), ('q2-explicit-option-required', dict(vertex=False))]
    records = []
    for name, options in cases:
        path, base = runtime/(name+'.i'), output/name
        stretch, energy = generate(path, **options)
        with (runtime/(name+'.log')).open('w') as log:
            result = subprocess.run([str(app), '--n-threads=1', '-i', str(path), 'Outputs/file_base='+str(base)], env=env, stdout=log, stderr=subprocess.STDOUT)
        if name == 'q2-explicit-option-required':
            assert result.returncode != 0 and 'explicit Q2 vertex reconstruction' in (runtime/(name+'.log')).read_text()
            records.append(dict(case=name, expected_rejection=True, input_sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
            continue
        assert result.returncode == 0, runtime/(name+'.log')
        row = list(csv.DictReader(base.with_suffix('.csv').open()))[-1]
        errors = dict(stretch=abs(float(row['stretch'])-stretch), energy=abs(float(row['energy'])-energy))
        assert errors['stretch'] < 1e-12 and errors['energy'] < 3e-10, (name, errors)
        records.append(dict(case=name, aperture_stretch=float(row['stretch']), physical_energy=float(row['energy']), defects=errors, input_sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
    lookup = {r['case']: r for r in records}
    assert abs(lookup['q2-vertices']['aperture_stretch']-lookup['q2-interior-bubble']['aperture_stretch']) < 1e-12
    assert abs(lookup['q2-vertices']['physical_energy']-lookup['q2-interior-bubble']['physical_energy']) > 1e-7
    # Use the already verified legacy coupled template, preserving its finite
    # material and EG operators. A bilinear initial distortion separates the
    # corner maxima, avoiding the estimator's nonsmooth max ties in this check.
    template = Path('.agent-runtime/reference-model/fracture-eg-legacy-smooth-jacobian.i')
    text = template.read_text().replace("'-.003*x+.02*y'", "'-.003*x+.02*y+.001*x*y'")
    replacement = block('corner_aperture', {'type': 'ADQ1ApparentViscosityStretch', 'displacement_x': 'ux', 'displacement_y': 'uy', 'use_vertex_reconstruction': 'true'})
    text = text.replace('[Materials]\n', '[Materials]\n'+replacement+'\n')
    text, count = re.subn(r'(    minimum_open_stretch = [^\n]+\n)',
                         r'\1    apparent_viscosity_stretch = fracture_apparent_viscosity_stretch\n', text)
    assert count == 1
    path, base = runtime/'coupled-jacobian.i', output/'coupled-jacobian'
    path.write_text(text)
    with (runtime/'coupled-jacobian.log').open('w') as log:
        subprocess.run([str(app), '--n-threads=1', '-i', str(path), 'Outputs/file_base='+str(base)], env=env, stdout=log, stderr=subprocess.STDOUT, check=True)
    defects = [float(v) for v in re.findall(r'\|\|J - Jfd\|\|_F/\|\|J\|\|_F\s*=\s*([0-9.eE+-]+)', (runtime/'coupled-jacobian.log').read_text())]
    assert defects and max(defects) < 2e-6, defects
    assert before == hashlib.sha256(library.read_bytes()).hexdigest()
    receipt = dict(scope='Published Q1 corner aperture estimate with explicit Q2 vertex reconstruction; full finite Q2 energy and coupled EG transport derivatives; no figure agreement claim',
                   cases=records, coupled_Jacobian_defects=defects, library_sha256=before,
                   template_input_sha256=hashlib.sha256(template.read_bytes()).hexdigest(),
                   coupled_input_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                   driver_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    Path('validation/evidence/reference-model/corner-aperture.json').write_text(json.dumps(receipt, indent=2)+'\n')
    print('Passed corner aperture geometry, complete Q2 energy and coupled Jacobian', defects)


if __name__ == '__main__':
    main()
