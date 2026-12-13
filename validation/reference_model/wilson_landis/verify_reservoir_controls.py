"""Require audited, matched reservoir-width and motion-penalty controls."""
from pathlib import Path
import hashlib
import json
import numpy as np


def main():
    root = Path('validation/evidence/reference-model')
    names = ['consolidation-reservoir-n80-t12-R10-Gc1em08-printed-rigid1',
             'consolidation-reservoir-n80-t12-R20-Gc1em08-printed-rigid1',
             'consolidation-reservoir-n80-t12-R10-Gc1em08-printed-rigid10']
    runs, hashes = [], {}
    for name in names:
        file, check = root/(name+'.json'), root/(name+'-mass-reservoir.json')
        run, audit = json.loads(file.read_text()), json.loads(check.read_text())
        assert run['exit_code'] == 0 and audit['passed']
        assert audit['sha256'][str(file)] == hashlib.sha256(file.read_bytes()).hexdigest()
        assert audit['omitted_pressure_penalty_cell_rate_defect'] > 1e-8
        runs.append(run)
        hashes.update({str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in (file, check)})
    baseline = runs[0]['records']
    comparisons = []
    for run, name in zip(runs[1:], names[1:]):
        records = run['records']
        assert len(records) == len(baseline)
        assert np.max(abs(np.array([r['tau'] for r in records])-np.array([r['tau'] for r in baseline]))) < 1e-12
        differences = {key: float(max(abs(a[key]-b[key]) for a, b in zip(records, baseline)))
                       for key in ('settlement', 'pressure')}
        assert max(differences.values()) < 1e-8, differences
        comparisons.append(dict(case=name, maximum_normalized_observable_differences=differences))
    result = dict(scope='Coarse matched reservoir width and motion equality penalty controls; not a spatial/time convergence claim',
                  baseline=names[0], comparisons=comparisons, passed=True, source_sha256=hashes,
                  driver_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (root/'consolidation-reservoir-coarse-controls.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(comparisons, indent=2))


if __name__ == '__main__':
    main()
