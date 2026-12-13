"""Exact-input single-water rank control on the frozen physical-compliance app.

This is a fresh diagnostic solve from the source input's preparation, not a
continuation from its output fields. Rank count changes; input bytes, material,
source, nonlinear controls and tolerances remain unchanged. Replay accuracy and
coupled acceptance require separate checks.
"""
from pathlib import Path
import argparse
import copy
import hashlib
import json
import mpi_case_runner


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('source')
    parser.add_argument('--name',required=True);parser.add_argument('--ranks',type=int,choices=[1,4],required=True)
    args=parser.parse_args();E=Path('validation/evidence/reference-model')
    source=E/(args.source+'.json');run=json.loads(source.read_text());p=copy.deepcopy(run['parameters'])
    sha=lambda path:hashlib.sha256(Path(path).read_bytes()).hexdigest()
    assert run['exit_code']==0 and run['all_ranks_library_verified']
    assert p['material_interface']=='one_solid_s_g_w' and p['gas']==0.
    assert p['grain_compliance_choice']=='physical' and p['beta_s']==p['material']['beta_s']==1/p['material']['K_s']
    for path,digest in run['bindings'].items():assert sha(path)==digest,path
    original=Path('.agent-runtime/reference-model')/args.source/'flow.i';assert sha(original)==run['input_sha256']
    assert 'restart_file_base' not in original.read_text()
    runtime=Path('.agent-runtime/reference-model')/args.name;runtime.mkdir(exist_ok=False)
    deck=runtime/'flow.i';deck.write_bytes(original.read_bytes());assert sha(deck)==sha(original)
    app=Path(p['app']).resolve();assert sha(app.parent/'lib/libfour_phase_fracture-opt.so.0')==run['library_sha256']
    p.update(name=args.name,mpi_ranks=args.ranks,rank_control_source_case=args.source,
             rank_control_source_receipt_sha256=sha(source),rank_control_source_input_sha256=sha(original),
             rank_control_diagnostic_only=True,field_replay_gate_established=False,
             preceding_rank_entrypoint_source=p.get('mpi_entrypoint_source'),
             preceding_rank_entrypoint_sha256=p.get('mpi_entrypoint_sha256'),
             mpi_entrypoint_source=str(Path(__file__).resolve()),mpi_entrypoint_sha256=sha(__file__))
    mpi_case_runner.RANKS=args.ranks
    mpi_case_runner.run(app,deck,Path('build/reference-model')/args.name,runtime,args.name,p)


if __name__=='__main__':main()
