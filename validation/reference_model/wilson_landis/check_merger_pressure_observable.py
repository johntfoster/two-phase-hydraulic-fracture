"""Check inlet pressure reports against saved CG and cell pressure traces."""
from pathlib import Path
import hashlib
import json

import numpy as np

from analyze_kgd import fields, EVIDENCE, OUTPUT


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    records, bindings, seen = [], {}, set()
    for leaf in ['merger-printed-tight-h2-sigma0-mpi4-t0p1',
                 'merger-printed-spectralfix-h2-Eprime-mpi4-t0p1']:
        name = leaf
        while name:
            if name in seen:
                break
            seen.add(name)
            receipt = EVIDENCE/(name+'.json')
            run = json.loads(receipt.read_text())
            assert run['exit_code'] == 0
            state = fields(name)
            nodes = np.flatnonzero(np.linalg.norm(state['xy'], axis=1) < 1e-12)
            assert len(nodes) == 1
            cells = np.flatnonzero(np.any(state['conn'][:, :4] == nodes[0], axis=1))
            assert len(cells) == 1, 'This check requires the unique corner source trace'
            rows = run['history']
            times = np.array([float(r['time']) for r in rows])
            np.testing.assert_allclose(times, state['times'], rtol=0, atol=1e-13)
            continuous = state['nodal']['pw'][:, nodes[0]]
            enrichment = state['elemental']['pressure_cell'][:, cells[0]]
            reported_cg = np.array([float(r['pressure_continuous']) for r in rows])
            reported_cell = np.array([float(r['pressure_enrichment']) for r in rows])
            defect = max(float(np.max(abs(continuous-reported_cg))),
                         float(np.max(abs(enrichment-reported_cell))))
            assert defect < 1e-12
            records.append(dict(case=name, saved_frames=len(times),
                containing_source_cells=len(cells), maximum_pressure_trace_defect=defect,
                final_continuous_pressure=float(continuous[-1]),
                final_enrichment_pressure=float(enrichment[-1]),
                final_total_pressure=float(continuous[-1]+enrichment[-1])))
            for path in [receipt, OUTPUT/(name+'.e')]:
                bindings[str(path)] = digest(path)
            name = run['parameters'].get('restart_from')
    bindings[str(Path(__file__))] = digest(__file__)
    target = EVIDENCE/'merger-pressure-observable-check.json'
    assert not target.exists()
    target.write_text(json.dumps(dict(scope='All saved frames of both completed merger '
        'parent chains; total inlet pressure equals the unique corner CG1+DG0 trace. '
        'This does not establish equivalence to the source injection port or mesh convergence.',
        passed=True, cases=records, source_sha256=bindings), indent=2)+'\n')
    print(json.dumps(records, indent=2))


if __name__ == '__main__':
    main()
