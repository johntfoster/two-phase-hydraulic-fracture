"""Source-normalized mechanical pressure peak after closed history/domain/work gates.

An endpoint maximum remains a lower bound on any later peak. Plot the fixed
damage probe and profiles separately from injected-volume KGD comparisons.
"""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
from netCDF4 import Dataset,chartostring
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from verify_explicit_circular_native_history import fields


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case');parser.add_argument('--name',required=True)
    for gate in ['history','domain','work']:parser.add_argument('--'+gate+'-gate',required=True)
    a=parser.parse_args();E=Path('validation/evidence/reference-model');out=E/(a.name+'.json');assert not out.exists()
    sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    receipt=E/(a.case+'.json');run=json.loads(receipt.read_text());p=run['parameters']
    assert run['exit_code']==0 and run['all_ranks_library_verified']
    assert p['stage']=='opening_control_loading' and p['beta_s']==0
    paths=[Path(__file__),receipt,Path(__file__).with_name('verify_explicit_circular_native_history.py')]
    for r in [run]:
        for path,digest in r['bindings'].items():assert sha(path)==digest,path
    gates={}
    for kind in ['history','domain','work']:
        path=E/(getattr(a,kind+'_gate')+'.json');r=json.loads(path.read_text())
        assert r['passed'] and r['case']==a.case,kind
        for source,digest in r['bindings'].items():assert sha(source)==digest,source
        gates[kind]=r;paths.append(path)
    base=Path('build/reference-model/wilson-landis')/a.case
    points,conn,nod,modal,times=fields(base.with_suffix('.e'))
    with Dataset(base.with_suffix('.e')) as f:
        names=list(chartostring(f['name_glo_var'][:]))
        values=np.asarray(f['vals_glo_var'][:]);pressure=values[:,names.index('pressure_load')]
        opening=values[:,names.index('opening_probe')];probe=values[:,names.index('tip_phase')]
    assert len(times)>1 and np.all(np.diff(times)>0) and np.all(np.isfinite(pressure))
    peak=int(np.argmax(pressure));ell0=p['ell_s']/2
    young=9*p['K']*p['G']/(3*p['K']+p['G']);poisson=(3*p['K']-2*p['G'])/(2*(3*p['K']+p['G']))
    plane=young/(1-poisson**2);sigma=np.sqrt(plane*p['Gc']/ell0)
    lefm=np.sqrt(plane*p['Gc']/(np.pi*p['half_length']))
    post_drop=float((pressure[peak]-np.min(pressure[peak+1:]))/pressure[peak]) if peak<len(times)-1 and pressure[peak]>0 else 0.
    growth=float(probe[-1]-probe[0])
    reversal=bool(0<peak<len(times)-1 and post_drop>1e-4 and growth>.02)
    boundary=np.flatnonzero(abs(np.linalg.norm(points,axis=1)-p['radius'])<1e-8)
    assert len(boundary)>0
    outer=[float(np.max(nod['d'][k,boundary])) for k in [0,peak,-1]]
    minimum_pore=min(min(r['minimum_pore_fraction'].values()) for r in gates['domain']['records'])
    source=Path('references/data/wilson-landis-published-curves/fig5-onset.csv')
    pdf=Path('references/pdfs/wilson-landis-2016-phase-field-modeling-hydraulic-fracture-journal.pdf')
    note=Path('references/notes/wilson-landis-figure5-normalization-20261207.md')
    published=np.genfromtxt(source,names=True,delimiter=',');paths += [source,pdf,note,base.with_suffix('.e')]
    plt.rcParams.update({'font.size':10,'axes.titlesize':10,'legend.fontsize':8})
    fig,axes=plt.subplots(1,3,figsize=(10.5,4.5),constrained_layout=True)
    axes[0].plot((opening-opening[0])/(sigma*ell0/plane),pressure/sigma,'o-',ms=2)
    axes[0].plot((opening[peak]-opening[0])/(sigma*ell0/plane),pressure[peak]/sigma,
                 'rx' if reversal else 'r^',ms=7)
    axes[0].set(xlabel=r'Control displacement $\Delta u_c E^\prime/(\sigma_0\ell_0)$',ylabel=r'$p/\sigma_0$',title='(a) Mechanical opening control')
    vertices=np.unique(conn[:,:4]);axis=vertices[abs(points[vertices,1])<1e-12];axis=axis[np.argsort(points[axis,0])]
    for k,label in [(0,'Prepared'),(peak,'Maximum pressure'),(len(times)-1,'Final')]:
        axes[1].plot(points[axis,0]/ell0,nod['d'][k,axis],label=label)
    axes[1].set(xlabel=r'$X_1/\ell_0$',ylabel=r'Damage $\alpha$',xlim=(0,min(p['radius'],p['half_length']+10)/ell0),title='(b) Along-axis damage profiles')
    axes[1].legend()
    lengths=np.geomspace(3,220,301)
    axes[2].loglog(lengths,1/np.sqrt(np.pi*lengths),'k--',label='LEFM, source Eq. (4.10)')
    axes[2].errorbar(published['half_length'],published['pressure_over_sigma0'],
        yerr=published['half_marker_height'],fmt='.',color='.5',label='Published markers')
    axes[2].plot(p['half_length']/ell0,pressure[peak]/sigma,'rx' if reversal else 'r^',
        label='Coarse numerical peak' if reversal else 'Maximum reached; peak unverified')
    axes[2].set(xlabel=r'Initial half-length $a/\ell_0$',ylabel=r'$p/\sigma_0$',title='(c) Source critical-pressure reference')
    axes[2].legend(fontsize=7,loc='upper center',bbox_to_anchor=(.5,-.25))
    for ax in axes:ax.grid(alpha=.25)
    fig.suptitle(f"Current finite material; a={p['half_length']:g}, h={p['spacing']:g}, R={p['radius']:g}, modes={p['modes']}",fontsize=11)
    artifact=base.with_name(a.name).with_suffix('.pdf');assert not artifact.exists();fig.savefig(artifact,bbox_inches='tight');plt.close(fig)
    record=dict(scope=__doc__,case=a.case,history_domain_work_passed=True,
        pressure_reversal_with_damage_growth=reversal,maximum_pressure=float(pressure[peak]),
        maximum_pressure_time=float(times[peak]),maximum_pressure_index=peak,
        maximum_pressure_over_sigma0=float(pressure[peak]/sigma),maximum_pressure_over_LEFM=float(pressure[peak]/lefm),
        LEFM_pressure=float(lefm),sigma0=float(sigma),young_modulus=float(young),poisson_ratio=float(poisson),plane_strain_modulus=float(plane),
        control_displacement_scale=float(sigma*ell0/plane),ell0=ell0,mixture_reference_toughness=p['Gc'],source_PDF_page=19,source_equation='4.10',
        source_mesh_spacing_over_ell0=.2,executed_spacing_over_ell0=p['spacing']/ell0,
        source_sqrt_Gc_over_E_ell0=.001,executed_sqrt_Gc_over_E_ell0=float(np.sqrt(p['Gc']/(young*ell0))),
        relative_post_maximum_pressure_drop=post_drop,fixed_probe_damage_growth=growth,
        outer_boundary_damage_initial_maxpressure_final=outer,minimum_sampled_pore_fraction=minimum_pore,
        source_marker_at_executed_half_length=False if p['half_length']/ell0<published['half_length'].min() else None,
        complete_figure5_recovery=False,mesh_load_quadrature_and_exterior_convergence_verified=False,
        fluid_transport_or_injected_volume_solved=False,artifact=str(artifact),artifact_sha256=sha(artifact),
        bindings={str(path):sha(path) for path in paths})
    out.write_text(json.dumps(record,indent=2)+'\n');print(out,'numerical pressure reversal',reversal,'maximum / LEFM',pressure[peak]/lefm,flush=True)


if __name__=='__main__':
    main()
