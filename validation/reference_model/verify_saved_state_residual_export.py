"""Verify the diagnostic residual exporter with an exact Q1 reaction row."""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import os
import subprocess
import time


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    output = E/(args.name+'.json'); assert not output.exists()
    cohort = Path('.agent-runtime/saved-damage-residual-cohort-r1')
    execution = cohort/'build-execution.json'; built = json.loads(execution.read_text())
    assert built['exit_code'] == 0 and built['source_files_unchanged']
    app = (cohort/'moose_app/four_phase_fracture-opt').resolve()
    library = (app.parent/'lib/libfour_phase_fracture-opt.so.0').resolve()
    sha = lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    assert sha(library) == built['library_sha256']
    runtime = Path('.agent-runtime/reference-model')/args.name; runtime.mkdir(exist_ok=False)
    prefix = runtime/'row'; deck = runtime/'probe.i'; log = runtime/'probe.log'
    text = '''[Mesh]
  type = GeneratedMesh
  dim = 2
  nx = 1
  ny = 1
  elem_type = QUAD4
[]
[Problem]
  type = FractureResidualExportProblem
  export_variables = p
  export_prefix = PREFIX
[]
[Variables]
  [p]
    initial_condition = 0.25
  []
[]
[Kernels]
  [reaction]
    type = Reaction
    variable = p
  []
[]
[Executioner]
  type = Steady
  solve_type = NEWTON
  automatic_scaling = false
  nl_abs_tol = 1e-30
  nl_rel_tol = 1e-30
  [Quadrature]
    order = FIFTH
  []
[]
'''.replace('PREFIX', str(prefix))
    deck.write_text(text)
    environment = dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1')
    environment.pop('LD_PRELOAD', None)
    observed = {}
    command = [str(app), '--n-threads=1', '-i', str(deck)]
    with log.open('x') as stream:
        child = subprocess.Popen(command, stdout=stream, stderr=subprocess.STDOUT, env=environment)
        while child.poll() is None:
            try:
                loaded = {str(Path(v.split()[-1]).resolve()) for v in Path('/proc', str(child.pid), 'maps').read_text().splitlines()
                          if 'libfour_phase_fracture-opt.so' in v}
                if loaded: observed = {p:sha(p) for p in loaded}
            except (FileNotFoundError, ProcessLookupError):
                pass
            time.sleep(.01)
    exported = Path(str(prefix)+'.p.0.csv')
    rows = list(csv.DictReader(exported.open())) if exported.exists() else []
    marker = 'SAVED_STATE_RESIDUAL_EXPORT_COMPLETE' in log.read_text()
    errors = [abs(float(r['residual'])-.0625) for r in rows]
    maximum = max(errors) if errors else None
    passed = bool(child.returncode != 0 and marker and len(rows) == 4
        and all(float(r['solution']) == .25 for r in rows)
        and maximum < 1e-13 and set(observed) == {str(library)}
        and set(observed.values()) == {built['library_sha256']})
    paths = [Path(__file__), execution, cohort/'source-manifest.json', deck, log, app, library,
        cohort/'moose_app/src/problems/FractureResidualExportProblem.C',
        cohort/'moose_app/include/problems/FractureResidualExportProblem.h',
        Path('validation/saved_damage_residual_traceability.yml')]
    if exported.exists(): paths.append(exported)
    output.write_text(json.dumps(dict(scope=__doc__, passed=passed, command=command,
        expected_diagnostic_exit=True, exit_code=child.returncode, diagnostic_marker_found=marker,
        rows=rows, exact_nodal_residual=.0625, maximum_absolute_residual_error=maximum,
        absolute_gate=1e-13, mapped_libraries=observed, newton_update_performed=False,
        physical_solution_or_work_acceptance_established=False,
        bindings={str(p):sha(p) for p in paths}), indent=2)+'\n')
    print(output, passed, maximum, flush=True)
    assert passed, 'Preserve the failed exporter control.'


if __name__ == '__main__':
    main()
