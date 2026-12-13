"""Verify exported nodal directions with an independent square Q1 action."""
from pathlib import Path
import csv
import hashlib
import json
import os
import re
import subprocess
import time

import numpy as np

from verify_domain_recovery import generate


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    folder = Path('.agent-runtime/jacobian-direction-export-known')
    folder.mkdir(exist_ok=False)
    app = Path('moose_app/four_phase_fracture-opt').resolve()
    library = app.parent/'lib/libfour_phase_fracture-opt.so.0'
    before = digest(library)
    path, log = folder/'probe.i', folder/'probe.log'
    generate(path, False, initial=.25)
    prefix = folder/'direction'
    path.write_text(path.read_text().replace('type = FractureProblem',
        f"type = FractureJacobianProbeProblem\n  probe_variables = p\n  probe_steps = '1e-4 1e-5 1e-6'\n  probe_direction_output = {prefix}"))
    mappings = {}
    with log.open('w') as output:
        child = subprocess.Popen([str(app), '--n-threads=1', '-i', str(path),
            'Outputs/file_base='+str(folder/'probe')], stdout=output, stderr=subprocess.STDOUT,
            env=dict(os.environ, LD_PRELOAD=str(library), OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1'))
        while child.poll() is None:
            try:
                loaded = set(v.split()[-1] for v in Path('/proc', str(child.pid), 'maps').read_text().splitlines()
                             if 'libfour_phase_fracture-opt.so' in v)
                if loaded:
                    assert all(Path(v).resolve() == library.resolve() for v in loaded)
                    mappings = {v: digest(v) for v in loaded}
            except FileNotFoundError:
                pass
            time.sleep(.1)
    content = log.read_text()
    assert child.returncode != 0 and 'JACOBIAN_ACTION_PROBE_COMPLETE' in content
    exported = Path(str(prefix)+'.p.0.csv')
    rows = list(csv.DictReader(exported.open()))
    assert len(rows) == 4 and len({r['node_id'] for r in rows}) == 4
    # Exact Q1 tensor mass matrix on [0,1]^2, indexed by physical coordinates.
    action = np.zeros(4)
    for i, a in enumerate(rows):
        assert float(a['z']) == 0
        for b in rows:
            mass = np.prod([1/3 if float(a[k]) == float(b[k]) else 1/6 for k in ['x', 'y']])
            action[i] += mass*float(b['direction'])/1.25
    expected = float(np.linalg.norm(action))
    measured = [float(v) for v in re.findall(r'JACOBIAN_ACTION variable=p step=\S+ action_norm=(\S+)', content)]
    assert len(measured) == 3 and max(abs(v-expected) for v in measured) < 1e-13
    assert abs(max(abs(float(r['direction'])) for r in rows)-1) < 1e-15
    assert len({(float(r['x']), float(r['y'])) for r in rows}) == 4
    assert set(float(r['x']) for r in rows) == set(float(r['y']) for r in rows) == {0., 1.}
    assert mappings and digest(library) == before
    target = Path('provenance/revision-20261203/jacobian-direction-export-known.json')
    assert not target.exists()
    target.write_text(json.dumps(dict(scope='Exported nodal field reconstructs the diagnostic '
        'action through an independent Q1 mass matrix; no physical mass-balance claim',
        passed=True, independent_action_norm=expected, measured_action_norms=measured,
        library_sha256=before, mapped_libraries=mappings,
        sha256={str(p): digest(p) for p in [path, log, exported, Path(__file__),
            Path('moose_app/src/problems/FractureJacobianProbeProblem.C'),
            Path('moose_app/include/problems/FractureJacobianProbeProblem.h')]}), indent=2)+'\n')
    print(target)


if __name__ == '__main__':
    main()
