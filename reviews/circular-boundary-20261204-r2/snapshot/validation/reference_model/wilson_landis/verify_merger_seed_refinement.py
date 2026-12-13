"""Check preserved merger defaults and fixed seed geometry across three meshes."""
from pathlib import Path
import hashlib
import importlib.util
import json
import os
import re
import subprocess

import numpy as np
from merger import generate


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    original = Path('.archive/20261203-previous-work/merger-seed-source-versions/')/(
        'merger-e3c471f38d45c43fdf7296df7fde75cda535fd32716a7f2827dbd725b339e37b.py')
    assert digest(original) == 'e3c471f38d45c43fdf7296df7fde75cda535fd32716a7f2827dbd725b339e37b'
    spec = importlib.util.spec_from_file_location('original_merger', original)
    old = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(old)
    folder = Path('.agent-runtime/merger-fixed-seed-staging')
    folder.mkdir(exist_ok=False)
    defaults, fixed, paths = [], [], [original, Path(__file__), Path('validation/reference_model/wilson_landis/merger.py')]
    for spacing in [2., 1.]:
        for unit in ['Eprime', 'sigma0']:
            for printed in [False, True]:
                label = f'h{spacing}-{unit}-printed{printed}'
                before, after = [folder/(label+s+'.i') for s in ['-original', '-default']]
                args = dict(spacing=spacing, compressibility_unit=unit, printed_trace=printed)
                a, b = old.generate(before, **args), generate(after, **args)
                assert before.read_bytes() == after.read_bytes() and a == b, label
                defaults.append(dict(case=label, input_sha256=digest(after), parameters_equal=True))
                paths += [before, after]
    for unit in ['Eprime', 'sigma0']:
        baseline, baseline_text = None, None
        for spacing in [2., 1., .5]:
            path = folder/f'fixed-band1-h{spacing}-{unit}.i'
            p = generate(path, spacing=spacing, compressibility_unit=unit, printed_trace=True,
                nl_rel_tol=1e-10, nl_abs_tol=1e-12, seed_half_width=1.)
            text = path.read_text()
            if baseline is None:
                baseline, baseline_text = p, text
            unchanged = [k for k in p if k not in ['spacing', 'actual_x_widths', 'actual_y_widths']]
            assert all(p[k] == baseline[k] for k in unchanged)
            for section in ['Functions', 'Materials', 'Kernels', 'DGKernels', 'DiracKernels', 'BCs']:
                pattern = r'^\['+section+r'\]\n.*?^\[\]\n'
                a, b = [re.findall(pattern, s, re.M | re.S) for s in [text, baseline_text]]
                assert a == b and a, section
            assert p['starter_band_half_width'] == 1.
            widths = re.search(r"dx = '([^']+)'", text).group(1)
            heights = re.search(r"dy = '([^']+)'", text).group(1)
            np.testing.assert_allclose(sum(map(float, widths.split())), 80, rtol=0, atol=1e-12)
            np.testing.assert_allclose(sum(map(float, heights.split())), 40, rtol=0, atol=1e-12)
            fixed.append(dict(spacing=spacing, unit=unit, path=str(path),
                unchanged_physical_parameters=unchanged, parameters=p))
            paths.append(path)
    app = Path('.agent-runtime/wide-storage-cohort/moose_app/four_phase_fracture-opt').resolve()
    library = app.parent/'lib/libfour_phase_fracture-opt.so.0'
    before = digest(library)
    log = folder/'h1-Eprime-input-check.log'
    with log.open('w') as output:
        child = subprocess.run([str(app), '--n-threads=1', '--check-input', '-i',
            str(folder/'fixed-band1-h1.0-Eprime.i')], stdout=output, stderr=subprocess.STDOUT,
            env=dict(os.environ, LD_PRELOAD=str(library), OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1'))
    assert child.returncode == 0 and digest(library) == before, log
    paths.append(log)
    target = Path('validation/evidence/reference-model/merger-fixed-seed-refinement-staging.json')
    assert not target.exists()
    target.write_text(json.dumps(dict(scope='Generated three meshes with identical finite seed geometry '
        'and physical inputs; compiled MOOSE input check only, no PDE convergence or figure agreement',
        default_cases=defaults, fixed_seed_cases=fixed, input_check_exit_code=child.returncode,
        library_sha256=before, limitations=['Tip diagnostic locations still follow spacing; compare '
        'pressure and saved fields, not those moving probe locations', 'A finite band remains an explicit '
        'boundary assumption; its zero-width and published-source equivalence remain unproved'],
        source_sha256={str(p): digest(p) for p in paths}), indent=2)+'\n')
    print('Eight default decks byte-preserved; six fixed-geometry decks generated; compiled h1 input check passed.')


if __name__ == '__main__':
    main()
