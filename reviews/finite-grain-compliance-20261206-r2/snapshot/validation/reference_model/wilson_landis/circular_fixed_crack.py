"""Finite-material fixed-crack checks with a circular elastic exterior.

Uniform pressure and a fixed diffuse crack isolate mechanical boundary,
modal and mesh sensitivity. This is not damage growth or a fluid-mass solve.
Exterior data are explicit verification choices, not inferred source data.
"""
from pathlib import Path
import argparse
import hashlib
import json
import os
import re
import subprocess
import time
import numpy as np
from rectangular_circular_mesh import quarter_disk
from verify_loaded_finite_patch import generate as patch_generate
from verify_circular_finite_solid import material
from exterior_phase_properties import from_reference_data
from input_file import block


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def data():
    result = material(False)
    result.fluid_bulk = np.zeros(2)
    result.Gc = np.array([.9375e-6/.9, 0.])
    result.ell = np.full(2, 2.)
    return result


def generate(deck, mesh, a, pressure, radius, modes, loading):
    constitutive = data()
    coefficients = from_reference_data(constitutive)
    patch_generate(deck, mesh, constitutive, 0., pressure, coefficients)
    text = deck.read_text()
    orders = {2:'FIFTH', 4:'NINTH', 8:'SEVENTEENTH'}
    text = text.replace('    order = NINTH\n', '    order = '+orders[modes]+'\n', 1)
    text = text.replace('    radius = 16\n', f'    radius = {radius}\n')
    text = text.replace('    modes = 4\n', f'    modes = {modes}\n')
    text = text.replace('    remote_pressure = remote_p\n',
                        '    remote_pressure = remote_p\n'
                        '    remote_total_stress_xx = remote_stress\n'
                        '    remote_total_stress_yy = remote_stress\n')
    stress = 0. if loading == 'zero-total-stress' else -coefficients['B']*pressure
    functions = block('remote_stress', dict(type='ConstantFunction', value=stress))
    functions += block('crack_profile', dict(type='ParsedFunction',
                       expression=f"'exp(-sqrt(max(x-{a},0)^2+y*y)/2)'"))
    text = text.replace('[Functions]\n', '[Functions]\n'+functions+'\n')
    text = re.sub(r'(?m)(  \[d\]\n)    initial_condition = 0\n', r'\1', text)
    text += '[ICs]\n'+block('fixed_crack',dict(type='FunctionIC',variable='d',function='crack_profile'))+'\n[]\n'
    post = block('opening_probe',dict(type='PointValue',variable='uy',point="'0 2 0'"))
    post += block('tip_displacement',dict(type='PointValue',variable='uy',point=f"'{a} 0 0'"))
    if modes == 8:
        post += '\n'.join(block('modal_'+str(i),dict(type='ScalarVariable',variable='amplitudes',component=i)) for i in range(9,17))
    text = text.replace('[Postprocessors]\n','[Postprocessors]\n'+post+'\n')
    if modes == 2:
        for i in range(5,9):
            text = re.sub(r'  \[modal_'+str(i)+r'\]\n.*?  \[\]\n', '',text,flags=re.S)
    assert f'    modes = {modes}\n' in text
    assert f'    radius = {radius}\n' in text
    assert '    initial_condition = 0\n' not in text[text.index('  [d]\n'):text.index('  [pw]\n')]
    deck.write_text(text)
    return coefficients, stress


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--name',required=True)
    p.add_argument('--half-length',type=float,default=5.)
    p.add_argument('--spacing',type=float,default=.5)
    p.add_argument('--radius',type=float,default=30.)
    p.add_argument('--modes',type=int,choices=[2,4,8],default=4)
    p.add_argument('--pressure',type=float,default=.0001)
    p.add_argument('--loading',choices=['zero-total-stress','zero-far-strain'],default='zero-total-stress')
    p.add_argument('--app',default='.agent-runtime/loaded-exterior-cohort-r1/moose_app/four_phase_fracture-opt')
    args = p.parse_args()
    runtime = Path('.agent-runtime/reference-model/wilson-landis')/args.name
    output = Path('build/reference-model/wilson-landis')/args.name
    receipt = Path('validation/evidence/reference-model')/(args.name+'.json')
    assert not runtime.exists() and not output.with_suffix('.e').exists() and not receipt.exists()
    width, height = args.half_length+4., 4.
    assert args.spacing > 0 and args.half_length > 0
    nx, ny = round(width/args.spacing), round(height/args.spacing)
    assert abs(nx*args.spacing-width)<1e-12 and abs(ny*args.spacing-height)<1e-12
    runtime.mkdir(parents=True)
    mesh, deck = runtime/'disk.msh', runtime/'solid.i'
    points,cells,boundary = quarter_disk(mesh,width,height,args.radius,nx,ny,24)
    coefficients, stress = generate(deck,mesh,args.half_length,args.pressure,args.radius,args.modes,args.loading)
    app = Path(args.app).resolve()
    library = (app.parent/'lib/libfour_phase_fracture-opt.so.0').resolve()
    before = sha(library)
    command = [str(app),'--n-threads=1','-i',str(deck),'Outputs/file_base='+str(output)]
    env = dict(os.environ,LD_PRELOAD=str(library),OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1')
    log = runtime/'solid.log'
    observed = {}
    with log.open('w') as stream:
        child = subprocess.Popen(command,env=env,stdout=stream,stderr=subprocess.STDOUT)
        while child.poll() is None:
            proc = Path('/proc')/str(child.pid)
            try:
                paths = {str(Path(line.split()[-1]).resolve()) for line in (proc/'maps').read_text().splitlines() if 'libfour_phase_fracture-opt.so' in line}
                if paths:
                    observed = dict(pid=child.pid,birth=(proc/'stat').read_text().split(') ',1)[1].split()[19],libraries={path:sha(path) for path in paths})
            except (FileNotFoundError,ProcessLookupError):
                pass
            time.sleep(.05)
    assert sha(library) == before
    paths = [Path(__file__),mesh,deck,log]
    paths += [Path(__file__).with_name(n) for n in ['rectangular_circular_mesh.py','verify_loaded_finite_patch.py','verify_circular_finite_solid.py','exterior_phase_properties.py']]
    paths += [Path(__file__).parents[1]/n for n in ['model.py','input_file.py']]
    paths += [output.with_suffix(suffix) for suffix in ['.e','.csv'] if output.with_suffix(suffix).exists()]
    receipt.write_text(json.dumps(dict(scope=__doc__,parameters=vars(args),cells=len(cells),nodes=len(points),
        reference_coefficients=coefficients,remote_total_stress=stress,exit_code=child.returncode,
        command=command,library_sha256=before,observed_process=observed,
        authority=['eq:ct-constituent-energy','eq:active-exterior-loaded-functional','eq:active-exterior-circle-measure'],
        boundaries='Circular intact drained exterior with explicit uniform pressure and diagonal total stress; quarter-symmetry displacement constraints.',
        limitations=['Fixed damage; no phase mass solve or propagation.','B0=.45 and solid fraction.9 are verification data, not claimed Figure5 source values.','Exterior is linear and the interior retains the sole finite constituent law.'],
        bindings={str(path):sha(path) for path in paths}),indent=2)+'\n')
    assert child.returncode == 0 and observed and set(observed['libraries'].values()) == {before}, (receipt,child.returncode)
    print(receipt,flush=True)


if __name__ == '__main__':
    main()
