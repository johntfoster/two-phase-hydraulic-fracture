"""Replay a closed small water control with an explicit fluid pivot threshold.

Change only the fluid MUMPS threshold and diagnostic verbosity. Keep the full
operator, true-residual requirement, physical rows and nonlinear tolerances.
This is a solver qualification candidate, not refined-flow acceptance.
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
    parser.add_argument('source')
    parser.add_argument('--name', required=True)
    parser.add_argument('--threshold', type=float, default=.001)
    parser.add_argument('--ranks', type=int, default=2)
    args = parser.parse_args()
    assert 0 < args.threshold <= .01 and args.ranks > 0
    E = Path('validation/evidence/reference-model')
    source_path = E/(args.source+'.json')
    source = json.loads(source_path.read_text())
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    assert source['exit_code'] == 0 and source['all_ranks_library_verified']
    for p,digest in source['bindings'].items():
        assert sha(p) == digest,p
    parameters = copy.deepcopy(source['parameters'])
    assert parameters['gas'] == 0 and not parameters['matched']
    assert parameters['grain_compliance_choice'] == 'physical'
    assert parameters['beta_s'] == 1/parameters['material']['K_s']
    deck_path = Path(source['command'][source['command'].index('-i')+1])
    original = deck_path.read_text()
    assert sha(deck_path) == source['input_sha256']
    assert 'enforce_true_linear_residual = true' in original
    assert "petsc_options_value = 'full a11'" in original
    pattern = r'^    \[fluid\]\n.*?^    \[\]\n'
    match = re.search(pattern,original,re.M|re.S)
    assert match and '-mat_mumps_cntl_1' not in match[0]
    names = "-mat_mumps_icntl_23'"
    values = "mumps 100 2048'"
    assert match[0].count(names) == match[0].count(values) == 1
    replacement = match[0].replace(names,"-mat_mumps_icntl_23 -mat_mumps_cntl_1 -mat_mumps_icntl_4'")
    replacement = replacement.replace(values,f"mumps 100 2048 {args.threshold:.17g} 2'")
    text = original[:match.start()]+replacement+original[match.end():]
    assert text.replace(replacement,match[0]) == original
    runtime = Path('.agent-runtime/reference-model')/args.name
    runtime.mkdir(exist_ok=False)
    deck = runtime/'flow.i'
    deck.write_text(text)
    manifest = runtime/'pivot-control.json'
    entry = Path(__file__).resolve()
    parameters.update(name=args.name, mpi_entrypoint_source=str(entry),
        mpi_entrypoint_sha256=sha(entry), physical_case_manifest=str(manifest),
        solver_input_source=args.source, source_trajectory_adopted=False,
        fluid_MUMPS_CNTL1=args.threshold, fluid_MUMPS_ICNTL4=2,
        physical_equations_and_nonlinear_tolerances_changed=False,
        refined_solver_and_opening_qualified=False)
    app = Path(parameters['app'])
    assert sha(app.parent/'lib/libfour_phase_fracture-opt.so.0') == source['library_sha256']
    manifest.write_text(json.dumps(dict(scope=__doc__,passed_input_control=True,
        parameters=parameters,only_fluid_pivot_threshold_and_verbosity_changed=True,
        bindings={str(p):sha(p) for p in [source_path,deck_path,deck,entry]}),indent=2)+'\n')
    mpi_case_runner.RANKS = args.ranks
    mpi_case_runner.run(app,deck,Path('build/reference-model')/args.name,runtime,args.name,parameters)


if __name__ == '__main__':
    main()
