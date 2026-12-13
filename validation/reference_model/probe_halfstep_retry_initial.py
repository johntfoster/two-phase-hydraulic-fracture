"""Assemble a fresh initial residual from an accepted live checkpoint.

This diagnostic snapshots the last accepted state of an unfinished run. It
does not authorize production continuation from that run. Stop before a Newton
update and retain the expected failed execution. The source solver continues
untouched. Verbose automatic scaling helps distinguish weighted residual size
from physical state changes after rejected trials.
"""
from pathlib import Path
import copy
import hashlib
import json
import re
import shutil
import mpi_case_runner
from verify_live_native_initial_fields import capture


def main():
    source = 'physical-grain-tight-water-n96-halfstep-workspace-r1'
    name = 'physical-water-halfstep-fresh-retry-initial-r1'
    runtime = Path('.agent-runtime/reference-model')/name
    runtime.mkdir(exist_ok=False)
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    source_runtime = Path('.agent-runtime/reference-model')/source
    control_path = source_runtime/'input-control.json'
    control = json.loads(control_path.read_text())
    assert sha(control['deck']) == control['deck_sha256']
    params = copy.deepcopy(control['parameters'])
    assert params['gas'] == 0 and params['beta_s'] == .04
    app = Path(params['app'])
    library = app.parent/'lib/libfour_phase_fracture-opt.so.0'
    assert sha(library) == 'f79f04a964e664433c6c673316f7dcf7b783399ac11807743939f6bba34284a5'
    import numpy as np
    source_field = Path('build/reference-model')/(source+'.e')
    first, repeated = capture(source_field, -1), capture(source_field, -1)
    assert float(first['time']) == .15
    for key in first:
        np.testing.assert_array_equal(first[key], repeated[key])
    accepted = runtime/'accepted-endpoint.npz'
    np.savez_compressed(accepted, **first)
    cpdir = Path(str(source_field.with_suffix(''))+'_cp')
    targets = [p for p in cpdir.rglob('*') if p.is_file() and p.relative_to(cpdir).parts[0].startswith('0002-')]
    assert len(targets) == 12
    hashes = {str(p): sha(p) for p in targets}
    destination = runtime/'accepted-checkpoint'
    for p in targets:
        q = destination/p.relative_to(cpdir)
        q.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(p, q)
        assert sha(q) == hashes[str(p)] == sha(p)
    checkpoint = (destination/'0002').resolve()
    mesh = str(checkpoint)+'-mesh.cpa.gz'
    text = Path(control['deck']).read_text()
    for pattern, replacement in [
        (r'^\[Mesh\]\n.*?^\[\]\n', f'[Mesh]\n  file = {mesh}\n[]\n'),
        (r'^  restart_file_base = .*$', f'  restart_file_base = {checkpoint}'),
        (r'^  start_time = .*$', '  start_time = 0.15'),
        (r'^  end_time = .*$', '  end_time = 0.15625'),
        (r'^  dt = .*$', '  dt = 0.00625'),
        (r'^  dtmin = .*$', '  dtmin = 0.00625'),
        (r'^  nl_max_its = .*$', '  nl_max_its = 0'),
    ]:
        text, count = re.subn(pattern, replacement, text, flags=re.M|re.S if pattern.startswith(r'^\[Mesh') else re.M)
        assert count == 1, pattern
    assert '  reset_dt = true\n' in text
    text = text.replace('[Executioner]\n', '[Executioner]\n  verbose = true\n')
    deck = runtime/'flow.i'
    deck.write_text(text)
    params.update(name=name, start_time=.15, end=.15625, dt=.00625,
                  diagnostic_only=True, source_unfinished_run=source,
                  source_accepted_checkpoint_copied=True, source_production_qualification=False,
                  expected_exit_code=1, Newton_updates_allowed=0,
                  mpi_entrypoint_source=str(Path(__file__).resolve()),
                  mpi_entrypoint_sha256=sha(__file__), source_control=str(control_path),
                  source_control_sha256=sha(control_path), accepted_initial_fields=str(accepted),
                  accepted_initial_fields_sha256=sha(accepted), native_restart_from=source,
                  native_checkpoint_base=str(checkpoint))
    record = dict(scope=__doc__, parameters=params, source_checkpoint_hashes=hashes,
                  copied_checkpoint_hashes={str(p): sha(p) for p in destination.rglob('*') if p.is_file()},
                  deck=str(deck), deck_sha256=sha(deck))
    (runtime/'diagnostic-control.json').write_text(json.dumps(record, indent=2)+'\n')
    mpi_case_runner.RANKS = 4
    mpi_case_runner.run(app, deck, Path('build/reference-model')/name, runtime, name, params)


if __name__ == '__main__':
    main()
