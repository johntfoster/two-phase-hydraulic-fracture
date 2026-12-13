"""Verify MOOSE import of a checked graded QUAD9 mesh, including boundaries.

Mesh-only infrastructure check for GOAL item 9; no equilibrium or flow solve.
"""
from pathlib import Path
import argparse
import hashlib
import json
import os
import subprocess
import time

from netCDF4 import Dataset, chartostring


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--geometry',required=True); parser.add_argument('--name',required=True)
    parser.add_argument('--app',default='.agent-runtime/hydraulic-small-opening-cohort-r2/moose_app/four_phase_fracture-opt')
    args = parser.parse_args()
    evidence = Path('validation/evidence/reference-model')
    source = evidence/(args.geometry+'.json'); geometry = json.loads(source.read_text())
    assert geometry['geometry_and_source_controls_passed']
    mesh = Path('build/reference-model')/args.geometry/'normal84.msh'
    assert sha(mesh) == geometry['bindings'][str(mesh)]
    runtime = Path('.agent-runtime/reference-model')/args.name
    output = evidence/(args.name+'.json'); generated = Path('build/reference-model')/(args.name+'.e')
    assert not runtime.exists() and not output.exists() and not generated.exists(); runtime.mkdir()
    deck = runtime/'mesh.i'
    deck.write_text(f"""[Mesh]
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
""")
    app = Path(args.app).resolve(); library = (app.parent/'lib/libfour_phase_fracture-opt.so.0').resolve()
    library_hash = sha(library); log = runtime/'mesh-only.log'
    command = [str(app),'--n-threads=1','-i',str(deck),'--mesh-only',str(generated)]
    observed = {}
    with log.open('w') as stream:
        child = subprocess.Popen(command,stdout=stream,stderr=subprocess.STDOUT,
            env=dict(os.environ,LD_PRELOAD=str(library),OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1'))
        while child.poll() is None:
            proc = Path('/proc')/str(child.pid)
            try:
                mapped = {line.split()[-1] for line in (proc/'maps').read_text().splitlines()
                          if 'libfour_phase_fracture-opt.so' in line}
                if mapped and not observed:
                    observed = dict(pid=child.pid,libraries={p:sha(p) for p in mapped})
            except (FileNotFoundError,ProcessLookupError):
                pass
            time.sleep(.005)
    assert child.returncode == 0 and observed and sha(library) == library_hash
    assert set(observed['libraries'].values()) == {library_hash}
    with Dataset(generated) as f:
        elements = len(f.dimensions['num_elem']); nodes = len(f.dimensions['num_nodes'])
        assert elements == geometry['records'][0]['elements']
        assert nodes == geometry['records'][0]['nodes']
        assert f['connect1'].elem_type == 'QUAD9'
        names = set()
        for key in ['ss_names','ns_names']:
            if key in f.variables:
                names.update(str(n).strip() for n in chartostring(f[key][:]))
        assert {'left','right','bottom','top','starter'} <= names, names
        assert list(f['eb_prop1'][:]) == [1]
    paths = [Path(__file__),source,mesh,deck,log,generated,app,library]
    output.write_text(json.dumps(dict(scope=__doc__,passed=True,exit_code=child.returncode,
        observed_process=observed,library_sha256=library_hash,nodes=nodes,elements=elements,
        boundary_names=sorted(names),bulk_subdomain_id=1,command=command,
        coupled_field_auditors_ready=False,coupled_flow_or_propagation_verified=False,
        opening_resolution_item9='outstanding',bindings={str(p):sha(p) for p in paths}),indent=2)+'\n')
    print(output,nodes,elements,sorted(names))


if __name__ == '__main__':
    main()
