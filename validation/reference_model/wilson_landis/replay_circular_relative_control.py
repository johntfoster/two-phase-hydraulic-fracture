"""Fresh circular-prefix solve with a stricter relative stopping criterion.

Start from the same independently qualified preparation, not the source's
loaded fields. Only the relative tolerance changes in the input; rank count
is an explicitly recorded execution control. Independent absolute damage,
mass, domain and work checks remain required before production continuation.
"""
from pathlib import Path
import argparse
import copy
import hashlib
import json
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import mpi_case_runner


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source'); parser.add_argument('--name', required=True)
    parser.add_argument('--relative-tolerance', type=float, required=True)
    parser.add_argument('--ranks', type=int, default=1)
    parser.add_argument('--equilibrium-gate', required=True)
    parser.add_argument('--admissibility-gate', required=True)
    args = parser.parse_args(); E = Path('validation/evidence/reference-model')
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    source = E/(args.source+'.json'); run = json.loads(source.read_text())
    assert run['exit_code'] == 0 and run['all_ranks_library_verified']
    p = copy.deepcopy(run['parameters'])
    assert p['stage'] == 'coupled_loading' and p['beta_s'] == 0
    assert p['material_interface'] == 'one_solid_s_g_w' and p['water_bulk'] == 0
    assert p['grain_compliance_choice'] == 'explicit_zero'
    assert 0 < args.relative_tolerance < p['nl_rel_tol'] and args.ranks > 0
    for path, digest in run['bindings'].items():
        assert sha(path) == digest, path
    prepared = E/(p['prepared_case']+'.json'); initial = json.loads(prepared.read_text())
    assert initial['exit_code'] == 0 and initial['all_ranks_library_verified']
    assert initial['parameters']['beta_s'] == 0
    for path, digest in initial['bindings'].items():
        assert sha(path) == digest, path
    gates = {}
    for kind in ['equilibrium', 'admissibility']:
        path = E/(getattr(args, kind+'_gate')+'.json'); check = json.loads(path.read_text())
        assert check['passed'] and check['case'] == p['prepared_case']
        for item, digest in check['bindings'].items():
            assert sha(item) == digest, item
        gates[kind] = dict(receipt=str(path), sha256=sha(path))
    original = Path(run['command'][run['command'].index('-i')+1])
    text = original.read_text(); assert sha(original) == run['input_sha256']
    assert 'restart_file_base' not in text
    old = re.search(r'^  nl_rel_tol = (.*)$', text, re.M); assert old
    assert float(old[1]) == p['nl_rel_tol']
    changed, n = re.subn(r'^  nl_rel_tol = .*$',
                         f'  nl_rel_tol = {args.relative_tolerance:.17g}', text, flags=re.M)
    assert n == 1
    runtime = Path('.agent-runtime/reference-model/wilson-landis')/args.name
    runtime.mkdir(exist_ok=False); deck = runtime/'flow.i'; deck.write_text(changed)
    app = Path(run['command'][run['command'].index('-i')-2]).resolve()
    assert app.name == 'four_phase_fracture-opt'
    library = app.parent/'lib/libfour_phase_fracture-opt.so.0'
    assert sha(library) == run['library_sha256'] == initial['library_sha256']
    p.update(name=args.name, app=str(app), nl_rel_tol=args.relative_tolerance,
        preceding_mpi_entrypoint_source=p.get('mpi_entrypoint_source'),
        preceding_mpi_entrypoint_sha256=p.get('mpi_entrypoint_sha256'),
        mpi_entrypoint_source=str(Path(__file__).resolve()), mpi_entrypoint_sha256=sha(__file__),
        relative_control_source_case=args.source, relative_control_source_receipt_sha256=sha(source),
        relative_control_required_preparation_gates=gates,
        fresh_solve_from_preparation=True, independent_loaded_gates_required=True)
    manifest = runtime/'input-control.json'
    paths = [source, prepared, original, *[Path(v['receipt']) for v in gates.values()]]
    manifest.write_text(json.dumps(dict(scope=__doc__, passed=True,
        old_relative_tolerance=float(old[1]), new_relative_tolerance=args.relative_tolerance,
        absolute_tolerance_unchanged=p['nl_abs_tol'], old_ranks=run['parameters']['mpi_ranks'],
        new_ranks=args.ranks, only_input_change='nl_rel_tol', deck_sha256=sha(deck),
        bindings={str(path): sha(path) for path in paths}), indent=2)+'\n')
    p['physical_case_manifest'] = str(manifest)
    mpi_case_runner.RANKS = args.ranks
    mpi_case_runner.run(app, deck, Path('build/reference-model/wilson-landis')/args.name,
                        runtime, args.name, p)


if __name__ == '__main__':
    main()
