"""Replay verified water loading with checkpoint output and fixed scaling.

Retain the source's physical law, mesh, preparation, source, step size and
accuracy tolerances. Extend the short prefix, freeze automatic scaling after
its first calculation and allow MUMPS workspace400. New saved fields require
their own balance/work audits and comparison with the overlapping source.
"""
from pathlib import Path
import argparse
import hashlib
import json
import re
import mpi_case_runner


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('source')
    p.add_argument('--name', required=True)
    p.add_argument('--end', type=float, required=True)
    for gate in ['transfer', 'mass', 'admissibility', 'mechanical', 'fluid']:
        p.add_argument('--'+gate+'-gate', required=True)
    p.add_argument('--input-only', action='store_true')
    a = p.parse_args()
    E = Path('validation/evidence/reference-model')
    source = E/(a.source+'.json')
    r = json.loads(source.read_text()); params = r['parameters'].copy()
    sha = lambda path: hashlib.sha256(Path(path).read_bytes()).hexdigest()
    assert r['exit_code'] == 0 and r['all_ranks_library_verified']
    assert params['stage'] == 'coupled_loading' and params['gas'] == 0
    assert params['grain_compliance_choice'] == 'physical'
    assert params['beta_s'] == params['material']['beta_s'] == 1/params['material']['K_s']
    assert not params.get('native_checkpoint_output', False)
    assert a.end > float(r['history'][-1]['time'])
    for path, digest in r['bindings'].items():
        assert sha(path) == digest, path
    gates = {}
    for kind in ['transfer', 'mass', 'admissibility', 'mechanical', 'fluid']:
        path = E/(getattr(a, kind+'_gate')+'.json')
        record = json.loads(path.read_text())
        assert record['case'] == a.source and record['passed'], kind
        for src, digest in record['bindings'].items():
            assert sha(src) == digest, src
        gates[kind] = dict(receipt=str(path), sha256=sha(path))
    assert len({g['receipt'] for g in gates.values()}) == 5
    original = Path('.agent-runtime/reference-model')/a.source/'flow.i'
    assert sha(original) == r['input_sha256']
    text = original.read_text(); changes = []
    def replace(old, new):
        nonlocal text
        assert text.count(old) == 1, old
        text = text.replace(old, new)
        changes.append(dict(old=old, new=new))
    replace('  compute_scaling_once = false\n', '  compute_scaling_once = true\n')
    old_end = re.findall(r'^  end_time = .*$', text, re.M)
    assert len(old_end) == 1
    replace(old_end[0]+'\n', f'  end_time = {a.end:.17g}\n')
    replace("'-snes_type -ksp_type -pc_type -pc_factor_mat_solver_type'",
            "'-snes_type -ksp_type -pc_type -pc_factor_mat_solver_type -mat_mumps_icntl_14'")
    replace("'vinewtonrsls preonly lu mumps'", "'vinewtonrsls preonly lu mumps 400'")
    assert 'checkpoint = ' not in text
    replace('[Outputs]\n', '[Outputs]\n  checkpoint = true\n')
    recovered = text
    for change in reversed(changes):
        assert recovered.count(change['new']) == 1
        recovered = recovered.replace(change['new'], change['old'])
    assert recovered == original.read_text()
    runtime = Path('.agent-runtime/reference-model')/a.name
    runtime.mkdir(exist_ok=False); deck = runtime/'flow.i'; deck.write_text(text)
    app = Path(params['app']).resolve()
    assert sha(app.parent/'lib/libfour_phase_fracture-opt.so.0') == r['library_sha256']
    params.update(name=a.name, end=a.end, native_checkpoint_output=True,
        compute_scaling_once=True, mumps_workspace_percent=400,
        checkpoint_prefix_source_case=a.source,
        checkpoint_prefix_source_receipt_sha256=sha(source),
        checkpoint_prefix_required_gates=gates,
        checkpoint_prefix_source=str(Path(__file__).resolve()),
        mpi_entrypoint_source=str(Path(__file__).resolve()))
    control = runtime/'input-control.json'
    control.write_text(json.dumps(dict(scope=__doc__, source=str(source),
        source_sha256=sha(source), source_input=str(original),
        source_input_sha256=sha(original), deck=str(deck), deck_sha256=sha(deck),
        changes=changes, reverse_changes_recover_source_exactly=True,
        parameters=params, nonlinear_solve_requested=not a.input_only), indent=2)+'\n')
    if a.input_only:
        print(control, flush=True)
        return
    mpi_case_runner.RANKS = params['mpi_ranks']
    mpi_case_runner.run(app, deck, Path('build/reference-model')/a.name,
                        runtime, a.name, params)


if __name__ == '__main__':
    main()
