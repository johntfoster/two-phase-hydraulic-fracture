"""Consolidate audited closed-core refinements and plot labeled reference comparisons."""
from pathlib import Path
import argparse
import hashlib
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from verify_core_flood import read
from capillary_matrix_redistribution import CURVATURE,DIFFUSIVITY


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--name',required=True)
    a=parser.parse_args();E=Path('validation/evidence/reference-model');output=E/(a.name+'.json');assert not output.exists()
    sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    paths=[Path(__file__),Path(__file__).with_name('verify_core_flood.py'),Path(__file__).with_name('capillary_matrix_redistribution.py')]
    records=[];libraries=set();fields=[]
    for n in [16,32,64]:
        case=f'physical-grain-capillary-redistribution-n{n}-r1'
        run_path=E/(case+'.json');audit_path=E/f'physical-grain-capillary-redistribution-n{n}-audit-r2.json'
        material_path=E/f'physical-grain-capillary-redistribution-n{n}-material-r1.json'
        run=json.loads(run_path.read_text());audit=json.loads(audit_path.read_text());material=json.loads(material_path.read_text())
        assert run['exit_code']==0 and run['all_ranks_library_verified'] and audit['passed'] and material['passed']
        for record in [run,audit,material]:
            for p,digest in record['bindings'].items():assert sha(p)==digest,p
        libraries.add(run['library_sha256']);paths += [run_path,audit_path,material_path]
        records.append(dict(case=case,cells=n,dt=run['parameters']['dt'],steps=audit['steps'],errors=audit['errors_at_final_time'],
            phase_mass_defects=audit['phase_mass_defects'],relative_energy_work_defect=audit['maximum_relative_closed_energy_work_defect'],
            relative_stored_energy_error=material['maximum_relative_stored_energy_error'],
            entropy_residual_reconstruction_error=material['maximum_entropy_residual_reconstruction_error'],
            pore_fraction_bounds=material['current_pore_fraction_bounds_from_cell_load_extrema'],
            raw_saturation_bounds=audit['raw_saturation_bounds'],maximum_entropy_viscosity=audit['maximum_entropy_viscosity']))
        fields.append(read(Path('build/reference-model')/case))
    assert len(libraries)==1
    for first,second in zip(records,records[1:]):
        assert all(second['errors'][k]<first['errors'][k] for k in first['errors'])
    plt.rcParams.update({'font.size':11,'axes.titlesize':10,'axes.labelsize':11,'xtick.labelsize':10,'ytick.labelsize':10})
    fig,axes=plt.subplots(1,3,figsize=(9,3.3),constrained_layout=True)
    colors=['#4c78a8','#f58518','#54a24b']
    for record,data,color in zip(records,fields,colors):
        times,edges,state,rows=data
        for e,(left,right) in enumerate(edges):
            axes[0].plot([left,right],state['S'][-1,e,[0,-1]],color=color,lw=1,
                         label=f"{record['cells']} cells" if e==0 else None)
    x=np.linspace(0,1,501);t=float(fields[-1][0][-1]);amplitude=.1*np.exp(-DIFFUSIVITY*np.pi**2*t)
    axes[0].plot(x,.5+amplitude*np.cos(np.pi*x),'k--',lw=1.5,label='Diffusion reference')
    axes[0].set(xlabel='Position',ylabel='Gas saturation',title='(a) Capillary redistribution')
    axes[0].legend(fontsize=8,loc='upper right')
    times,edges,state,rows=fields[-1];z=np.linspace(-1,1,15)
    N=np.column_stack((z*(z-1)/2,1-z*z,z*(z+1)/2))
    for phase,color,label in [('g','#b279a2','Gas'),('w','#4c78a8','Water')]:
        for e,(left,right) in enumerate(edges):
            axes[1].plot(left+(right-left)*(z+1)/2,N@state['q'+phase][-1,e],color=color,lw=1,
                         label=label+' (64 cells)' if e==0 else None)
    exactq=CURVATURE/2*np.pi*amplitude*np.sin(np.pi*x)
    axes[1].plot(x,exactq,'k--',lw=1.2,label='Reference (both signs)')
    axes[1].plot(x,-exactq,'k--',lw=1.2)
    axes[1].set(xlabel='Position',ylabel='Phase volume flux',title='(b) Counterflow at zero total flux')
    axes[1].legend(fontsize=8,loc='center')
    h=1/np.array([r['cells'] for r in records]);errors=np.array([r['errors']['saturation_L1'] for r in records])
    axes[2].loglog(h,errors,'o-',label='Saturation L1 error')
    axes[2].loglog(h,errors[-1]*h/h[-1],'k--',label='O(h) guide')
    axes[2].set(xlabel='Cell spacing',ylabel='Error',title='(c) Joint mesh/time refinement')
    axes[2].set_xticks(h)
    axes[2].set_xticklabels(['1/16','1/32','1/64'])
    axes[2].xaxis.set_minor_locator(matplotlib.ticker.NullLocator())
    axes[2].legend(fontsize=9)
    for ax in axes:ax.grid(alpha=.25)
    fig.suptitle(f'Closed matrix; constant phase mobilities; time {t:g}',fontsize=11)
    base=Path('build/reference-model')/a.name
    assert not base.with_suffix('.pdf').exists()
    fig.savefig(base.with_suffix('.pdf'));fig.savefig(base.with_suffix('.png'),dpi=160);plt.close(fig)
    artifacts={str(base.with_suffix(ext)):sha(base.with_suffix(ext)) for ext in ['.pdf','.png']}
    output.write_text(json.dumps(dict(passed=True,scope=__doc__,records=records,library_sha256=libraries.pop(),
        joint_mesh_time_convergence_verified=True,spatial_order_isolated=False,
        constant_mobility_capillary_matrix_only=True,compressible_capillary_or_fracture_verified=False,
        artifacts=artifacts,bindings={str(p):sha(p) for p in paths}),indent=2)+'\n')
    print(output,[(r['cells'],r['errors']['saturation_L1']) for r in records],flush=True)


if __name__=='__main__':
    main()
