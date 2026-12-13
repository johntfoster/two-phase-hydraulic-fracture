"""Solve one bounded quadrature diagnostic and verify its actual field import."""
from pathlib import Path
import argparse
import copy
import json
import os
import resource
import subprocess
import sys
import types
import numpy as np
from netCDF4 import Dataset, chartostring
from verify_kgd_bracket_prefix import checked, sha
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import mpi_case_runner as runner


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case')
    args=parser.parse_args()
    E=Path('validation/evidence/reference-model'); B=Path('build/reference-model/wilson-landis')
    config_path=E/(args.case+'-input.json'); c=checked(config_path)
    p=copy.deepcopy(c['parameters']); assert p['quadrature_sensitivity_control']
    assert not (E/(args.case+'.json')).exists()
    os.sched_setaffinity(0,set(c['cpus']))
    real_popen=subprocess.Popen
    def bounded():
        resource.setrlimit(resource.RLIMIT_AS,(8*1024**3,8*1024**3))
    def launch(command,**kwargs):
        assert command[0]=='mpiexec'
        command[:]=['/usr/bin/timeout','--signal=TERM','--kill-after=10s',str(c['wall_budget_seconds']),
            str(Path(sys.prefix)/'bin/mpiexec'),'--bind-to','none',*command[1:]]
        kwargs.update(preexec_fn=bounded,start_new_session=True)
        return real_popen(command,**kwargs)
    runner.RANKS=c['target_MPI_ranks']
    runner.subprocess=types.SimpleNamespace(Popen=launch,STDOUT=subprocess.STDOUT)
    runner.run(Path(p['app']),Path(c['deck']),B/args.case,Path(c['deck']).parent,args.case,p)
    run_path=E/(args.case+'.json'); run=checked(run_path)
    checkpoints=sorted((B/(args.case+'_cp')).glob('*-mesh.cpa.gz'))
    assert checkpoints
    native=checkpoints[-1].with_name(checkpoints[-1].name.split('-mesh')[0])
    run['native_checkpoint_path']=str(native.resolve())
    run['native_checkpoint_outputs_sha256']={str(path):sha(path)
        for group in native.parent.glob(native.name+'-*') for path in group.rglob('*') if path.is_file()}
    run_path.write_text(json.dumps(run,indent=2)+'\n')
    source=B/(c['source_case']+'.e'); target=B/(args.case+'.e')
    rows=[]
    with Dataset(source) as a,Dataset(target) as b:
        conn=np.asarray(a['connect1'][:],int)-1
        np.testing.assert_array_equal(conn,np.asarray(b['connect1'][:],int)-1)
        for key in ['coordx','coordy']:
            np.testing.assert_array_equal(a[key][:],b[key][:])
        np.testing.assert_array_equal(a['time_whole'][[c['initial_index'],c['target_index']]],b['time_whole'][:])
        names=list(chartostring(a['name_nod_var'][:]))
        other=list(chartostring(b['name_nod_var'][:]))
        corners=np.unique(conn[:,:4]); nodes=np.unique(conn)
        for key in ['ux','uy','qx','qy','d','pw']:
            selected=corners if key in ['d','pw'] else nodes
            expected=np.asarray(a['vals_nod_var'+str(names.index(key)+1)][c['initial_index']])[selected]
            actual=np.asarray(b['vals_nod_var'+str(other.index(key)+1)][0])[selected]
            np.testing.assert_array_equal(expected,actual)
            left=np.asarray(a['vals_nod_var'+str(names.index(key)+1)][c['target_index']])[selected]
            right=np.asarray(b['vals_nod_var'+str(other.index(key)+1)][-1])[selected]
            difference=float(np.max(abs(right-left)))
            scale=float(np.max(abs(left)))
            rows.append(dict(variable=key,maximum_absolute_difference=difference,
                maximum_relative_to_field_peak=difference/max(scale,1e-300)))
        for key in ['pressure_cell']:
            names=list(chartostring(a['name_elem_var'][:])); other=list(chartostring(b['name_elem_var'][:]))
            np.testing.assert_array_equal(a['vals_elem_var'+str(names.index(key)+1)+'eb1'][c['initial_index']],
                b['vals_elem_var'+str(other.index(key)+1)+'eb1'][0])
        ag=list(chartostring(a['name_glo_var'][:])); bg=list(chartostring(b['name_glo_var'][:]))
        for key in ['pressure_gauge',*['amplitudes_'+str(i) for i in range(9)]]:
            assert a['vals_glo_var'][c['initial_index'],ag.index(key)]==b['vals_glo_var'][0,bg.index(key)]
    # The baseline is a numerical identity control, not a looser physical gate.
    baseline=all(r['maximum_relative_to_field_peak']<1e-10 for r in rows)
    if p['quadrature_points_per_axis']==3:
        assert baseline,rows
    output=E/(args.case+'-field-assessment-r1.json'); assert not output.exists()
    output.write_text(json.dumps(dict(scope=__doc__,passed=True,case=args.case,
        all_initial_primary_DOFs_and_scalars_exact=True,actual_coupled_step_completed=True,
        target_field_differences=rows,baseline_target_peak_relative_gate=1e-10,
        baseline_target_agreement=baseline,independent_physical_suite_passed=False,
        full_quadrature_history_convergence_verified=False,
        bindings={str(path):sha(path) for path in [Path(__file__),config_path,run_path,source,target]}),indent=2)+'\n')
    print(output,flush=True)


if __name__=='__main__':
    main()
