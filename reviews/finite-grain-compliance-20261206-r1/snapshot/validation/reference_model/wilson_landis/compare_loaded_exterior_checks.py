"""Labeled finite-pressure limits and coupled prescribed-exterior controls."""
from pathlib import Path
import argparse,hashlib,json
import numpy as np
from netCDF4 import Dataset,chartostring
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from compare_circular_moving_controls import moving_fields
from circular_mesh import quarter_disk


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def physical_fields(record):
    path=next(Path(p) for p in record['bindings'] if p.endswith('.e'))
    with Dataset(path) as e:
        xy=np.array([e['coordx'][:],e['coordy'][:]]).T;names=list(chartostring(e['name_nod_var'][:]));order=np.lexsort((xy[:,1],xy[:,0]))
        data=np.array([e[f'vals_nod_var{names.index(v)+1}'][-1] for v in ['ux','uy','pw','sg','d']]).T
    return xy[order],data[order]


def total_trace_modes(case,data,mesh_path):
    E=Path('validation/evidence/reference-model');receipt=json.loads((E/(case+'.json')).read_text())
    n=receipt['parameters']['cells'];points,cells,boundary=quarter_disk(mesh_path,cells=n,radial_cells=2*n)
    source=next(f for f in receipt['bindings'] if f.endswith('/disk.msh'));assert sha(source)==sha(mesh_path)
    q,w=np.polynomial.legendre.leggauss(5);moments=np.zeros(9)
    for tag,ids1 in boundary:
        if tag!=4:continue
        ids=np.array(ids1)-1;xy=points[ids]
        u=np.array([[data['u'+a,tuple(np.round(point,10))][-1] for a in ['x','y']] for point in xy])
        for z,weight in zip(q,w):
            N=np.array([z*(z-1)/2,z*(z+1)/2,1-z*z]);tangent=np.array([z-.5,z+.5,-2*z])@xy;position=N@xy
            r=np.linalg.norm(position);er=position/r;et=np.array([-er[1],er[0]]);theta=np.arctan2(position[1],position[0])
            H=np.zeros((2,9));H[:,0]=er
            for h in range(4):
                k=2*(h+1);H[:,1+2*h]=er*np.cos(k*theta);H[:,2+2*h]=et*np.sin(k*theta)
            measure=weight*16*np.linalg.det(np.array([position,tangent]))/(r*r)
            moments+=measure*(H.T@(N@u))
    L=np.full(9,np.pi*16/4);L[0]*=2
    return moments/L


def main():
    p=argparse.ArgumentParser();p.add_argument('--name',required=True);a=p.parse_args()
    E=Path('validation/evidence/reference-model');out=E/(a.name+'.json');artifact=Path('build/reference-model/wilson-landis')/(a.name+'.pdf')
    assert not out.exists() and not artifact.exists()
    fp=E/'loaded-finite-patch-series-r1.json';finite=json.loads(fp.read_text());assert finite['passed'] and not finite['preflight_only']
    assert all(sha(p)==h for p,h in finite['bindings'].items())
    for r in finite['cases']:assert all(sha(p)==h for p,h in r['bindings'].items())
    serial=next(r for r in finite['cases'] if r['two_solids'] and r['core_subdivisions']==2 and r['pressure']==.002 and r['ranks']==1)
    parallel=next(r for r in finite['cases'] if r['ranks']==2);x0,f0=physical_fields(serial);x1,f1=physical_fields(parallel)
    assert np.max(abs(x0-x1))<1e-12
    finite_MPI=float(np.max(abs(f0-f1)));assert finite_MPI<2e-10,finite_MPI
    cases=['circular-prescribed-exterior-n2-r1','circular-prescribed-exterior-n2-mpi2-r1','circular-prescribed-exterior-n2-halfstep-r1']
    balance_names=['circular-prescribed-exterior-n2-balance-r1','circular-prescribed-exterior-n2-mpi2-balance-r1','circular-prescribed-exterior-n2-halfstep-balance-r1']
    balances=[];bindings={str(fp):sha(fp)}
    for case,name in zip(cases,balance_names):
        path=E/(name+'.json');d=json.loads(path.read_text());assert d['passed'] and d['case']==case
        assert all(sha(p)==h for p,h in d['bindings'].items());balances.append(d);bindings[str(path)]=sha(path)
    data0,t0=moving_fields(cases[0]);data1,t1=moving_fields(cases[1]);assert data0.keys()==data1.keys() and np.max(abs(t0-t1))<1e-12
    coupled_MPI=max(float(np.max(abs(data1[k]-data0[k]))/max(1.,np.max(abs(data0[k])))) for k in data0);assert coupled_MPI<2e-9,coupled_MPI
    fine,tf=moving_fields(cases[2]);endpoint={}
    runtime=Path('.agent-runtime/reference-model/wilson-landis')/a.name;assert not runtime.exists();runtime.mkdir(parents=True)
    coarse_total=total_trace_modes(cases[0],data0,runtime/'coarse.msh');fine_total=total_trace_modes(cases[2],fine,runtime/'halfstep.msh');total_endpoint={}
    for mode in [0,1,2]:
        key=('modal_'+str(mode),());coarse=float(data0[key][-1]);refined=float(fine[key][-1])
        endpoint['modal_'+str(mode)]=dict(coarse=coarse,half_step=refined,relative_change=(refined-coarse)/coarse)
        total_endpoint['modal_'+str(mode)]=dict(coarse=float(coarse_total[mode]),half_step=float(fine_total[mode]),relative_change=float((fine_total[mode]-coarse_total[mode])/coarse_total[mode]))
        assert abs((fine_total[mode]-coarse_total[mode])-(refined-coarse))<2e-12
    fig,axes=plt.subplots(1,2,figsize=(10,5.3));fig.subplots_adjust(bottom=.29,wspace=.4)
    for two,label in [(False,'A / water'),(True,'A+B / gas+water')]:
        seq=sorted([r for r in finite['cases'] if r['two_solids']==two and r['core_subdivisions']==2 and r['ranks']==1],key=lambda r:r['pressure'])
        axes[0].loglog([r['pressure'] for r in seq],[100*r['checks']['finite_to_linear_relative_difference'] for r in seq],'o-',label=label)
        seq=sorted([r for r in finite['cases'] if r['two_solids']==two and r['pressure']==.002 and r['ranks']==1],key=lambda r:r['core_subdivisions'])
        axes[1].loglog([r['core_subdivisions'] for r in seq],[r['checks']['affine_finite_reference_relative_field_error'] for r in seq],'o-',label=label)
    axes[0].set(title='(a) Finite response approaches the linear tangent',xlabel='Equivalent pressure (code units)',ylabel='Finite-to-linear dilation difference (%)')
    axes[1].set(title='(b) Curved-mesh control at pressure 0.002',xlabel='Core subdivisions per side',ylabel='Relative displacement error')
    for ax in axes:ax.grid(alpha=.25);ax.legend(fontsize=8);ax.minorticks_off()
    axes[0].set_xticks([.001,.002,.004],labels=['0.001','0.002','0.004']);axes[1].set_xticks([2,4],labels=['2','4'])
    fig.suptitle('Pressure-loaded finite-material exterior checks')
    fig.text(.5,.045,'Same finite constituent law; parent phase-volume weights; fixed intact damage and prescribed pressure.\n'
        'Pressure patches do not solve fluid mass. The separate coupled exterior-ramp cases solve both EG phase masses.\n'
        'Panel (b) uses the nonlinear uniform-dilation solution on an ideal circle as its reference.\n'
        'The small-pressure and mesh controls are verification evidence, not a Wilson-Landis propagation comparison.',ha='center',fontsize=8)
    fig.savefig(artifact);plt.close(fig)
    bindings[str(runtime/'coarse.msh')]=sha(runtime/'coarse.msh');bindings[str(runtime/'halfstep.msh')]=sha(runtime/'halfstep.msh');bindings[str(Path(__file__).with_name('circular_mesh.py'))]=sha(Path(__file__).with_name('circular_mesh.py'));bindings[str(Path(__file__))]=sha(__file__);bindings[str(Path(__file__).with_name('compare_circular_moving_controls.py'))]=sha(Path(__file__).with_name('compare_circular_moving_controls.py'))
    out.write_text(json.dumps(dict(scope=__doc__,passed=True,finite_patch_MPI_maximum_field_defect=finite_MPI,
        coupled_MPI_maximum_scaled_field_defect=coupled_MPI,finite_pressure_cases=9,
        maximum_finite_virtual_work_relative_defect=max(r['checks']['relative_virtual_work_defect'] for r in finite['cases']),
        finite_to_linear_limits={label:[r['checks']['finite_to_linear_relative_difference'] for r in sorted([r for r in finite['cases'] if r['two_solids']==two and r['core_subdivisions']==2 and r['ranks']==1],key=lambda r:-r['pressure'])] for two,label in [(False,'A-water'),(True,'AB-gas-water')]},
        coupled_half_step_perturbation_mode_changes=endpoint,coupled_half_step_total_displacement_mode_changes=total_endpoint,
        maximum_coupled_energy_balance_defect=max(d['maximum_combined_energy_balance_defect'] for d in balances),
        minimum_omitted_far_motion_energy_defect=min(r['omitted_far_motion_energy_defect'] for d in balances for r in d['records']),
        minimum_omitted_remote_stress_energy_defect=min(r['omitted_remote_stress_energy_defect'] for d in balances for r in d['records']),
        interpretation='Finite patches verify pressure-transform mechanical work and approach to the linear reference. Coupled ramps verify phase ledgers and prescribed-load power. Total displacement moments and decaying perturbation coefficients are reported separately. Temporal/source/radius/mode convergence remain separate.',
        bindings=bindings,artifact=str(artifact),artifact_sha256=sha(artifact)),indent=2)+'\n')
    print(out,finite_MPI,coupled_MPI,endpoint)


if __name__=='__main__':main()
