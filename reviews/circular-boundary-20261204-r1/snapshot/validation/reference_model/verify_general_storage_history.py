"""Independent 3D two-solid/two-fluid material history with all storage factors changing."""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import os
import re
import subprocess
from dataclasses import replace

import numpy as np

from generate_material_probe import generate
from model import Data, evaluate


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--app', default='moose_app/four_phase_fracture-opt')
    parser.add_argument('--evidence-name', default='stable-storage-general-history')
    args = parser.parse_args()
    folder = Path('.agent-runtime')/args.evidence_name
    folder.mkdir(exist_ok=False)
    path, base = folder/'history.i', folder/'history'
    data = Data(mass=np.array([.55, .8]))
    F0 = np.array([[1.08, .04, -.02], [-.02, .98, .03], [.01, -.02, 1.04]])
    q = np.array([.08, -.04, .02])
    pgrad, sgrad = np.array([.03, .01, -.02]), np.array([.01, -.015, .005])
    generate(path, F=F0, q=q, pw_gradient=pgrad, saturation_gradient=sgrad, data=data)
    text = path.read_text()
    for name in ['ux', 'uy', 'uz', 'damage', 'pw', 'sg']:
        pattern = r'(\['+name+r'_function\]\n.*?expression = \x27)(.*?)(\x27)'

        def change(match):
            expr = '('+match[2]+')'
            if name in ['ux', 'uy', 'uz']:
                expr = '(1+t)*'+expr
            elif name == 'damage':
                expr += '+.05*t+.2*t*('+expr+'-.35)'
            elif name == 'pw':
                expr += '+.2*t+.1*t*('+expr+'-.3)'
            else:
                expr += '+.03*t-.1*t*('+expr+'-.25)'
            return match[1]+expr+match[3]

        text, count = re.subn(pattern, change, text, flags=re.S)
        assert count == 1
    functions = []
    for name, expr in [('mass_A', '.55+.04*t'), ('mass_B', '.8-.02*t')]:
        functions += [f'  [{name}_function]', '    type = ParsedFunction',
                      f"    expression = '{expr}'", '  []']
    text = text.replace('[Functions]\n', '[Functions]\n'+'\n'.join(functions)+'\n')
    kernels = []
    for name in ['ux', 'uy', 'uz', 'damage', 'pw', 'sg', 'mass_A', 'mass_B']:
        kernels += [f'  [{name}_history]', '    type = FunctionAux', f'    variable = {name}',
                    f'    function = {name}_function', "    execute_on = 'INITIAL TIMESTEP_BEGIN'", '  []']
    text = text.replace('[AuxKernels]\n', '[AuxKernels]\n'+'\n'.join(kernels)+'\n')
    posts = []
    for phase in ['gas', 'water']:
        prop = 'fracture_'+phase+'_mass_rate'
        posts += [f'  [{prop}]', '    type = ADElementAverageMaterialProperty',
                  f'    mat_prop = {prop}', "    execute_on = 'INITIAL TIMESTEP_END'", '  []']
    text = text.replace('[Postprocessors]\n', '[Postprocessors]\n'+'\n'.join(posts)+'\n')
    text = text.replace('  type = Steady', '  type = Transient\n  scheme = implicit-euler\n  dt = .1\n  end_time = .3')
    text = text.replace('  csv = true', '  [csv]\n    type = CSV\n    precision = 17\n  []')
    path.write_text(text)
    app = Path(args.app).resolve()
    library = app.parent/'lib/libfour_phase_fracture-opt.so.0'
    before = digest(library)
    log = folder/'history.log'
    with log.open('w') as out:
        subprocess.run([str(app), '--n-threads=1', '-i', str(path), 'Outputs/file_base='+str(base)],
            stdout=out, stderr=subprocess.STDOUT, check=True,
            env=dict(os.environ, LD_PRELOAD=str(library), OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1'))
    rows = list(csv.DictReader(base.with_suffix('.csv').open()))
    nodes, weights = np.polynomial.legendre.leggauss(3)
    nodes, weights = (nodes+1)/2, weights/2
    previous, previous_time, records = None, None, []
    for row in rows:
        t = float(row['time'])
        current = np.zeros(2)
        selected = replace(data, mass=np.array([.55+.04*t, .8-.02*t]))
        for i, x in enumerate(nodes):
            for j, y in enumerate(nodes):
                for k, z in enumerate(nodes):
                    point = np.array([x, y, z])
                    result = evaluate(np.eye(3)+(1+t)*(F0-np.eye(3)),
                        .35+.05*t+(1+.2*t)*q@point, (1+.2*t)*q,
                        .3+.2*t+(1+.1*t)*pgrad@point,
                        .25+.03*t+(1-.1*t)*sgrad@point, selected)
                    current += weights[i]*weights[j]*weights[k]*result['masses']
        defects = {}
        for f, phase in enumerate(['gas', 'water']):
            defects[phase+'_mass'] = abs(float(row['fracture_'+phase+'_reference_mass'])-current[f])
            if previous is not None:
                exact = (current[f]-previous[f])/(t-previous_time)
                defects[phase+'_rate'] = abs(float(row['fracture_'+phase+'_mass_rate'])-exact)
        assert max(defects.values()) < 5e-11, (t, defects)
        records.append(dict(time=t, absolute_defects=defects))
        previous, previous_time = current, t
    assert len(records) == 4 and digest(library) == before
    target = Path('validation/evidence/reference-model')/(args.evidence_name+'.json')
    assert not target.exists()
    target.write_text(json.dumps(dict(scope='Prescribed 3D material history: non-diagonal deformation, '
        'damage and spatial gradient, capillary pressure, both compressible fluids, saturation and '
        'both reference solid masses change. Independent bracketed mineral roots and full mass '
        'differences at 27 quadrature points; not a PDE balance or tiny-increment test.',
        passed=True, cases=records, library_sha256=before,
        sha256={str(p): digest(p) for p in [path, log, base.with_suffix('.csv'), Path(__file__),
            Path('validation/reference_model/model.py'), Path('moose_app/src/materials/ADReferenceDamageEnergy.C'),
            Path('moose_app/include/materials/ADReferenceDamageEnergy.h')]}), indent=2)+'\n')
    print('Maximum history defect:', max(max(r['absolute_defects'].values()) for r in records))


if __name__ == '__main__':
    main()
