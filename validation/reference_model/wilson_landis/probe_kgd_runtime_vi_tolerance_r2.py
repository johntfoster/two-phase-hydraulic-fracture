"""Read the actual PETSc VI tolerance before any Newton update.

Replay the solved increment's exact input and native source with outputs
disabled. Stop each separately launched diagnostic rank at entry to PETSc's
inactive-norm routine, read the tolerance, then terminate the diagnostic.
No accepted timestep or production process is changed.
"""
from pathlib import Path
import json,os,re,subprocess,sys,time
from verify_kgd_bracket_prefix import checked,sha
from compare_joint_startup_scales import section

def main():
    os.sched_setaffinity(0,{8,9,12,13});E=Path('validation/evidence/reference-model');case='KGD-main-predictor-active1e-12-one-step-r1';rp=E/(case+'.json');run=checked(rp);assert run['exit_code']==0 and run['all_ranks_library_verified'];root=Path('.agent-runtime/reference-model/wilson-landis/KGD-runtime-VI-tolerance-r2').resolve();root.mkdir(exist_ok=False)
    prefix=Path(sys.prefix);header=prefix/'petsc/include/petsc/private/snesimpl.h';c=root/'offset.c';c.write_text('#include <stddef.h>\n#include <stdio.h>\n#include <petsc/private/snesimpl.h>\nint main(void){printf("%zu %zu\\n",offsetof(struct _p_SNES,vizerotolerance),sizeof(PetscReal));return 0;}\n')
    binary=root/'offset';compile_log=root/'compile.log'
    with compile_log.open('x') as f:compile_result=subprocess.run([str(prefix/'bin/mpicc'),'-I'+str(prefix/'petsc/include'),str(c),'-o',str(binary)],stdout=f,stderr=subprocess.STDOUT,timeout=60,env=dict(os.environ,PATH=str(prefix/'bin')+os.pathsep+os.environ['PATH']))
    assert compile_result.returncode==0;offset,size=map(int,subprocess.check_output([str(binary)],text=True).split());assert size==8
    original=Path(run['command'][run['command'].index('-i')+1]);before=original.read_text();old=section(before,'Outputs');after=before.replace(old,'[Outputs]\n  csv = false\n  exodus = false\n  checkpoint = false\n[]\n');assert after.replace(section(after,'Outputs'),old)==before;deck=root/'probe.i';deck.write_text(after)
    checkpoint=run['command'][run['command'].index('--recover')+1];app=Path(run['parameters']['app']);script=root/'probe.gdb'
    code="""set pagination off
set confirm off
set debuginfod enabled off
set startup-with-shell off
start
break *SNESVIComputeInactiveSetFnorm
continue
python
import gdb, os, json, pathlib, time, hashlib
root=pathlib.Path(ROOT)
rank=int(os.environ['OMPI_COMM_WORLD_RANK'])
pid=gdb.selected_inferior().pid
value=float(gdb.parse_and_eval('*(double*)($rdi + OFFSET)'))
paths={line.split()[-1] for line in pathlib.Path('/proc',str(pid),'maps').read_text().splitlines() if 'libfour_phase_fracture-opt.so.' in line or '/libpetsc.so.' in line}
record=dict(rank=rank,inferior_pid=pid,actual_vi_zero_tolerance=value,libraries={p:hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest() for p in paths})
out=root/('rank-'+str(rank)+'.json');temp=out.with_suffix('.tmp');temp.write_text(json.dumps(record,indent=2)+'\\n');temp.replace(out)
started=time.time()
while not all((root/('rank-'+str(i)+'.json')).exists() for i in range(4)):
    if time.time()-started>30:raise RuntimeError('Diagnostic rank observation timeout')
    time.sleep(.05)
print('RUNTIME_VI_TOLERANCE '+str(rank)+' '+repr(value))
end
kill
quit
""".replace('ROOT',repr(str(root))).replace('OFFSET',str(offset));script.write_text(code)
    command=[str(prefix/'bin/mpiexec'),'--bind-to','none','-n','4','/usr/bin/gdb','--batch','--quiet','-x',str(script),'--args',str(app),'--n-threads=1','-i',str(deck),'--recover',checkpoint];log=root/'probe.log';started=time.time()
    with log.open('x') as f:result=subprocess.run(command,stdout=f,stderr=subprocess.STDOUT,timeout=120,env=dict(os.environ,OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1'))
    ranks=[json.loads((root/('rank-'+str(i)+'.json')).read_text()) for i in range(4)];assert all(r['actual_vi_zero_tolerance']==1e-12 for r in ranks)
    assert all(run['library_sha256'] in r['libraries'].values() for r in ranks)
    paths=[Path(__file__),rp,header,c,binary,compile_log,original,deck,script,log,*[root/('rank-'+str(i)+'.json') for i in range(4)]]
    record=dict(scope=__doc__,passed=True,actual_vi_zero_tolerance=1e-12,all_four_ranks_observed=True,stopped_at_function_entry_before_first_Newton_update=True,no_accepted_increment_created=True,actual_diagnostic_exit_code=result.returncode,diagnostic_termination_intentional=True,elapsed_seconds=time.time()-started,struct_field_offset=offset,PetscReal_bytes=size,ranks=ranks,bindings={str(p):sha(p) for p in paths})
    out=E/'KGD-runtime-VI-tolerance-r2.json';assert not out.exists();out.write_text(json.dumps(record,indent=2)+'\n');print(out)

if __name__=='__main__':main()
