"""Controlled uninterrupted loading with one automatic scaling calculation.

Clone the completed physical-compliance checkpoint prefix input. Only end
 time, MUMPS workspace and scaling-refresh controls change; the workspace-only
three-step control is recorded separately. No physical or accuracy tolerance
is changed. This is a solver control, not a new constitutive option.
"""
from pathlib import Path
import argparse
import hashlib
import json
import re
import mpi_case_runner


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('source');p.add_argument('--name',required=True);p.add_argument('--end',type=float,required=True);a=p.parse_args()
    E=Path('validation/evidence/reference-model');receipt=E/(a.source+'.json');r=json.loads(receipt.read_text());params=r['parameters'].copy()
    assert r['exit_code']==0 and r['all_ranks_library_verified'] and params['grain_compliance_choice']=='physical'
    assert params['beta_s']==1/params['material']['K_s'] and params['native_checkpoint_output']
    sha=lambda path:hashlib.sha256(Path(path).read_bytes()).hexdigest()
    for path,digest in r['bindings'].items():assert sha(path)==digest,path
    original=Path('.agent-runtime/reference-model')/a.source/'flow.i';assert sha(original)==r['input_sha256'];text=original.read_text()
    assert a.end>float(r['history'][-1]['time']) and text.count('  compute_scaling_once = false\n')==1
    text=text.replace('  compute_scaling_once = false\n','  compute_scaling_once = true\n')
    text,n=re.subn(r'^  end_time = .*$',f'  end_time = {a.end:.17g}',text,flags=re.M);assert n==1
    key="'-snes_type -ksp_type -pc_type -pc_factor_mat_solver_type'";value="'vinewtonrsls preonly lu mumps'"
    assert text.count(key)==text.count(value)==1
    text=text.replace(key,"'-snes_type -ksp_type -pc_type -pc_factor_mat_solver_type -mat_mumps_icntl_14'")
    text=text.replace(value,"'vinewtonrsls preonly lu mumps 400'")
    runtime=Path('.agent-runtime/reference-model')/a.name;runtime.mkdir(exist_ok=False);deck=runtime/'flow.i';deck.write_text(text)
    app=Path(params['app']).resolve();assert sha(app.parent/'lib/libfour_phase_fracture-opt.so.0')==r['library_sha256']
    params.update(name=a.name,end=a.end,compute_scaling_once=True,mumps_workspace_percent=400,
                  solver_control_source_case=a.source,solver_control_source_receipt_sha256=sha(receipt),
                  solver_control_changes=['end_time','MUMPS workspace400','compute_scaling_once=true'],
                  mpi_entrypoint_source=str(Path(__file__).resolve()))
    mpi_case_runner.RANKS=params['mpi_ranks'];mpi_case_runner.run(app,deck,Path('build/reference-model')/a.name,runtime,a.name,params)


if __name__=='__main__':main()
