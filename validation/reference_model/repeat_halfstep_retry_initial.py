"""Force timestep rejection without Newton updates at a fixed accepted state.

Reuse the immutable checkpoint and input of the qualified initial-residual
diagnostic. Permit three initial residual evaluations through two cutbacks.
The expected failed execution tests repeated scaling/restoration with no
Newton trajectory; it is not production continuation or propagation evidence.
"""
from pathlib import Path
import copy
import hashlib
import json
import mpi_case_runner


def main():
    source = 'physical-water-halfstep-fresh-retry-initial-r1'
    name = 'physical-water-halfstep-zero-update-cutbacks-r1'
    E = Path('validation/evidence/reference-model')
    receipt = E/(source+'.json')
    run = json.loads(receipt.read_text())
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    assert run['exit_code'] == 1 and run['all_ranks_library_verified']
    analysis_path = E/(source+'-analysis-r1.json')
    analysis = json.loads(analysis_path.read_text())
    assert analysis['passed'] and analysis['Newton_updates_performed'] == 0
    for record in [run, analysis]:
        for p, h in record['bindings'].items():
            assert sha(p) == h, p
    source_runtime = Path('.agent-runtime/reference-model')/source
    control_path = source_runtime/'diagnostic-control.json'
    control = json.loads(control_path.read_text())
    for p, h in control['copied_checkpoint_hashes'].items():
        assert sha(p) == h, p
    text = (source_runtime/'flow.i').read_text()
    assert text.count('  dtmin = 0.00625\n') == 1
    assert '  nl_max_its = 0\n' in text and '  compute_scaling_once = false\n' in text
    text = text.replace('  dtmin = 0.00625\n', '  dtmin = 0.0015625\n')
    runtime = Path('.agent-runtime/reference-model')/name
    runtime.mkdir(exist_ok=False)
    deck = runtime/'flow.i'
    deck.write_text(text)
    params = copy.deepcopy(run['parameters'])
    params.update(name=name, diagnostic_dtmin=.0015625,
                  expected_initial_residual_evaluations=3,
                  mpi_entrypoint_source=str(Path(__file__).resolve()),
                  mpi_entrypoint_sha256=sha(__file__),
                  input_only_source_receipt=str(receipt), input_only_source_sha256=sha(receipt),
                  Newton_updates_allowed=0, diagnostic_only=True)
    (runtime/'diagnostic-control.json').write_text(json.dumps(dict(scope=__doc__,
        parameters=params, source=str(receipt), source_sha256=sha(receipt),
        source_initial_field_analysis=str(analysis_path), source_initial_field_analysis_sha256=sha(analysis_path),
        deck=str(deck), deck_sha256=sha(deck), only_dtmin_changed=True,
        copied_checkpoint_hashes=control['copied_checkpoint_hashes']), indent=2)+'\n')
    mpi_case_runner.RANKS = 4
    mpi_case_runner.run(params['app'], deck, Path('build/reference-model')/name, runtime, name, params)


if __name__ == '__main__':
    main()
