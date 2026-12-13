"""Compare audited h=1 merger fields at common startup time and positions."""
from pathlib import Path
import hashlib
import json
import sys
import numpy as np
from netCDF4 import Dataset,chartostring
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from verify_fracture_transport import shapes


def digest(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    E=Path('validation/evidence/reference-model')
    names=['merger-printed-fixedband1-h1-Eprime-storagewide-serial-preflight',
           'merger-printed-storagewide-h1-Eprime-mpi2-preflight']
    time=.001;bindings={};records=[];original=None;library=None
    xs=[0.,.5,1.,2.,4.,8.,10.,12.,16.,20.]
    ys=[0.,.25,.5,.75,1.,1.5,2.,3.,4.]
    for name in names:
        files=[E/(name+'.json'),E/(name+'-mass-power.json'),E/(name+'-admissibility-all-states.json')]
        run,mass,pore=[json.loads(p.read_text()) for p in files];p=run['parameters']
        assert run['exit_code']==0 and run['all_rank_library_bindings_validated'] and run['library_unchanged_during_run']
        assert mass['execution_receipt_sha256']==digest(files[0]) and mass['maximum_element_mass_rate_defect']<3e-8
        assert pore['all_accepted_states_included']
        minimum=min(v['pore_fraction'] for row in pore['history'] for v in row['minimum_pore_by_entity'].values());assert minimum>0
        fields=Path('build/reference-model/wilson-landis')/(name+'.e')
        assert mass['exodus_sha256']==digest(fields)==pore['sha256'][str(fields)]
        physical={k:v for k,v in p.items() if k not in ['actual_x_widths','actual_y_widths','mpi_ranks','starter_band_half_width','end']}
        if original is None:original,library=physical,run['library_sha256']
        assert original==physical and library==run['library_sha256'] and p['spacing']==1.
        with Dataset(fields) as f:
            times=np.asarray(f['time_whole'][:]);frames=np.flatnonzero(abs(times-time)<1e-13);assert len(frames)==1;frame=int(frames[0])
            assert frame==1 and abs(times[0])<1e-14
            conn=np.asarray(f['connect1'][:])-1;xy=np.array([f['coordx'][:],f['coordy'][:]]).T[conn]
            nn=list(chartostring(f['name_nod_var'][:]));en=list(chartostring(f['name_elem_var'][:]))
            nod={n:np.asarray(f[f'vals_nod_var{nn.index(n)+1}'][frame])[conn] for n in ['pw','uy','d']}
            cell=np.asarray(f[f'vals_elem_var{en.index("pressure_cell")+1}eb1'][frame])
        low,high=xy[:,:4].min(axis=1),xy[:,:4].max(axis=1)
        def trace(point):
            point=np.array(point);selected=np.flatnonzero(np.all((point>=low-1e-10)&(point<=high+1e-10),axis=1));assert len(selected)
            position=2*(point-low[selected])/(high[selected]-low[selected])-1
            cg=[];opening=[];damage=[];total=[]
            for e,(x,y) in zip(selected,position):
                N,_,L,_=shapes(x,y,2.)
                cg.append(L@nod['pw'][e,:4]);total.append(cg[-1]+cell[e])
                opening.append(2*(N@nod['uy'][e]));damage.append(L@nod['d'][e,:4])
            assert np.ptp(cg)<1e-12 and np.ptp(opening)<1e-12 and np.ptp(damage)<1e-12
            return dict(position=point.tolist(),pressure_over_sigma0=float(np.mean(total)/p['sigma0']),
                pressure_one_sided_range=(np.array([min(total),max(total)])/p['sigma0']).tolist(),
                full_opening=float(np.mean(opening)),damage=float(np.mean(damage)),incident_cells=len(selected))
        xtraces=[trace([x,0.]) for x in xs];ytraces=[trace([0.,y]) for y in ys]
        rows=[row for row in run['history'] if abs(float(row['time'])-time)<1e-13];assert len(rows)==1;row=rows[0]
        reported=(float(row['pressure_continuous'])+float(row['pressure_enrichment']))/p['sigma0']
        assert abs(xtraces[0]['pressure_over_sigma0']-reported)<1e-12
        seed_opening=trace([0.,p['starter_band_half_width']])['full_opening']
        assert abs(seed_opening-2*float(row['half_opening']))<1e-12
        records.append(dict(case=name,seed_half_width=p['starter_band_half_width'],spacing=p['spacing'],
            actual_x_widths=p['actual_x_widths'],actual_y_widths=p['actual_y_widths'],cells=len(conn),ranks=p.get('mpi_ranks',1),
            time=time,inlet_pressure_over_sigma0=reported,x_traces=xtraces,y_traces=ytraces,
            full_opening_at_common_position_0_1=trace([0.,1.])['full_opening'],
            reported_full_opening_at_seed_edge=seed_opening,seed_edge_position=[0.,p['starter_band_half_width']],
            minimum_sampled_pore_fraction=minimum,maximum_global_mass_defect=mass['maximum_global_mass_defect'],
            maximum_cell_mass_rate_defect=mass['maximum_element_mass_rate_defect']))
        for file in files+[fields]:bindings[str(file)]=digest(file)
    changes=dict(relative_inlet_pressure=records[1]['inlet_pressure_over_sigma0']/records[0]['inlet_pressure_over_sigma0']-1,
        relative_full_opening_at_common_position_0_1=records[1]['full_opening_at_common_position_0_1']/records[0]['full_opening_at_common_position_0_1']-1)
    fig,axes=plt.subplots(2,2,figsize=(10.5,7.3),layout='constrained')
    for r in records:
        label=f"Seed half-width {r['seed_half_width']:g}; {r['cells']} cells"
        axes[0,0].plot(xs,[t['pressure_over_sigma0'] for t in r['x_traces']],'.-',label=label)
        axes[0,1].plot(ys,[t['pressure_over_sigma0'] for t in r['y_traces']],'.-',label=label)
        axes[1,0].plot(ys,[t['full_opening'] for t in r['y_traces']],'.-',label=label)
        axes[1,1].plot(ys,[t['damage'] for t in r['y_traces']],'.-',label=label)
    axes[0,0].set(title='(a) Pressure along the crack axis',xlabel='x / ell0 at y = 0',ylabel='Pressure / sigma0')
    axes[0,1].set(title='(b) Pressure normal to the crack',xlabel='y / ell0 at x = 0',ylabel='Pressure / sigma0')
    axes[1,0].set(title='(c) Displacement at common positions',xlabel='y / ell0 at x = 0',ylabel='2 uy / ell0')
    axes[1,0].ticklabel_format(axis='y',style='sci',scilimits=(0,0))
    axes[1,1].set(title='(d) Damage at common positions',xlabel='y / ell0 at x = 0',ylabel='Damage')
    for ax in axes.flat:ax.grid(alpha=.2);ax.legend(fontsize=8)
    fig.suptitle('Figure9 startup diagnostic: same nominal h = 1, two seed prescriptions, volume 0.001')
    fig.supxlabel('Same finite law, material, boundaries, initial step, EG pressure, Q2 displacement and frozen library.\n'
        'Seed width changes the actual grid, damage support and original opening probe; MPI count also differs.\n'
        'Complete mass/work and sampled pore audits pass. This is not an isolated seed effect, mesh convergence or source-curve reproduction.',fontsize=8)
    artifact=Path('build/reference-model/wilson-landis/figure-09-h1-seed-geometry-startup-labeled.pdf')
    output=E/(artifact.stem+'.json');assert not artifact.exists() and not output.exists()
    fig.savefig(artifact);plt.close(fig)
    bindings[str(Path(__file__))]=digest(__file__)
    bindings[str(Path(__file__).parents[1]/'verify_fracture_transport.py')]=digest(Path(__file__).parents[1]/'verify_fracture_transport.py')
    output.write_text(json.dumps(dict(scope='Two audited seed/grid prescriptions at the same first accepted time and nominal spacing; no isolated geometric-cause or source-curve agreement claim',records=records,changes=changes,
        library_sha256=library,matched_parameters=original,bindings=bindings,artifact=str(artifact),artifact_sha256=digest(artifact),
        pressure_trace_convention='Arithmetic average of incident CG1+DG0 traces; one-sided ranges retained. Displacement and damage evaluated at identical physical positions.'),indent=2)+'\n')
    print(json.dumps(changes))


if __name__=='__main__':main()
