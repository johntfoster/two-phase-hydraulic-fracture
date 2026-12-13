"""Render the qualified opening-path comparison at manuscript figure dimensions."""
from pathlib import Path
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from verify_kgd_bracket_prefix import checked,sha


def main():
    E=Path('validation/evidence/reference-model');source=E/'KGD-eta0p01-vs0p005-observables-through0p51002-r1.json';report=checked(source)
    comparison_path=E/'KGD-eta0p01-vs0p005-growth-through0p51002-r1.json';comparison=checked(comparison_path)
    assert report['all_43_accepted_states_used'] and comparison['identical_mesh_and_matched_saved_times']
    plt.rcParams.update({'font.size':9,'axes.labelsize':9,'xtick.labelsize':8,'ytick.labelsize':8})
    fig=plt.figure(figsize=(7.2,4.6),layout='constrained');grid=fig.add_gridspec(2,2,width_ratios=[1,1.1]);a=fig.add_subplot(grid[0,0]);b=fig.add_subplot(grid[1,0],sharex=a);c=fig.add_subplot(grid[:,1]);axes=[a,b,c]
    for row,color,style in zip(report['records'],['#0072B2','#D55E00'],['-','--']):
        x=row['normalized_volume'];label=rf"$\eta={row['opening_scale']:g}$"
        a.plot(x,row['inlet_pressure_over_sigma0'],color=color,linestyle=style,label=label)
        b.plot(x,row['half_damage_reference_tip_over_ell0'],color=color,linestyle=style,label=label)
    volume=report['records'][0]['normalized_volume']
    for key,label,color in [('EG_pressure','EG pressure','#0072B2'),('displacement_increment','Displacement increment','#D55E00'),('damage','Damage','#009E73'),('relative_volume_flux','Relative volume flux','#CC79A7')]:
        y=np.array([np.nan if r['metrics'][key]['relative_L2_difference'] is None else 100*r['metrics'][key]['relative_L2_difference'] for r in comparison['records']]);y[y<=0]=np.nan;c.semilogy(volume,y,color=color,label=label)
    a.set_ylabel(r'$p/\sigma_0$');b.set_ylabel(r'$a/\ell_0$');c.set_ylabel(r'Relative $L^2$ field difference (%)')
    a.tick_params(labelbottom=False)
    b.set_xlabel('Normalized injected volume');c.set_xlabel('Normalized injected volume')
    for ax,title in zip(axes,['(a) Inlet pressure','(b) Half-damage indicator','(c) Nonzero field differences']):
        ax.set_title(title,fontsize=9);ax.grid(alpha=.2)
    a.legend(frameon=False,fontsize=8);c.legend(frameon=False,fontsize=7.5,loc='lower right')
    base=Path('build/reference-model/wilson-landis/KGD-joint-opening-scale-paper-through0p51002-r1');assert not base.with_suffix('.pdf').exists() and not base.with_suffix('.png').exists()
    for ext in ['pdf','png']:fig.savefig(base.with_suffix('.'+ext),dpi=180)
    plt.close(fig)
    paths=[Path(__file__),source,comparison_path,base.with_suffix('.pdf'),base.with_suffix('.png')];out=E/'KGD-joint-opening-scale-paper-render-r1.json';assert not out.exists();out.write_text(json.dumps(dict(scope=__doc__,rendered=True,figure_inches=[7.2,4.6],all_43_accepted_states_used=True,source_values_unchanged=True,figure_panels=['inlet pressure','half-damage reference tip','nonzero relative L2 differences'],full_KGD_agreement_verified=False,bindings={str(p):sha(p) for p in paths}),indent=2)+'\n');print(out)


if __name__=='__main__':main()
