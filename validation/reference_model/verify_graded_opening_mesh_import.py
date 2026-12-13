"""Verify imported graded geometry and uniform finite-material evaluation.

Check reference volume, exterior labels, the starter line and a known affine
state on both proposed meshes. This is infrastructure/material verification,
not equilibrium, coupled flow or current-opening convergence.
"""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import os
import re
import resource
import subprocess
import time
import numpy as np
from netCDF4 import Dataset, chartostring
from transverse_mesh import rectangular_layout
from generate_one_solid_probe import one_solid_probe, reference_data
from damaged_grain_reference import properties


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--plan', required=True); parser.add_argument('--name', required=True)
    parser.add_argument('--app', default='.agent-runtime/vi-field-split-cohort-r3/moose_app/four_phase_fracture-opt')
    args = parser.parse_args(); E = Path('validation/evidence/reference-model')
    source = E/(args.plan+'.json'); plan = json.loads(source.read_text())
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    for p, digest in plan['bindings'].items(): assert sha(p) == digest, p
    runtime = Path('.agent-runtime/reference-model')/args.name
    output = E/(args.name+'.json'); root = Path('build/reference-model')/args.name
    assert not runtime.exists() and not root.exists() and not output.exists()
    runtime.mkdir(); root.mkdir()
    app = Path(args.app).resolve(); library = (app.parent/'lib/libfour_phase_fracture-opt.so.0').resolve()
    digest = sha(library); paths = [Path(__file__), source, app, library]
    records = []
    def execute(deck, log, extra):
        available = next(int(v.split()[1])*1024 for v in Path('/proc/meminfo').read_text().splitlines()
                         if v.startswith('MemAvailable:'))
        assert available > 6*1024**3
        def limit(): resource.setrlimit(resource.RLIMIT_AS, (4*1024**3, 4*1024**3))
        observed = None
        with log.open('x') as stream:
            child = subprocess.Popen([str(app), '--n-threads=1', '-i', str(deck), *extra],
                stdout=stream, stderr=subprocess.STDOUT, preexec_fn=limit,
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
                time.sleep(.01)
        paths.extend([deck, log])
        assert child.returncode == 0 and observed and set(observed['libraries'].values()) == {digest}, log
        return observed
    data = reference_data(); data.G = np.array([1., 0.]); data.K = np.array([2.5, 0.])
    data.Ks = np.array([25., 1.]); data.Gc[:] = 0.
    data.rho0 = np.array([2.6, 1., .0012, 1.]); data.fluid_bulk = np.array([1e5/1.2e9, 2.2e9/1.2e9])
    F = np.array([[1.00002, .00003, 0.], [-.00001, 1.00004, 0.], [0., 0., 1.]])
    expected = properties(F, .35, np.zeros(3), 0., .25, data, 1/25.)
    for row in plan['records']:
        label = 'target'+str(row['target_current_elements']); mesh = Path(row['mesh']); paths.append(mesh)
        imported = root/(label+'.e'); deck = runtime/(label+'-mesh.i')
        mesh_text = f"""[Mesh]
  [domain]
    type = FileMeshGenerator
    file = '{mesh.resolve()}'
  []
  [starter]
    type = BoundingBoxNodeSetGenerator
    input = domain
    new_boundary = starter
    bottom_left = '2 2.99999999 0'
    top_right = '4 3.00000001 0'
  []
[]
"""
        deck.write_text(mesh_text)
        witness = execute(deck, runtime/(label+'-mesh.log'), ['--mesh-only', str(imported)])
        with Dataset(imported) as f:
            assert f['connect1'].elem_type == 'QUAD9'
            conn = np.asarray(f['connect1'][:], int)-1
            points = np.column_stack([np.asarray(f['coordx'][:]), np.asarray(f['coordy'][:])])
            X = points[conn]; layout = rectangular_layout(X)
            assert len(conn) == row['elements'] and len(points) == (2*row['nx']+1)*(2*row['ny']+1)
            area = float(layout['areas'].sum()); assert abs(area-36) < 1e-10
            names = list(chartostring(f['ss_names'][:]))
            sides = [[0,1,4], [1,2,5], [2,3,6], [3,0,7]]
            lengths = {}
            for name, axis, value in [('left',0,0.), ('right',0,6.), ('bottom',1,0.), ('top',1,6.)]:
                j = names.index(name)+1
                elements = np.asarray(f[f'elem_ss{j}'][:], int)-1
                indices = np.asarray(f[f'side_ss{j}'][:], int)-1
                faces = np.asarray([X[e, sides[s]] for e,s in zip(elements, indices)])
                assert np.max(abs(faces[:,:,axis]-value)) < 1e-12, name
                lengths[name] = float(np.linalg.norm(faces[:,1]-faces[:,0], axis=1).sum())
                assert abs(lengths[name]-6) < 1e-10
            j = list(chartostring(f['ns_names'][:])).index('starter')+1
            nodes = points[np.asarray(f[f'node_ns{j}'][:], int)-1]
            assert np.max(abs(nodes[:,1]-3)) < 1e-12 and nodes[:,0].min() == 2 and nodes[:,0].max() == 4
        probe = runtime/(label+'-material.i'); keys = one_solid_probe(probe, data=data, F=F, d=.35, pw=0., saturation=.25)
        text, count = re.subn(r'^\[Mesh\]\n.*?^\[\]\n',
            '[Mesh]\n  type = FileMesh\n  file = '+str(imported.resolve())+'\n[]\n', probe.read_text(), flags=re.M|re.S)
        assert count == 1
        text = text.replace('    type = ADReferenceDamageEnergy\n', '    type = ADReferenceDamageEnergy\n    beta_s = 0.04\n')
        probe.write_text(text); base = root/(label+'-material')
        material_witness = execute(probe, runtime/(label+'-material.log'), ['Outputs/file_base='+str(base)])
        values = list(csv.DictReader(base.with_suffix('.csv').open()))[-1]
        errors = {key: abs(float(values[key])-expected[key])/max(1., abs(expected[key])) for key in keys}
        assert max(errors.values()) < 2e-6
        records.append(dict(target=row['target_current_elements'], elements=len(conn), nodes=len(points),
            reference_volume=area, exterior_lengths=lengths, starter_nodes=len(nodes),
            minimum_reference_mapping_determinant=float(layout['areas'].min()/4),
            maximum_scaled_material_defect=max(errors.values()), mesh_process=witness,
            material_process=material_witness))
        paths.extend([imported, base.with_suffix('.csv')])
        (runtime/'progress.json').write_text(json.dumps(records, indent=2)+'\n')
    paths += [Path(__file__).with_name(n) for n in ['transverse_mesh.py', 'generate_one_solid_probe.py',
        'generate_material_probe.py', 'damaged_grain_reference.py', 'model.py']]
    assert sha(library) == digest
    result = dict(passed=True, scope=__doc__, records=records, library_sha256=digest,
        unchanged_material_gate=2e-6, physical_opening_resolution_verified=False,
        equilibrium_or_flow_verified=False, bindings={str(p): sha(p) for p in paths})
    output.write_text(json.dumps(result, indent=2)+'\n'); print(output, flush=True)


if __name__ == '__main__': main()
