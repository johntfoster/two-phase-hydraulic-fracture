"""Compare the first unscaled compiled force with independent initial assembly.

Capture the first nonlinear CSV row before the first update; preserve that
observation separately from the live producer. No convergence claim follows.
"""
from pathlib import Path
import csv
import json
import os
import re
import shutil
import sys
import time

import numpy as np
from netCDF4 import Dataset, chartostring
from evaluate_preparation_snapshot_r1 import assemble
sys.path.insert(0, str(Path(__file__).resolve().parent / 'wilson_landis'))
from verify_kgd_bracket_prefix import checked, sha


def main():
    os.sched_setaffinity(0, {5})
    E = Path('validation/evidence/reference-model')
    case = 'moving-water-normal8-unscaled-preparation-r2'
    root = Path('.agent-runtime/reference-model') / case
    csv_path = Path('build/reference-model') / (case + '-prepare.csv')
    log_path = root / (case + '-prepare.log')
    started = time.monotonic()
    selected = None
    while time.monotonic() - started < 120:
        if csv_path.exists():
            records = list(csv.DictReader(csv_path.open()))
            for row in records:
                values = [float(row.get('unscaled_residual_' + v) or 'nan') for v in ['ux', 'uy']]
                if all(np.isfinite(values)) and max(values) > 0:
                    selected = row
                    break
        if selected is not None:
            text = re.sub(r'\x1b\[[0-9;]*m', '', log_path.read_text())
            iterations = re.findall(r'^\s*(\d+) Nonlinear \|R\| = (\S+)', text, re.M)
            assert not iterations or all(int(index) == 0 for index, _ in iterations), iterations
            break
        time.sleep(.1)
    assert selected is not None, 'First nonlinear observation unavailable within the bounded wait.'
    archive = Path('.archive/moving-water-initial-force-observation-20261210-r1')
    assert not archive.exists()
    archive.mkdir(parents=True)
    observed_csv, observed_log = archive / 'initial.csv', archive / 'initial.log'
    observed_csv.write_text(csv_path.read_text())
    observed_log.write_text(log_path.read_text())
    source_name = 'moving-water-normal8-candidate-traction-free-preparation-r1-prepare'
    run_path = E / (source_name + '.json')
    run = checked(run_path)
    assert run['all_ranks_library_verified']
    source_exodus = Path('build/reference-model') / (source_name + '.e')
    target_exodus = Path('build/reference-model') / (case + '-prepare.e')
    captured_exodus = archive / 'initial.e'
    shutil.copy2(target_exodus, captured_exodus)

    def read(path):
        with Dataset(path) as f:
            conn = np.asarray(f['connect1'][:], int) - 1
            points = np.column_stack([f['coordx'][:], f['coordy'][:]])
            names = list(chartostring(f['name_nod_var'][:]))
            values = {v: np.asarray(f['vals_nod_var' + str(names.index(v) + 1)][0])
                      for v in ['ux', 'uy', 'd', 'pw', 'sg']}
        return points, conn, values

    points, conn, fields = read(source_exodus)
    target_points, target_conn, target_fields = read(captured_exodus)
    np.testing.assert_array_equal(points, target_points)
    np.testing.assert_array_equal(conn, target_conn)
    for variable in fields:
        np.testing.assert_array_equal(fields[variable], target_fields[variable])
    assert np.max(abs(fields['pw'])) == np.max(abs(fields['sg'])) == 0
    result = assemble(points, conn, np.stack([fields['ux'], fields['uy']], axis=-1),
                      fields['d'], run['parameters']['material'], run['parameters']['beta_s'])
    compiled = max(float(selected['unscaled_residual_' + v]) for v in ['ux', 'uy'])
    compiled /= run['parameters']['material']['G']
    independent = result['free_displacement_residual_divided_by_G']
    error = abs(compiled - independent)
    relative = error / max(abs(compiled), abs(independent), 1e-300)
    paths = [Path(__file__), run_path, source_exodus, observed_csv, observed_log,
        captured_exodus, E / (case + '-input-r1.json'),
        Path(__file__).with_name('evaluate_preparation_snapshot_r1.py'),
        E / 'moving-water-static-snapshot-reader-control-r1.json']
    output = E / 'moving-water-initial-unscaled-force-comparison-r1.json'
    assert not output.exists()
    output.write_text(json.dumps(dict(scope=__doc__, diagnostic_completed=True,
        original_and_control_initial_fields_exact=True, first_nonlinear_csv_row=selected,
        compiled_unscaled_force_over_G=compiled, independent_force_over_G=independent,
        absolute_difference=error, relative_difference=relative,
        force_agreement_passed=bool(error < 1e-12 or relative < 1e-7),
        independent_initial_state=result, full_equilibrium_qualified=False,
        physical_gates_changed=False,
        bindings={str(path): sha(path) for path in paths}), indent=2) + '\n')
    print(output, compiled, independent, relative, flush=True)


if __name__ == '__main__':
    main()
