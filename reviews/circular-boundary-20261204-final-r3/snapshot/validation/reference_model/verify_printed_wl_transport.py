"""Compiled printed-stress benchmark: independent rate Hessian, Piola and heating."""
from pathlib import Path
import csv
import hashlib
import json
import os
import re
import subprocess

import numpy as np
from input_file import block, section
from verify_legacy_eg_transport import generate, apparent


def rate_hessian(inverse, h, drag, shear):
    def rate(q):
        value = drag * (q @ q) / 2
        for e in np.eye(3)[:2]:
            gradient = np.outer(q, inverse.T @ e / h)
            symmetric = (gradient + gradient.T) / 2
            dev = symmetric - np.eye(3) * np.trace(symmetric) / 3
            value += shear * (np.sum(dev * dev) + np.trace(gradient)**2 / 6)
        return value
    eye = np.eye(3)
    return np.array([[(rate(eye[i]+eye[j])-rate(eye[i]-eye[j]))/2
                      for j in range(3)] for i in range(3)])


def main():
    runtime = Path('.agent-runtime/reference-model/printed-wl-transport')
    output = Path('build/reference-model/printed-wl-transport')
    runtime.mkdir(parents=True, exist_ok=True)
    output.mkdir(parents=True, exist_ok=True)
    library = Path('moose_app/lib/libfour_phase_fracture-opt.so.0').resolve()
    library_hash = hashlib.sha256(library.read_bytes()).hexdigest()
    records = []
    cases = [('cutoff', 1.01, False, .35, .25, False),
             ('smooth', 1.03, True, .35, .25, False),
             ('open', 1.02, True, 1., .25, False),
             ('dilute', 1.02, True, 1., 1e-6, False),
             ('rotated', 1.02, True, .35, .25, True),
             ('darcy', 1.02, True, 0., .25, False)]
    for name, stretch, smooth, damage, fraction, rotate in cases:
        path = runtime / (name+'.i')
        old = generate(path, stretch, smooth, damage, fraction, rotate)
        text = path.read_text().replace('    brinkman_shear = wilson_landis_flux_gradient',
            '    brinkman_shear = wilson_landis_flux_gradient\n    wilson_landis_trace_form = printed_one_third')
        text = text.replace('    type = ReferenceEGLegacyFluxTransport',
            '    type = ReferenceEGLegacyFluxTransport\n    bulk_coefficient = fracture_flow_bulk_coefficient_g')
        text = re.sub(r'(  \[q[01]\]\n)    initial_condition = [^\n]+\n', r'\1', text)
        # Affine fields exercise nonzero dilation and shear; Q1 interpolates them exactly.
        text += section('Functions', [block('qfun0', {'type':'ParsedFunction', 'expression':"'.13+.17*x-.09*y'"}),
                                      block('qfun1', {'type':'ParsedFunction', 'expression':"'-.04+.11*x+.07*y'"})])
        text += section('ICs', [block('qinit'+str(i), {'type':'FunctionIC','variable':'q'+str(i), 'function':'qfun'+str(i)}) for i in range(2)])
        aux = {}; kernels = {}; post = {}
        for i in range(3):
            for j in range(3):
                field = f'piola{i}{j}'
                aux[field] = {'family':'MONOMIAL','order':'CONSTANT'}
                kernels[field] = {'type':'ADMaterialRankTwoTensorAux','variable':field,
                    'property':'fracture_viscous_piola_g','i':i,'j':j,'execute_on':'INITIAL'}
                post[field] = {'type':'ElementAverageValue','variable':field,'execute_on':'INITIAL'}
        for field, prop in [('heat','fracture_viscous_dissipation_g'), ('bulk','fracture_flow_bulk_coefficient_g')]:
            post[field] = {'type':'ADElementAverageMaterialProperty','mat_prop':prop,'execute_on':'INITIAL'}
        for title, objects in [('AuxVariables',aux),('AuxKernels',kernels),('Postprocessors',post)]:
            text += section(title, [block(n,p) for n,p in objects.items()])
        path.write_text(text)
        log = runtime / (name+'.log'); base = output / name
        with log.open('w') as stream:
            subprocess.run([str(Path('moose_app/four_phase_fracture-opt').resolve()), '--n-threads=1',
                '-i',str(path),'Outputs/file_base='+str(base)], env=dict(os.environ,LD_PRELOAD=str(library)),
                stdout=stream,stderr=subprocess.STDOUT,check=True)
        with base.with_suffix('.csv').open() as stream:
            row = {k:float(v) for k,v in list(csv.DictReader(stream))[-1].items()}
        F = np.diag([stretch,1.,1.])
        if rotate:
            a=.45; R=np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]])
            F=R@F
        inverse=np.linalg.inv(F); J=np.linalg.det(F)
        shear=apparent(.2,stretch,1.02,smooth)*damage**2
        gradient=np.array([[.17,-.09,0],[.11,.07,0],[0,0,0]])@inverse
        symmetric=(gradient+gradient.T)/2
        stress=shear*(gradient+gradient.T-np.eye(3)*np.trace(gradient)/3)
        piola=J*fraction*stress@inverse.T
        heat=np.sum(stress*symmetric)
        D=rate_hessian(inverse,.7,old['drag'],shear)
        M=J*.8*inverse@np.linalg.solve(D,inverse.T)
        expected={'resistance':D,'mobility':M,'piola':piola}
        defects={}
        for prop,value in expected.items():
            measured=np.array([[row[f'{prop}{i}{j}'] for j in range(3)] for i in range(3)])
            np.testing.assert_allclose(measured,value,rtol=3e-11,atol=1e-10)
            defects[prop]=float(np.linalg.norm(measured-value)/max(1,np.linalg.norm(value)))
        np.testing.assert_allclose(row['heat'],heat,rtol=3e-11,atol=1e-10)
        np.testing.assert_allclose(row['bulk'],shear/3,rtol=3e-12,atol=1e-12)
        records.append({'case':name,'tensor_scaled_defects':defects,'heating':row['heat'],
            'heating_absolute_defect':abs(row['heat']-heat),'bulk':row['bulk'],
            'input_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
            'log_sha256':hashlib.sha256(log.read_bytes()).hexdigest()})
        print(records[-1],flush=True)
    assert library_hash==hashlib.sha256(library.read_bytes()).hexdigest()
    evidence={'scope':'Printed-source trace benchmark only; independent finite-deformation stress, heating and quadratic-rate EG resistance. Active intrinsic closure unchanged.',
        'cases':records,'library_sha256':library_hash,'driver_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    Path('validation/evidence/reference-model/printed-wl-transport.json').write_text(json.dumps(evidence,indent=2)+'\n')


if __name__=='__main__':
    main()
