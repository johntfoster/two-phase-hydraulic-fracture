"""Render the coarse damage-width hypothesis, separately from verified figures."""
from pathlib import Path
import json,os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from verify_kgd_bracket_prefix import checked,sha


def main():
    os.sched_setaffinity(0,{0});os.nice(10)
    E=Path('validation/evidence/reference-model');source=E/'KGD-loaded-damage-width-hypothesis-r1.json';r=checked(source);assert r['diagnostic_completed'];rows=r['records'][:3];ell=r['damage_length']
    plt.rcParams.update({'font.size':7.5,'axes.titlesize':7.5,'axes.labelsize':7.5,'xtick.labelsize':7,'ytick.labelsize':7})
    fig,axes=plt.subplots(1,3,figsize=(8,3.2),layout='constrained')
    x=[];actual=[];model=[]
    for row in rows:
        profile=next(p for p in row['profiles'] if p['reference_x_over_half_damage_tip']==.5)
        axes[0].plot(np.asarray(profile['reference_normal_positions'])/ell,profile['damage'],'o-',ms=3,label=f"a={row['half_damage_reference_tip']:.1f}")
        x.append(row['half_damage_reference_tip']);actual.append(row['actual_damage_energy_over_Gc_times_contour_length']);model.append(profile['plateau_tail_model_energy_over_Gc'])
    yy=np.linspace(0,2,101);axes[0].plot(yy,np.exp(-yy),'k--',label='Unloaded exponential')
    axes[0].set(xlabel=r'Reference $y/\ell_s$',ylabel='Damage d',title='(a) Middle of the damage wake',ylim=(0,1.05));axes[0].legend(fontsize=6)
    axes[1].plot(x,actual,'o-',label='Full computed energy')
    axes[1].plot(x,model,'s--',label='Plateau-tail diagnostic')
    axes[1].axhline(1,color='k',ls=':',label='Unit-peak unloaded profile')
    axes[1].set(xlabel='Half-damage contour length',ylabel=r'Surface-energy component / $G_c L$',title='(b) Energy and measured tail offset',ylim=(.98,1.26));axes[1].legend(fontsize=6,loc='lower right')
    for key,label,style in [('total_fluid_heating_over_source_power','Fluid heating/source power','o-'),('inlet_minus_first80percent_mean_over_inlet','Pressure difference/inlet','s--'),('numerical_pressure_work_over_source_power','Numerical pressure work/source','^:')]:
        value=[row[key] for row in rows];assert min(value)>0;axes[2].semilogy(x,value,style,ms=3,label=label)
    axes[2].set(xlabel='Half-damage contour length',ylabel='Dimensionless diagnostic ratio',title='(c) Hydraulic contributions',ylim=(1e-11,1e-5));axes[2].legend(fontsize=5.7,loc='lower left')
    for ax in axes:ax.grid(alpha=.2)
    fig.suptitle('Coarse small-strain KGD: h=0.5, damage length=2; mesh causation remains unverified',fontsize=8)
    base=Path('build/reference-model/wilson-landis/KGD-loaded-damage-width-diagnostic-r1');paths=[Path(__file__),source]
    for suffix in ['.pdf','.png']:
        path=base.with_suffix(suffix);assert not path.exists();fig.savefig(path,dpi=170);paths.append(path)
    plt.close(fig)
    out=E/'KGD-loaded-damage-width-diagnostic-render-r1.json';assert not out.exists();out.write_text(json.dumps(dict(scope=__doc__,render_completed=True,source_case=r['case'],artifacts=[str(base.with_suffix(s)) for s in ['.pdf','.png']],selected_states=[row['state'] for row in rows],physical_opening_inferred=False,nominal_Gc_recalibrated=False,mesh_causation_proven=False,canonical_manuscript_changed=False,bindings={str(p):sha(p) for p in paths}),indent=2)+'\n');print(out)

if __name__=='__main__':main()
