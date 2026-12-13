"""Export a qualified small solve's operator, RHS and correction through PETSc.

Only viewer options change. A separate executable checks A*x-b from the
exported data before this route is used for a large diagnostic. No exported
linear system by itself verifies a coupled physical history.
"""
from pathlib import Path
import argparse
import hashlib
import json
import re

import mpi_case_runner


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source');p.add_argument('--name',required=True)
    p.add_argument('--ranks',type=int,required=True);a=p.parse_args()
    E=Path('validation/evidence/reference-model');source=E/(a.source+'.json')
    run=json.loads(source.read_text());assert run['exit_code']==0 and run['all_ranks_library_verified']
    gate=E/(a.source+'-qualification-r1.json');qualification=json.loads(gate.read_text())
    assert qualification['passed']
    sha=lambda path:hashlib.sha256(Path(path).read_bytes()).hexdigest()
    for record in [run,qualification]:
        for path,digest in record['bindings'].items():assert sha(path)==digest,path
    original=Path('.agent-runtime/reference-model')/a.source/'flow.i'
    assert sha(original)==run['input_sha256']
    runtime=Path('.agent-runtime/reference-model')/a.name;runtime.mkdir(exist_ok=False)
    export=Path('build/reference-model')/(a.name+'-linear-system');export.mkdir(exist_ok=False)
    files={key:export/(key+'.bin') for key in ['matrix','rhs','solution']}
    text=original.read_text()
    names=re.findall(r"^  petsc_options_iname = '(.*)'$",text,re.M)
    values=re.findall(r"^  petsc_options_value = '(.*)'$",text,re.M)
    assert len(names)==len(values)==1
    new_names=names[0];new_values=values[0]
    for flag,key in [('mat','matrix'),('rhs','rhs'),('solution','solution')]:
        new_names+=' -ksp_view_'+flag
        new_values+=' binary:'+str(files[key].resolve())
    changed=text.replace("  petsc_options_iname = '"+names[0]+"'", "  petsc_options_iname = '"+new_names+"'")
    changed=changed.replace("  petsc_options_value = '"+values[0]+"'", "  petsc_options_value = '"+new_values+"'")
    restored=changed.replace("  petsc_options_iname = '"+new_names+"'", "  petsc_options_iname = '"+names[0]+"'")
    restored=restored.replace("  petsc_options_value = '"+new_values+"'", "  petsc_options_value = '"+values[0]+"'")
    assert restored==text
    deck=runtime/'flow.i';deck.write_text(changed)
    parameters=dict(run['parameters'],name=a.name,linear_export_source=a.source,
        linear_export_files={key:str(path) for key,path in files.items()},
        previous_linear_export_entrypoint=run['parameters']['mpi_entrypoint_source'],
        mpi_entrypoint_source=str(Path(__file__)),mpi_entrypoint_sha256=sha(__file__))
    app=Path(parameters['app']).resolve();assert sha(app.parent/'lib/libfour_phase_fracture-opt.so.0')==run['library_sha256']
    mpi_case_runner.RANKS=a.ranks
    mpi_case_runner.run(app,deck,Path('build/reference-model')/a.name,runtime,a.name,parameters)
    assert all(path.exists() and path.stat().st_size>0 for path in files.values())
    paths=[Path(__file__),source,gate,original,deck,*files.values()]
    output=E/(a.name+'-export-r1.json');assert not output.exists()
    output.write_text(json.dumps(dict(passed=True,scope=__doc__,case=a.name,
        application_input_equal_after_restoring_only_viewer_options=True,
        exported_files={key:dict(path=str(path),size=path.stat().st_size,sha256=sha(path)) for key,path in files.items()},
        exported_operator_rhs_solution_independently_verified=False,
        physical_model_acceptance=False,bindings={str(path):sha(path) for path in paths}),indent=2)+'\n')
    print(output,flush=True)


if __name__=='__main__':main()
