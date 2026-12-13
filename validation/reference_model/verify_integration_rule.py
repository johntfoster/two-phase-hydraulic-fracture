"""Verify moments and distinguish compiled Gauss/Lobatto rules in 1D and 2D."""
from pathlib import Path
import csv
import hashlib
import json
import os
import subprocess
import numpy as np
from integration_rule import rule, ORDERS
from input_file import block, section


def main():
    folder = Path('.agent-runtime/integration-rule-probe')
    folder.mkdir(exist_ok=True)
    app = Path('.agent-runtime/source-time-refinement-cohort/moose_app/four_phase_fracture-opt').resolve()
    library = app.parent/'lib/libfour_phase_fracture-opt.so.0'
    records, hashes = [], {}
    moment_error = 0.
    for kind in ('GAUSS', 'GAUSS_LOBATTO'):
        for order, degree in ORDERS.items():
            x, w = rule(order, kind)
            assert np.min(w) > 0
            if kind == 'GAUSS_LOBATTO':
                assert x[0] == -1 and x[-1] == 1
            for power in range(degree+1):
                exact = 0. if power % 2 else 2/(power+1)
                moment_error = max(moment_error, float(abs(w@(x**power)-exact)))
    assert moment_error < 4e-14
    for kind in ('GAUSS', 'GAUSS_LOBATTO'):
        for dim in (1, 2):
            name = f'{kind.lower()}-dim{dim}'
            path, base = folder/(name+'.i'), folder/name
            mesh = dict(type='GeneratedMesh', dim=dim, nx=1, xmin=-1, xmax=1,
                        elem_type='EDGE3' if dim == 1 else 'QUAD9')
            if dim == 2:
                mesh.update(ny=1, ymin=-1, ymax=1)
            text = '[Mesh]\n'+''.join(f'  {k} = {v}\n' for k, v in mesh.items())+'[]\n'
            objects = [
                ('Variables', {'u': {}}),
                ('Kernels', {'diffusion': {'type': 'Diffusion', 'variable': 'u'}}),
                ('BCs', {'zero': {'type': 'DirichletBC', 'variable': 'u', 'value': 0,
                                  'boundary': "'left right'" if dim == 1 else "'left right top bottom'"}}),
                ('Functions', {'monomial': {'type': 'ParsedFunction', 'expression': "'x^12'" if dim == 1 else "'x^12*y^12'"}}),
                ('Postprocessors', {'integral': {'type': 'FunctionElementIntegral', 'function': 'monomial'}})]
            for title, entries in objects:
                text += section(title, [block(k, v) for k, v in entries.items()])
            text += f'[Executioner]\n  type = Steady\n  [Quadrature]\n    type = {kind}\n    order = ELEVENTH\n  []\n[]\n[Outputs]\n  csv = true\n[]\n'
            path.write_text(text)
            log = folder/(name+'.log')
            with log.open('w') as stream:
                done = subprocess.run([str(app), '--n-threads=1', '-i', str(path), 'Outputs/file_base='+str(base)],
                                      env=dict(os.environ, LD_PRELOAD=str(library)), stdout=stream, stderr=subprocess.STDOUT)
            assert done.returncode == 0, log
            csvfile = Path(str(base)+'.csv')
            actual = float(list(csv.DictReader(csvfile.open()))[-1]['integral'])
            x, w = rule('ELEVENTH', kind)
            expected = float((w@(x**12))**dim)
            assert abs(actual-expected) < 2e-13, (actual, expected)
            records.append(dict(kind=kind, dimension=dim, points_per_axis=len(x), computed=actual,
                                independent=expected, error=abs(actual-expected)))
            hashes.update({str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in (path, log, csvfile)})
    result = dict(scope='Positive-weight monomial exactness and compiled ELEVENTH rule discrimination with degree12 functions',
        maximum_monomial_exactness_defect=moment_error, cases=records, source_sha256=hashes,
        library_sha256=hashlib.sha256(library.read_bytes()).hexdigest(),
        helper_sha256=hashlib.sha256(Path(__file__).with_name('integration_rule.py').read_bytes()).hexdigest(),
        driver_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), passed=True)
    Path('provenance/revision-20261203/lobatto-integration-verification.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(records, indent=2))


if __name__ == '__main__':
    main()
