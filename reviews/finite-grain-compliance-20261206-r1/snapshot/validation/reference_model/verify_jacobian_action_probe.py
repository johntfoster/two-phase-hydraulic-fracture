"""Verify the opt-in directional probe against an independent Q1 mass matrix."""
from pathlib import Path
import argparse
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
    parser = argparse.ArgumentParser()
    parser.add_argument('--row-blocks', action='store_true')
    parser.add_argument('--evidence-suffix', default='')
    args = parser.parse_args()
    suffix = ('-rows' if args.row_blocks else '')+('-'+args.evidence_suffix if args.evidence_suffix else '')
    folder = Path('.agent-runtime/jacobian-action-known'+suffix)
    folder.mkdir(exist_ok=True)
    app = Path('moose_app/four_phase_fracture-opt').resolve()
    library = app.parent/'lib/libfour_phase_fracture-opt.so.0'
    before = digest(library)
    direction = np.sin(.73*np.arange(1, 5))
    direction /= abs(direction).max()
    mass = np.array([[4, 2, 1, 2], [2, 4, 2, 1], [1, 2, 4, 2], [2, 1, 2, 4]])/36
    cases = []
    for name, initial in [('moderate', .25), ('large', 9.)]:
        path, log = folder/(name+'.i'), folder/(name+'.log')
        assert not log.exists(), 'Preserve previous diagnostic executions.'
        generate(path, False, initial=initial)
        text = path.read_text().replace('type = FractureProblem',
            "type = FractureJacobianProbeProblem\n  probe_variables = p\n  probe_steps = '1e-4 1e-5 1e-6'")
        if args.row_blocks:
            text = text.replace('[Problem]\n', '[Problem]\n  probe_row_blocks = true\n')
        path.write_text(text)
        env = dict(os.environ, LD_LIBRARY_PATH=str(library.parent)+':'+os.environ.get('LD_LIBRARY_PATH', ''),
                   OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1')
        env.pop('LD_PRELOAD', None)
        mappings = {}
        with log.open('w') as output:
            child = subprocess.Popen([str(app), '--n-threads=1', '-i', str(path),
                'Outputs/file_base=build/reference-model/domain-recovery/jacobian-action'+suffix+'-'+name],
                env=env, stdout=output, stderr=subprocess.STDOUT)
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
            code = child.returncode
        content = log.read_text()
        assert code != 0 and 'JACOBIAN_ACTION_PROBE_COMPLETE' in content
        rows = [dict(variable=a, step=float(b), action_norm=float(c), fd_norm=float(d),
                     error_norm=float(e), relative_error=float(f)) for a, b, c, d, e, f in re.findall(
            r'JACOBIAN_ACTION variable=(\w+) step=(\S+) action_norm=(\S+) fd_norm=(\S+) error_norm=(\S+) relative_error=(\S+)', content)]
        assert len(rows) == 3 and mappings and digest(library) == before
        exact = float(np.linalg.norm(mass@direction)/(1+initial))
        assert max(abs(r['action_norm']-exact) for r in rows) < 1e-13, (rows, exact)
        assert max(r['relative_error'] for r in rows) < 2e-8, rows
        row_blocks = []
        if args.row_blocks:
            row_blocks = [dict(column=a, row=b, step=float(c), action_norm=float(d), error_norm=float(e))
                for a, b, c, d, e in re.findall(
                    r'JACOBIAN_ROW column=(\w+) row=(\w+) step=(\S+) action_norm=(\S+) error_norm=(\S+)', content)]
            assert len(row_blocks) == 3
            for block, whole in zip(row_blocks, rows):
                assert block['column'] == block['row'] == 'p'
                assert block['step'] == whole['step']
                assert abs(block['action_norm']-whole['action_norm']) < 1e-13
                assert abs(block['error_norm']-whole['error_norm']) < 1e-16
        cases.append(dict(case=name, initial_pressure=initial, independent_action_norm=exact,
            rows=rows, row_blocks=row_blocks, expected_diagnostic_exit_code=code, mapped_libraries=mappings,
            input_sha256=digest(path), log_sha256=digest(log)))
    result = dict(scope='Directional Jacobian diagnostic independently checked using the exact square Q1 consistent mass matrix for log(1+p); not a physical phase mass solve',
        passed=True, cases=cases, library_sha256=before,
        source_sha256={str(p): digest(p) for p in [Path(__file__),
            Path('moose_app/src/problems/FractureJacobianProbeProblem.C'),
            Path('moose_app/include/problems/FractureJacobianProbeProblem.h')]})
    receipt = Path('provenance/revision-20261203/jacobian-action-known-solution'+suffix+'.json')
    assert not receipt.exists()
    receipt.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
