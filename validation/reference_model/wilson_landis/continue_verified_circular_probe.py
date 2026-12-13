"""Continue a native checkpoint after exact saved-field zero-step continuity.

The interrupted source prefix retains unknown execution status. Only the new
segment can acquire fresh execution and mass/work acceptance. Adaptive solver
history equivalence to an uninterrupted trajectory is not inferred.
"""
from pathlib import Path
import argparse
import hashlib
import json
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import mpi_case_runner


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('probe');p.add_argument('--name',required=True)
    p.add_argument('--app',required=True);p.add_argument('--ranks',type=int,default=4);a=p.parse_args()
    E=Path('validation/evidence/reference-model');proof_path=E/(a.probe+'-continuity.json')
    proof=json.loads(proof_path.read_text());assert proof['passed']
    assert all(sha(k)==h for k,h in proof['bindings'].items())
    parent_path=E/(a.probe+'.json');parent=json.loads(parent_path.read_text())
    assert parent['exit_code']==0 and parent['all_ranks_library_verified']
    assert parent['parameters']['mpi_ranks']==a.ranks
    app=Path(a.app).resolve();assert sha(app.parent/'lib/libfour_phase_fracture-opt.so.0')==parent['library_sha256']
    hashes=parent['parameters']['native_checkpoint_sha256'];assert all(sha(k)==h for k,h in hashes.items())
    original=next(Path(k) for k in parent['bindings'] if k.endswith('/probe.i'))
    assert sha(original)==parent['bindings'][str(original)]
    text=original.read_text();assert text.count('  num_steps = 0\n')==1
    text=text.replace('  num_steps = 0\n','')
    runtime=Path('.agent-runtime/reference-model/wilson-landis')/a.name;runtime.mkdir(exist_ok=False,parents=True)
    deck=runtime/'flow.i';deck.write_text(text)
    prep_path=next(Path(k) for k in proof['bindings'] if k.endswith('-prepare.json'))
    parameters=dict(parent['parameters'],stage='coupled_loading',restart_from=a.probe,
        prepared_case=prep_path.stem,initialization='native_checkpoint_after_verified_zero_step_probe',
        parent_receipt_sha256=sha(parent_path),zero_step_continuity_proof_sha256=sha(proof_path),
        interrupted_source_execution_exit_code=None,uninterrupted_adaptive_history_equivalence_verified=False,
        mpi_entrypoint_source=str(Path(__file__).resolve()))
    mpi_case_runner.RANKS=a.ranks
    mpi_case_runner.run(app,deck,Path('build/reference-model/wilson-landis')/a.name,runtime,a.name,parameters)
    assert all(sha(k)==h for k,h in hashes.items())


if __name__=='__main__':
    main()
