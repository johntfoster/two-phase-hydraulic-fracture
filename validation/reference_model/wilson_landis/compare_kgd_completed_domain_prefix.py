"""Label completed audited R40/R400 segments through volume0.1.

Domain, refined interval, step history, initialization and library differ.
No isolated domain effect, zero-start trajectory or source reproduction follows.
"""
from pathlib import Path
import argparse
import hashlib
import json

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--name',default='figure-06-completed-domain-prefixes-labeled');args=parser.parse_args()
    evidence=Path('validation/evidence/reference-model');receipt=evidence/(args.name+'.json')
    artifact=Path('build/reference-model/wilson-landis')/(args.name+'.pdf')
    assert not receipt.exists() and not artifact.exists()
    cases=[('kgd-printed-viscosity-corner-R40-h0p5-mpi2-t0p1',
            'r40-printed-through-t0p1-comparison-admissibility-all-states'),
           ('kgd-printed-viscosity-R400-h0p5-storage-adaptive-restart1-t0p1',
            'kgd-printed-viscosity-R400-h0p5-storage-adaptive-restart1-t0p1-admissibility-all-states')]
    fig,axes=plt.subplots(1,3,figsize=(13.5,5.1),layout='constrained')
    results=[];bindings={};parameters=[]
    for color,(name,pore_name) in zip(['tab:orange','tab:blue'],cases):
        run_path=evidence/(name+'.json');mass_path=evidence/(name+'-mass-power.json');pore_path=evidence/(pore_name+'.json')
        run,mass,pore=[json.loads(p.read_text()) for p in [run_path,mass_path,pore_path]]
        exodus=Path('build/reference-model/wilson-landis')/(name+'.e')
        assert run['exit_code']==0 and run['library_unchanged_during_run']
        assert mass['execution_receipt_sha256']==sha(run_path) and mass['exodus_sha256']==sha(exodus)
        assert pore['sha256'][str(exodus)]==sha(exodus) and pore['all_accepted_states_included']
        assert mass['maximum_global_mass_defect']<2e-8 and mass['maximum_element_mass_rate_defect']<3e-8
        p=run['parameters'];parameters.append(p)
        assert p['printed_trace'] and p['darcy_exponent']==8 and p['water_bulk']==0
        rows=run['history'];V=np.array([float(r['time'])*p['Q_full_per_unit_height']/p['ell0']**2 for r in rows])
        values=dict(pressure=np.array([float(r['pressure_continuous'])+float(r['pressure_enrichment']) for r in rows])/p['sigma0'],
                    opening=2*np.array([float(r['half_opening']) for r in rows])/p['ell0'])
        assert abs(V[-1]-.1)<1e-12
        minimum=np.array([min(v['pore_fraction'] for v in h['minimum_pore_by_entity'].values()) for h in pore['history']])
        assert np.min(minimum)>0
        endpoint={}
        for ax,key in zip(axes[:2],['pressure','opening']):
            source=Path('references/data/wilson-landis-published-curves')/f'fig6-viscosity-{key}-8.csv'
            data=np.genfromtxt(source,delimiter=',',names=True)
            selected=data['volume']<=.1+1e-12
            if key=='pressure':selected&=data['value']+data['half_stroke_width']<.599
            if len(results)==0:
                ax.plot(data['volume'][selected],data['value'][selected],'k--',label='Published n=8 stroke center')
                ax.fill_between(data['volume'][selected],data['value'][selected]-data['half_stroke_width'][selected],
                                data['value'][selected]+data['half_stroke_width'][selected],color='k',alpha=.1,label='Digitized stroke bounds')
            ax.plot(V,values[key],'.-',ms=2,color=color,label=f'Finite model, R={p["radius"]:g} square')
            center=float(np.interp(.1,data['volume'],data['value']));width=float(np.interp(.1,data['volume'],data['half_stroke_width']))
            endpoint[key]=dict(value=float(values[key][-1]),digitized_center=center,digitized_half_stroke=width,
                raw_center_difference_percent=100*(float(values[key][-1])/center-1),
                inside_digitized_stroke=bool(abs(values[key][-1]-center)<=width),
                qualification='Raw stroke-center difference only; broad digitization bounds are retained, not a precision or convergence claim.')
            bindings[str(source)]=sha(source)
        axes[2].plot([h['time'] for h in pore['history']],minimum,'.-',ms=2,color=color,label=f'R={p["radius"]:g}')
        power=mass['power_diagnostic']
        results.append(dict(case=name,library_sha256=run['library_sha256'],first_plotted_volume=float(V[0]),final_volume=float(V[-1]),
            end_values=endpoint,minimum_sampled_pore_fraction=float(np.min(minimum)),
            global_mass_defect=mass['maximum_global_mass_defect'],cell_mass_rate_defect=mass['maximum_element_mass_rate_defect'],
            integrated_energy_defect_fraction=power['integrated_energy_balance_defect']/power['injected_chemical_work'],
            numerical_work_fraction=power['numerical_work_fraction_of_injected_work'],
            refined_axis_extent=p.get('refined_crack_axis_extent'),actual_step_range=[float(np.min(np.diff(V))),float(np.max(np.diff(V)))]))
        bindings.update({str(f):sha(f) for f in [run_path,mass_path,pore_path,exodus]})
    for key in ['G','K','K_s','reference_solid_fraction','Gc','ell_s','viscosity','permeability','spacing','darcy_exponent','starter_band_half_width']:
        assert parameters[0][key]==parameters[1][key],key
    axes[0].set(title='Figure 6(d): inlet pressure',ylabel=r'$p_{in}/\sigma_0$')
    axes[1].set(title='Figure 6(e): full seed-face opening',ylabel=r'$2u_y(0,h/2)/\ell_0$')
    axes[2].set(title='Physical margins: all saved states',ylabel='Minimum sampled pore fraction')
    for ax in axes:
        ax.set(xlabel='Normalized injected volume',xlim=(0,.1));ax.grid(alpha=.2);ax.legend(fontsize=7)
    fig.suptitle('Wilson–Landis Figure 6: completed printed-stress segments through volume 0.1')
    fig.supxlabel('Same finite solid, h=0.5, centered EG pressure and Q2 displacement; both outer squares are clamped. No circular DtN in these runs.\n'
        'Refined intervals, time steps, initialization/restart and frozen libraries differ: this is a combined comparison, not an isolated domain study.\n'
        'Only audited segments are shown. Published startup pressure is clipped; digitized bounds remain broad. No full-range or convergence claim.',fontsize=7)
    fig.savefig(artifact);plt.close(fig)
    change={key:100*(results[1]['end_values'][key]['value']/results[0]['end_values'][key]['value']-1) for key in ['pressure','opening']}
    receipt.write_text(json.dumps(dict(scope='Completed independently audited segments to volume0.1, with broad published stroke bounds. No isolated domain effect, independent zero-start history, circular DtN or full source-figure agreement.',
        cases=results,R400_relative_to_R40_endpoint_percent=change,bindings=bindings,artifact=str(artifact),artifact_sha256=sha(artifact),driver_sha256=sha(__file__)),indent=2)+'\n')
    print(receipt,change)


if __name__=='__main__':main()
