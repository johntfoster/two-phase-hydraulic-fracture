"""Extend a completed short gas-water input from its same initial preparation.

Change only end_time; retain the finite material, centered EG/EV operators,
physical data, solver options and tolerances. This is a fresh execution,
not adoption of the earlier trajectory or a propagating-opening result.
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
    parser.add_argument('--end', type=float, required=True); args = parser.parse_args()
    E = Path('validation/evidence/reference-model'); source = E/(args.source+'.json')
    run = json.loads(source.read_text()); p = copy.deepcopy(run['parameters'])
    assert run['exit_code'] == 0 and run['all_ranks_library_verified']
    assert p['gas'] > 0 and not p['matched'] and 'native_restart_from' not in p
    assert p['grain_compliance_choice'] == 'physical' and p['beta_s'] == 1/p['material']['K_s']
    assert args.end > p['end']
    sha = lambda f: hashlib.sha256(Path(f).read_bytes()).hexdigest()
    for f, h in run['bindings'].items(): assert sha(f) == h, f
    old_deck = Path(run['command'][run['command'].index('-i')+1])
    text = old_deck.read_text(); assert sha(old_deck) == run['input_sha256']
    match = re.search(r'^  end_time = .*$', text, re.M); assert match
    changed, count = re.subn(r'^  end_time = .*$', f'  end_time = {args.end:.17g}', text, flags=re.M)
    assert count == 1 and re.sub(r'^  end_time = .*$', match[0], changed, flags=re.M) == text
    runtime = Path('.agent-runtime/reference-model')/args.name; runtime.mkdir(exist_ok=False)
    deck = runtime/'flow.i'; deck.write_text(changed)
    manifest = runtime/'input-control.json'
    p.update(name=args.name, end=args.end, solver_input_source=args.source,
             source_trajectory_adopted=False, physical_case_manifest=str(manifest),
             mpi_entrypoint_source=str(Path(__file__).resolve()), mpi_entrypoint_sha256=sha(__file__))
    app = Path(p['app']).resolve(); assert sha(app.parent/'lib/libfour_phase_fracture-opt.so.0') == run['library_sha256']
    manifest.write_text(json.dumps(dict(scope=__doc__, parameters=p, only_end_time_changes=True,
        bindings={str(f): sha(f) for f in [Path(__file__), source, old_deck, deck]}), indent=2)+'\n')
    mpi_case_runner.RANKS = p['mpi_ranks']
    mpi_case_runner.run(app, deck, Path('build/reference-model')/args.name, runtime, args.name, p)


if __name__ == '__main__': main()
