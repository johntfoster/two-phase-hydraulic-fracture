"""Capture the first loaded system before any full-matrix factorization.

One unpreconditioned Krylov iteration deliberately fails the linear tolerance.
PETSc writes the actual matrix, RHS and trial correction. There is no accepted
loaded state. Keep all physical assembly declarations and source equilibrium;
only linear diagnostic options, cutback prevention and checkpoint I/O change.
"""
from pathlib import Path
import argparse
import hashlib
import json
import re

import mpi_case_runner


def diagnostic_input(text, files):
    keys = ['petsc_options', 'petsc_options_iname', 'petsc_options_value']
    original = {}
    for key in keys:
        found = re.findall(r"^  "+key+r" = '(.*)'$", text, re.M)
        assert len(found) == 1, key
        original[key] = found[0]
    names = original['petsc_options_iname'].split()
    values = original['petsc_options_value'].split()
    assert len(names) == len(values)
    options = dict(zip(names, values))
    assert options['-ksp_type'] == 'fgmres' and options['-pc_type'] == 'lu'
    options['-pc_type'] = 'none'; options['-ksp_max_it'] = '1'
    options.pop('-pc_factor_mat_solver_type')
    for flag, key in [('mat', 'matrix'), ('rhs', 'rhs'), ('solution', 'solution')]:
        options['-ksp_view_'+flag] = 'binary:'+str(files[key].resolve())
    flags = original['petsc_options'].split()
    assert '-ksp_error_if_not_converged' in flags
    flags.remove('-ksp_error_if_not_converged')
    replacement = dict(petsc_options=' '.join(flags),
        petsc_options_iname=' '.join(options),petsc_options_value=' '.join(options.values()))
    changed = text
    for key in keys:
        changed = changed.replace("  "+key+" = '"+original[key]+"'",
                                  "  "+key+" = '"+replacement[key]+"'")
    dt = re.findall(r'^  dt = ([0-9.eE+-]+)$', text, re.M)
    dtmin = re.findall(r'^  dtmin = ([0-9.eE+-]+)$', text, re.M)
    assert len(dt) == len(dtmin) == 1
    changed = changed.replace('  dtmin = '+dtmin[0]+'\n','  dtmin = '+dt[0]+'\n')
    assert text.count('  checkpoint = true\n') == 1
    nlmax = re.findall(r'^  nl_max_its = ([0-9]+)$', text, re.M)
    assert len(nlmax) == 1
    changed = changed.replace('  nl_max_its = '+nlmax[0]+'\n','  nl_max_its = 1\n')
    changed = changed.replace('  checkpoint = true\n','  checkpoint = false\n')
    restored = changed
    for key in keys:
        restored = restored.replace("  "+key+" = '"+replacement[key]+"'",
                                    "  "+key+" = '"+original[key]+"'")
    restored = restored.replace('  dtmin = '+dt[0]+'\n','  dtmin = '+dtmin[0]+'\n')
    restored = restored.replace('  checkpoint = false\n','  checkpoint = true\n')
    restored = restored.replace('  nl_max_its = 1\n','  nl_max_its = '+nlmax[0]+'\n')
    assert restored == text
    return changed


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('source');p.add_argument('--name',required=True)
    p.add_argument('--ranks',type=int,required=True);a=p.parse_args()
    E=Path('validation/evidence/reference-model');source=E/(a.source+'.json')
    run=json.loads(source.read_text());assert run['all_ranks_library_verified']
    assert run['parameters']['stage']=='coupled_loading'
    assert len(run['history'])>=2 and float(run['history'][1]['time'])==run['parameters']['dt']
    sha=lambda path:hashlib.sha256(Path(path).read_bytes()).hexdigest()
    for path,digest in run['bindings'].items():assert sha(path)==digest,path
    qualification=E/'small-MOOSE-linear-export-qualification-r1.json'
    check=json.loads(qualification.read_text());assert check['passed']
    for path,digest in check['bindings'].items():assert sha(path)==digest,path
    original=Path('.agent-runtime/reference-model')/a.source/'flow.i'
    assert sha(original)==run['input_sha256']
    runtime=Path('.agent-runtime/reference-model')/a.name;runtime.mkdir(exist_ok=False)
    export=Path('build/reference-model')/(a.name+'-linear-system');export.mkdir(exist_ok=False)
    files={key:export/(key+'.bin') for key in ['matrix','rhs','solution']}
    deck=runtime/'flow.i';deck.write_text(diagnostic_input(original.read_text(),files))
    params=dict(run['parameters'],name=a.name,first_linear_capture_source=a.source,
        deliberately_unconverged_linear_diagnostic=True,
        physical_execution_accepted=False,mpi_entrypoint_source=str(Path(__file__)),
        mpi_entrypoint_sha256=sha(__file__),ksp_max_it=1,outer_preconditioner='none')
    app=Path(params['app']).resolve();assert sha(app.parent/'lib/libfour_phase_fracture-opt.so.0')==run['library_sha256']
    mpi_case_runner.RANKS=a.ranks
    try:mpi_case_runner.run(app,deck,Path('build/reference-model')/a.name,runtime,a.name,params)
    except RuntimeError:
        result=json.loads((E/(a.name+'.json')).read_text())
        assert result['exit_code']!=0 and result['all_ranks_library_verified']
    else:raise AssertionError('Diagnostic unexpectedly completed; inspect before adopting capture.')
    assert [float(r['time']) for r in result['history']]==[0.,params['dt']]
    text=(runtime/(a.name+'.log')).read_text()
    assert 'DIVERGED_ITS' in text
    monitors=re.findall(r'(\d+) KSP unpreconditioned resid norm',text)
    assert [int(v) for v in monitors]==[0,1], 'Require exactly one first-state Krylov solve.'
    assert all(path.exists() and path.stat().st_size>0 for path in files.values())
    paths=[Path(__file__),source,qualification,original,deck,*files.values(),E/(a.name+'.json')]
    output=E/(a.name+'-capture-r1.json');assert not output.exists()
    output.write_text(json.dumps(dict(passed=True,scope=__doc__,case=a.name,
        diagnostic_export_completed=True,physical_execution_accepted=False,
        loaded_state_accepted=False,no_full_matrix_factorization_requested=True,exactly_one_first_state_Krylov_solve_verified=True,
        original_input_recovered_after_restoring_only_diagnostic_options=True,
        exported_files={key:dict(path=str(path),size=path.stat().st_size,sha256=sha(path)) for key,path in files.items()},
        bindings={str(path):sha(path) for path in paths}),indent=2)+'\n')
    print(output,flush=True)


if __name__=='__main__':main()
