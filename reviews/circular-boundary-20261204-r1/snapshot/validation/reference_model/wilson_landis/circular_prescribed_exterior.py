"""Moving finite A/B gas/water disk driven by prescribed exterior fields.

The separate phase masses, pressure/saturation EG/EV and intrinsic fluid
momenta are solved with finite aggregate equilibrium. Exterior equivalent
pressure and diagonal total stress are prescribed; they are separate from
the unknown interior pore pressures. The relative normal flux is closed.
"""
from pathlib import Path
import argparse,hashlib,json,os,re,subprocess,sys,time
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from model import Data
from input_file import block
from circular_mesh import quarter_disk
from circular_moving_two_fluid import generate as original_generate, initial_pressure
from exterior_phase_properties import from_reference_data


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def generate(path,mesh,dt=.01,end=.03,amplitude=0.,incompressible=False,jacobian=False):
    original_generate(path,mesh,dt,end,amplitude,incompressible,jacobian)
    text=path.read_text();coeff=from_reference_data(Data(capillary_offset=0.,capillary_curvature=.1))
    start=text.index('  [exterior]\n');stop=text.index('  []',start);exterior=text[start:stop]
    exterior=re.sub(r'(?m)^    G = .*$',f"    G = {coeff['G']}",exterior)
    exterior=re.sub(r'(?m)^    K = .*$',f"    K = {coeff['K']}",exterior)
    exterior+=f"    biot_coefficient = {coeff['B']}\n    remote_pressure = far_pressure\n    remote_total_stress_xx = far_stress_xx\n    remote_total_stress_yy = far_stress_yy\n"
    text=text[:start]+exterior+text[stop:]
    functions='\n'.join(block(name,dict(type='ParsedFunction',expression=f"'{value}*t/{end}'")) for name,value in [('far_pressure',.001),('far_stress_xx',.0003),('far_stress_yy',-.0001)])
    text=text.replace('[Functions]\n','[Functions]\n'+functions+'\n')
    start=text.index('  [load]\n');stop=text.index('  []',start)
    direct=text[start:stop];direct=re.sub(r'(?m)^    expression = .*$',"    expression = '0'",direct)
    text=text[:start]+direct+text[stop:];path.write_text(text)


def main():
    parser = argparse.ArgumentParser(); parser.add_argument('--name', required=True)
    parser.add_argument('--cells', type=int, default=2); parser.add_argument('--dt', type=float, default=.01)
    parser.add_argument('--end', type=float, default=.03); parser.add_argument('--amplitude', type=float, default=0.)
    parser.add_argument('--incompressible', action='store_true'); parser.add_argument('--jacobian', action='store_true')
    parser.add_argument('--ranks', type=int, choices=[1, 2], default=1)
    parser.add_argument('--app', default='.agent-runtime/loaded-exterior-cohort-r1/moose_app/four_phase_fracture-opt')
    args = parser.parse_args()
    runtime = Path('.agent-runtime/reference-model/wilson-landis')/args.name
    output = Path('build/reference-model/wilson-landis')/args.name
    receipt = Path('validation/evidence/reference-model')/(args.name+'.json')
    assert not runtime.exists() and not output.with_suffix('.e').exists() and not receipt.exists()
    runtime.mkdir(parents=True); mesh, deck = runtime/'disk.msh', runtime/'flow.i'
    quarter_disk(mesh, cells=args.cells, radial_cells=2*args.cells)
    generate(deck, mesh, args.dt, args.end, args.amplitude, args.incompressible, args.jacobian)
    app = Path(args.app).resolve(); library = (app.parent/'lib/libfour_phase_fracture-opt.so.0').resolve()
    library_hash = sha(library); observed = {}; log_path = runtime/'flow.log'
    command = [str(app), '--n-threads=1', '-i', str(deck), 'Outputs/file_base='+str(output)]
    env = dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1')
    if args.ranks == 1: env['LD_PRELOAD'] = str(library)
    else:
        env.pop('LD_PRELOAD', None)
        command = ['mpiexec', '-n', str(args.ranks), 'env', 'LD_PRELOAD='+str(library), *command]
    with log_path.open('w') as log:
        child = subprocess.Popen(command, env=env, stdout=log, stderr=subprocess.STDOUT)
        while child.poll() is None:
            for proc in Path('/proc').glob('[0-9]*'):
                try:
                    argv = proc.joinpath('cmdline').read_bytes().decode().split('\0')
                    if argv[0] != str(app) or str(deck) not in argv: continue
                    s = proc.joinpath('stat').read_text().split(') ', 1)[1].split()
                    paths = {str(Path(l.split()[-1]).resolve()) for l in proc.joinpath('maps').read_text().splitlines() if 'libfour_phase_fracture-opt.so' in l}
                    if paths: observed[proc.name] = dict(birth=s[19], libraries={p: sha(p) for p in paths})
                except (FileNotFoundError, PermissionError, ProcessLookupError): pass
            time.sleep(.05)
    assert sha(library) == library_hash
    paths = [Path(__file__), Path(__file__).with_name('circular_mesh.py'), Path(__file__).parents[1]/'input_file.py', Path(__file__).parents[1]/'model.py', Path(__file__).with_name('circular_moving_two_fluid.py'), Path(__file__).with_name('exterior_phase_properties.py'), mesh, deck, log_path]
    for suffix in ['.e', '.csv']:
        if output.with_suffix(suffix).exists(): paths.append(output.with_suffix(suffix))
    record = dict(scope=__doc__, parameters=dict(**vars(args), damage=.35, exterior_coefficients=from_reference_data(Data(capillary_offset=0., capillary_curvature=.1)), remote_pressure_final=.001, remote_total_stress_xx_final=.0003, remote_total_stress_yy_final=-.0001, direct_follower_load=0., initial_pressure=initial_pressure(Data(capillary_offset=0., capillary_curvature=.1), .35)), exit_code=child.returncode, command=command,
        library_sha256=library_hash, observed_processes=observed, bindings={str(p): sha(p) for p in paths})
    receipt.write_text(json.dumps(record, indent=2)+'\n')
    assert child.returncode == 0 and len(observed) == args.ranks, (child.returncode, log_path, observed)
    print(receipt, flush=True)


if __name__ == '__main__':
    main()
