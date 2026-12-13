"""Prepare scaled finite-material cracks for the controlled small-opening limit.

The sole finite material determines both equilibrium displacement and damage.
The exponential profile is an initial solver guess, not a history bound.
This computes initial data before irreversible pressure loading begins.
"""
from pathlib import Path
import argparse
import json
import os
import re
import subprocess
import time
from circular_fixed_crack import generate, sha
from rectangular_circular_mesh import quarter_disk
from input_file import block
from pressure_case_data import constitutive_data


def make_deck(deck,mesh,a,radius,modes,opening_scale=1.):
    coefficients,stress = generate(deck,mesh,a,0.,radius,modes,'zero-total-stress')
    text = deck.read_text()
    assert text.count('  [d]\n  []') == 1
    text = text.replace('  [d]\n  []\n','')
    text = text.replace('[Variables]\n','[Variables]\n'+block('d',dict(order='FIRST'))+'\n')
    text = text.replace('[AuxVariables]\n','[AuxVariables]\n'+block('bounds_dummy',{})+'\n')
    text = text.replace('[Mesh]\n','[Mesh]\n'+block('starter_nodes',dict(type='BoundingBoxNodeSetGenerator',input='disk',
                        new_boundary='starter',bottom_left="'-1e-9 -1e-9 0'",top_right=f"'{a+1e-9} 1e-9 0'"))+'\n')
    text = text.replace('[Kernels]\n','[Kernels]\n'+block('phase_equilibrium',dict(type='ADFractureWeakBalance',variable='d',
                        local='fracture_damage_force',gradient='fracture_microstress'))+'\n')
    text = text.replace('[BCs]\n','[BCs]\n'+block('starter_phase',dict(type='DirichletBC',variable='d',boundary='starter',value=1))+'\n')
    text += '[Bounds]\n'+block('lower',dict(type='ConstantBounds',variable='bounds_dummy',bounded_variable='d',bound_type='lower',bound_value=0))+'\n'
    text += block('upper',dict(type='ConstantBounds',variable='bounds_dummy',bounded_variable='d',bound_type='upper',bound_value=1))+'\n[]\n'
    text = text.replace('[Postprocessors]\n','[Postprocessors]\n'+block('tip_phase',dict(type='PointValue',variable='d',point=f"'{a+.5} 0 0'"))+'\n')
    text = text.replace("petsc_options_iname = '-ksp_type", "petsc_options_iname = '-snes_type -ksp_type")
    text = text.replace("petsc_options_value = 'preonly", "petsc_options_value = 'vinewtonrsls preonly")
    text = text.replace('  nl_max_its = 16\n','  nl_max_its = 40\n')
    text = text.replace('[Outputs]\n','[Outputs]\n  checkpoint = true\n')
    baseline = constitutive_data(dict(parameters=dict(opening_scale=1.)))
    scaled = constitutive_data(dict(parameters=dict(opening_scale=opening_scale)))
    pattern = r"(?m)^    toughness = '([^']*)'$"
    matches = list(re.finditer(pattern,text));assert len(matches)==1
    original_values = [float(value) for value in matches[0].group(1).split()]
    assert original_values==baseline.Gc.tolist()
    if opening_scale!=1.:
        replacement = "    toughness = '"+' '.join(format(value,'.17g') for value in scaled.Gc)+"'"
        text,count = re.subn(pattern,lambda match:replacement,text);assert count==1
    deck.write_text(text)
    return coefficients


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--name',required=True)
    p.add_argument('--opening-scale',type=float,required=True)
    p.add_argument('--spacing',type=float,default=.5)
    p.add_argument('--radius',type=float,default=30.)
    p.add_argument('--half-length',type=float,default=5.)
    p.add_argument('--modes',type=int,choices=[2,4,8],default=4)
    p.add_argument('--app',default='.agent-runtime/loaded-exterior-cohort-r1/moose_app/four_phase_fracture-opt')
    args = p.parse_args()
    constitutive_data(dict(parameters=dict(opening_scale=args.opening_scale)))
    runtime = Path('.agent-runtime/reference-model/wilson-landis')/args.name
    output = Path('build/reference-model/wilson-landis')/args.name
    receipt = Path('validation/evidence/reference-model')/(args.name+'.json')
    assert not runtime.exists() and not receipt.exists() and not output.with_suffix('.e').exists()
    width,h = args.half_length+4.,args.spacing
    nx,ny = round(width/h),round(4/h)
    assert abs(nx*h-width)<1e-12 and abs(ny*h-4)<1e-12
    runtime.mkdir(parents=True)
    mesh,deck = runtime/'disk.msh',runtime/'solid.i'
    points,cells,boundary = quarter_disk(mesh,width,4.,args.radius,nx,ny,24)
    coefficients = make_deck(deck,mesh,args.half_length,args.radius,args.modes,args.opening_scale)
    app = Path(args.app).resolve();library = (app.parent/'lib/libfour_phase_fracture-opt.so.0').resolve()
    before = sha(library)
    command = [str(app),'--n-threads=1','-i',str(deck),'Outputs/file_base='+str(output)]
    env = dict(os.environ,LD_PRELOAD=str(library),OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1')
    log,observed = runtime/'solid.log',{}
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
    assert sha(library)==before
    paths = [Path(__file__),mesh,deck,log]
    paths += [Path(__file__).with_name(n) for n in ['pressure_case_data.py','prepare_circular_crack.py','circular_fixed_crack.py','rectangular_circular_mesh.py','verify_loaded_finite_patch.py','verify_circular_finite_solid.py','exterior_phase_properties.py']]
    paths += [Path(__file__).parents[1]/n for n in ['model.py','input_file.py']]
    paths += [output.with_suffix(s) for s in ['.e','.csv'] if output.with_suffix(s).exists()]
    checkpoint_files = list(output.parent.glob(output.name+'_cp/**/*'))
    paths += [path for path in checkpoint_files if path.is_file()]
    receipt.write_text(json.dumps(dict(scope=__doc__,parameters=dict(**vars(args),pressure=0.,loading='zero-total-stress'),exit_code=child.returncode,
        cells=len(cells),reference_coefficients=coefficients,pressure=0.,remote_total_stress=0.,
        initial_history='Constant0/1 bounds during preparation; irreversible history starts after this state.',
        authority=['eq:ct-native-wl-scaling','eq:ct-constituent-energy','eq:active-constituent-damage-force','eq:ct-damage','eq:active-exterior-loaded-functional'],
        command=command,library_sha256=before,observed_process=observed,
        checkpoint_files=[str(path) for path in checkpoint_files if path.is_file()],
        limitations=['Initial-state preparation only, not propagation or a source-figure match.'],
        bindings={str(path):sha(path) for path in paths}),indent=2)+'\n')
    assert child.returncode==0 and observed and set(observed['libraries'].values())=={before},(receipt,child.returncode)
    print(receipt,flush=True)


if __name__=='__main__':
    main()
