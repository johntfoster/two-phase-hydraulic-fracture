"""Compiled loaded circular map versus independent discrete saddle systems.

Algebraic volume anchors isolate the boundary assembly. They are not a solid
material and do not verify fracture or phase transport.
"""
from pathlib import Path
import argparse,csv,hashlib,json,os,re,subprocess,time
import numpy as np
from netCDF4 import Dataset,chartostring
from scipy.sparse.linalg import spsolve
from verify_circular_boundary import matrices as anchor_matrices,generate as anchor_generate
from verify_exterior_loaded_reference import matrices as far_matrices
from circular_mesh import quarter_disk


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--name',required=True)
    parser.add_argument('--app',default='.agent-runtime/loaded-exterior-cohort-r1/moose_app/four_phase_fracture-opt');args=parser.parse_args()
    runtime=Path('.agent-runtime/reference-model/wilson-landis')/args.name
    output=Path('build/reference-model/wilson-landis')/args.name;target=Path('validation/evidence/reference-model')/(args.name+'.json')
    assert not runtime.exists() and not output.exists() and not target.exists();runtime.mkdir(parents=True);output.mkdir(parents=True)
    app=Path(args.app).resolve();library=app.parent/'lib/libfour_phase_fracture-opt.so.0';library_hash=sha(library)
    points,cells,boundary=quarter_disk(runtime/'disk.msh',cells=2,radial_cells=4);n=len(points);records=[]
    for label,modes,B,p,sxx,syy,ranks,threads in [
        ('zero-default',4,0.,0.,0.,0.,1,1),('pressure',4,.45,.001,0.,0.,1,1),
        ('stress',4,.45,.001,.0002,-.0001,1,1),('radial',0,.45,.001,0.,0.,1,1),
        ('stress-thread2',4,.45,.001,.0002,-.0001,1,2),('stress-mpi2',4,.45,.001,.0002,-.0001,2,1)]:
        deck=runtime/(label+'.i');anchor_generate(deck,runtime/'disk.msh',modes)
        text=deck.read_text()
        if label!='zero-default':
            text=text.replace('  [exterior]\n',f'  [exterior]\n    biot_coefficient = {B}\n    remote_pressure = rp\n    remote_total_stress_xx = rxx\n    remote_total_stress_yy = ryy\n')
            functions=''.join(f'  [{name}]\n    type = ParsedFunction\n    expression = \'{value}*(1+.2*t)\'\n  []\n' for name,value in [('rp',p),('rxx',sxx),('ryy',syy)])
            text=text.replace('[Functions]\n','[Functions]\n'+functions)
        deck.write_text(text)
        _,A,load,free,C,S=anchor_matrices(points,cells,boundary,modes)
        E,_,force,_,_=far_matrices(points,cells,boundary,.375,.625,B,p,sxx,syy,16.,modes)
        far=points@E.T;far=np.r_[far[:,0],far[:,1]];traction=np.r_[force[0::2],force[1::2]]
        rhs=load.copy();rhs[:2*n]+=traction;rhs[2*n:]+=C.T@far
        expected=np.zeros_like(rhs);expected[free]=spsolve(A[free][:,free],rhs[free])
        base=output/label;command=[str(app),f'--n-threads={threads}','-i',str(deck),'Outputs/file_base='+str(base)]
        env=dict(os.environ,OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1');env.pop('LD_PRELOAD',None)
        if ranks==1:env['LD_PRELOAD']=str(library)
        else:command=['mpiexec','-n',str(ranks),'env','LD_PRELOAD='+str(library),*command]
        logfile=runtime/(label+'.log');observed={}
        with logfile.open('w') as log:
            child=subprocess.Popen(command,env=env,stdout=log,stderr=subprocess.STDOUT)
            while child.poll() is None:
                for proc in Path('/proc').glob('[0-9]*'):
                    try:
                        argv=proc.joinpath('cmdline').read_bytes().decode().split('\0')
                        if argv[0]!=str(app) or str(deck) not in argv:continue
                        st=proc.joinpath('stat').read_text().split(') ',1)[1].split()
                        paths={str(Path(l.split()[-1]).resolve()) for l in proc.joinpath('maps').read_text().splitlines() if 'libfour_phase_fracture-opt.so' in l}
                        if paths:observed[proc.name]=dict(birth=st[19],libraries={p:sha(p) for p in paths})
                    except (FileNotFoundError,PermissionError,ProcessLookupError):pass
                time.sleep(.02)
        assert child.returncode==0,(label,logfile);assert len(observed)==ranks,observed
        assert all(set(d['libraries'].values())=={library_hash} for d in observed.values())
        with Dataset(base.with_suffix('.e')) as e:
            xy=np.array([e['coordx'][:],e['coordy'][:]]).T;names=list(chartostring(e['name_nod_var'][:]))
            nodal=[np.asarray(e[f'vals_nod_var{names.index(v)+1}'][-1]) for v in ['ux','uy']]
        lookup={tuple(np.round(x,10)):i for i,x in enumerate(xy)};order=[lookup[tuple(np.round(x,10))] for x in points]
        with base.with_suffix('.csv').open() as f:row=list(csv.DictReader(f))[-1]
        c=np.array([float(row['modal_'+str(i)]) for i in range(1+2*modes)]);u=np.r_[nodal[0][order],nodal[1][order]];actual=np.r_[u,c]
        error=float(np.max(abs(actual-expected)));residual=float(np.max(abs((A@actual-rhs)[free])))
        field_power=u@(C@c-traction);power_reference=c@S@c+c@C.T@far-u@traction
        work_error=float(abs(field_power-power_reference)/max(abs(field_power),1e-20))
        ratios=[float(v) for v in re.findall(r'\|\|J - Jfd\|\|_F/\|\|J\|\|_F\s*=\s*([0-9.eE+-]+)',logfile.read_text())]
        assert error<2e-9 and residual<2e-9 and work_error<2e-9,(label,error,residual,work_error)
        assert ratios and max(ratios)<2e-6,(label,ratios)
        wrong=np.zeros_like(rhs);wrong[free]=spsolve(A[free][:,free],load[free])
        omitted=float(np.max(abs(wrong-expected)))
        if label!='zero-default':assert omitted>1e-6,omitted
        record=dict(case=label,modes=modes,pressure=p,remote_stress=[sxx,syy],B=B,ranks=ranks,threads=threads,
            maximum_solution_defect=error,maximum_independent_residual=residual,loaded_work_relative_defect=work_error,
            Jacobian_Frobenius_ratios=ratios,omitted_loading_solution_defect=omitted,actual_processes=observed,command=command,
            bindings={str(p):sha(p) for p in [deck,logfile,base.with_suffix('.e'),base.with_suffix('.csv')]})
        records.append(record);print(label,error,residual,work_error,max(ratios),flush=True)
    assert sha(library)==library_hash
    paths=[Path(__file__),Path(__file__).with_name('verify_circular_boundary.py'),Path(__file__).with_name('verify_exterior_loaded_reference.py'),Path(__file__).with_name('verify_circular_exterior.py'),Path(__file__).with_name('circular_mesh.py'),runtime/'disk.msh',library]
    target.write_text(json.dumps(dict(scope=__doc__,passed=True,cases=records,library_sha256=library_hash,app=str(app),
        authority=['eq:active-exterior-loaded-functional','eq:active-exterior-loaded-modal-row','eq:active-exterior-loaded-field-row','eq:active-exterior-loaded-power'],
        bindings={str(p):sha(p) for p in paths}),indent=2)+'\n');print(target)


if __name__=='__main__':main()
