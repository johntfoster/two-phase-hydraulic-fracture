"""Change only the explicit fluid pivot threshold in a qualified small replay.

Retain workspace125, memory caps, physics, fields, loads and all nonlinear
and true-residual tolerances. This tests a factorization control after the
refined third-factor reception-buffer failure; it does not qualify that mesh.
"""
from pathlib import Path
import argparse
import copy
import hashlib
import json
import re
import mpi_case_runner


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source'); parser.add_argument('--name', required=True)
    parser.add_argument('--ranks', type=int, default=2)
    args = parser.parse_args()
    assert args.ranks > 0
    E = Path('validation/evidence/reference-model')
    source_path = E/(args.source+'.json'); source = json.loads(source_path.read_text())
    sha = lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    assert source['exit_code'] == 0 and source['all_ranks_library_verified']
    for p, h in source['bindings'].items(): assert sha(p) == h, p
    parameters = copy.deepcopy(source['parameters'])
    assert parameters['gas'] == 0 and not parameters['matched']
    assert parameters['beta_s'] == 1/parameters['material']['K_s']
    assert parameters['fluid_MUMPS_CNTL1'] == .001 and parameters['fluid_MUMPS_ICNTL14'] == 125
    original_path = Path(source['command'][source['command'].index('-i')+1])
    text = original_path.read_text(); assert sha(original_path) == source['input_sha256']
    assert 'enforce_true_linear_residual = true' in text
    match = re.search(r'^    \[fluid\]\n.*?^    \[\]\n', text, re.M|re.S)
    assert match and match[0].count('mumps 125 2048 0.001 2') == 1
    replacement = match[0].replace('mumps 125 2048 0.001 2', 'mumps 125 2048 0.0001 2')
    changed = text[:match.start()]+replacement+text[match.end():]
    assert changed.replace(replacement, match[0]) == text
    runtime = Path('.agent-runtime/reference-model')/args.name; runtime.mkdir(exist_ok=False)
    deck = runtime/'flow.i'; deck.write_text(changed)
    manifest = runtime/'pivot-threshold-control.json'
    parameters.update(name=args.name, mpi_entrypoint_source=str(Path(__file__).resolve()),
        mpi_entrypoint_sha256=sha(__file__), physical_case_manifest=str(manifest),
        fluid_MUMPS_CNTL1=.0001, solver_input_source=args.source,
        source_trajectory_adopted=False, only_fluid_pivot_threshold_changed=True,
        physical_equations_and_nonlinear_tolerances_changed=False,
        refined_factorization_capacity_verified=False)
    app = Path(parameters['app'])
    assert sha(app.parent/'lib/libfour_phase_fracture-opt.so.0') == source['library_sha256']
    manifest.write_text(json.dumps(dict(scope=__doc__, passed_input_control=True,
        parameters=parameters, old_threshold=.001, new_threshold=.0001,
        bindings={str(p):sha(p) for p in [Path(__file__), source_path, original_path, deck]}), indent=2)+'\n')
    mpi_case_runner.RANKS = args.ranks
    mpi_case_runner.run(app, deck, Path('build/reference-model')/args.name, runtime, args.name, parameters)


if __name__ == '__main__':
    main()
