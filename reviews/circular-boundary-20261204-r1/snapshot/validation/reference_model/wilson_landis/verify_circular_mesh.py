"""Geometric and compiled finite-material gates for the staged circular mesh."""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import os
import re
import subprocess
import sys
import time

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from generate_material_probe import generate
from circular_mesh import quarter_disk, metrics


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--name', default='circular-mesh-material-r1')
    parser.add_argument('--app', default='.agent-runtime/active-property-cohort/moose_app/four_phase_fracture-opt')
    args = parser.parse_args()
    evidence = Path('validation/evidence/reference-model')/(args.name+'.json')
    runtime = Path('.agent-runtime/reference-model/wilson-landis')/args.name
    output = Path('build/reference-model/wilson-landis')/args.name
    assert not evidence.exists() and not runtime.exists() and not output.exists()
    runtime.mkdir(parents=True); output.mkdir(parents=True)
    app = Path(args.app).resolve()
    library = (app.parent/'lib/libfour_phase_fracture-opt.so.0').resolve()
    library_hash = sha(library)
    env = dict(os.environ, LD_PRELOAD=str(library), OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1')
    records = []
    previous_error = float('inf')
    for n in (4, 8, 16):
        mesh = runtime/f'n{n}.msh'
        points, quads, boundary = quarter_disk(mesh, cells=n, radial_cells=2*n)
        geometry = metrics(points, quads, boundary, radius=16.)
        assert geometry['relative_area_error'] < previous_error/8
        previous_error = geometry['relative_area_error']
        record = dict(n=n, mesh=str(mesh), mesh_sha256=sha(mesh), geometry=geometry)
        if n <= 8:
            deck = runtime/f'n{n}.i'
            reference = generate(deck, F=np.array([[1.02,.03,0.],[-.01,.99,0.],[0.,0.,1.]]))
            text, count = re.subn(r'^\[Mesh\]\n.*?^\[\]\n',
                lambda _: '[Mesh]\n  [disk]\n    type = FileMeshGenerator\n    file = '+str(mesh.resolve())+'\n  []\n[]\n',
                deck.read_text(), flags=re.M | re.S)
            assert count == 1
            text = text.replace('[Postprocessors]\n', "[Postprocessors]\n  [domain_volume]\n    type = VolumePostprocessor\n    execute_on = 'INITIAL TIMESTEP_END'\n  []\n")
            deck.write_text(text)
            base, log_path = output/f'n{n}', runtime/f'n{n}.log'
            command = [str(app), '--n-threads=1', '-i', str(deck), 'Outputs/file_base='+str(base)]
            observed = set()
            with log_path.open('w') as log:
                child = subprocess.Popen(command, env=env, stdout=log, stderr=subprocess.STDOUT)
                while child.poll() is None:
                    try: maps = Path(f'/proc/{child.pid}/maps').read_text()
                    except FileNotFoundError: maps = ''
                    for line in maps.splitlines():
                        if 'libfour_phase_fracture-opt.so' in line:
                            observed.add(str(Path(line.split()[-1]).resolve()))
                    time.sleep(.02)
            assert child.returncode == 0, log_path
            assert observed == {str(library)}, observed
            csv_path = Path(str(base)+'.csv')
            with csv_path.open() as f: row = list(csv.DictReader(f))[-1]
            defect = max(abs(float(row[k])-v)/max(1.,abs(v)) for k,v in reference.items())
            volume_defect = abs(float(row['domain_volume'])/geometry['quadrature_area']-1)
            assert defect < 2e-6, (n, defect)
            assert volume_defect < 2e-12, (n, volume_defect)
            record.update(input=str(deck), input_sha256=sha(deck), command=command, exit_code=child.returncode,
                          actual_libraries=sorted(observed), csv=str(csv_path), csv_sha256=sha(csv_path),
                          log=str(log_path), log_sha256=sha(log_path),
                          compiled_scalar_property_defect=defect, compiled_geometry_volume_defect=volume_defect)
        records.append(record)
        print(n, geometry['cells'], geometry['relative_area_error'], flush=True)
    assert sha(library) == library_hash
    evidence.write_text(json.dumps(dict(
        scope='Single conforming quarter-disk QUAD9 mesh and constant finite-deformation four-phase material probes. Geometry/read/implementation gate, not a coupled circular DtN or fracture result.',
        equations='Existing active constituent energy and fluid EOS; no new physics or MOOSE object.',
        app=str(app), app_sha256=sha(app), library=str(library), library_sha256=library_hash,
        cases=records, source_sha256={str(p):sha(p) for p in [Path(__file__),Path(__file__).with_name('circular_mesh.py'),
            Path('validation/reference_model/generate_material_probe.py'),Path('validation/reference_model/model.py')]}), indent=2)+'\n')


if __name__ == '__main__':
    main()
