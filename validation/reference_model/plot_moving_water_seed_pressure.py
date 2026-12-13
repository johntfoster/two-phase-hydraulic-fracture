"""Render qualified reference-line pressure traces as a standalone diagnostic.

This figure identifies neither crack faces nor a propagation threshold. Raw
EG trace ranges are shown; plotted means are descriptive probe averages.
"""
from pathlib import Path
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from wilson_landis.verify_kgd_bracket_prefix import checked,sha


def main():
    E=Path('validation/evidence/reference-model');source=E/'localwell-moving-water-through1s-seed-pressure-r1.json';r=checked(source)
    assert r['measured'] and r['raw_EG_traces_retained'] and not r['new_propagation_or_resolution_verified']
    base=Path('build/reference-model/localwell-moving-water-through1s-seed-pressure-r1')
    assert not base.with_suffix('.pdf').exists() and not base.with_suffix('.png').exists()
    fig,axes=plt.subplots(1,2,figsize=(10.2,4),layout='constrained')
    selected=[]
    for time,color in zip([.3,.6,1.],['#0072B2','#D55E00','#009E73']):
        row=min(r['records'],key=lambda q:abs(q['time_s']-time));assert abs(row['time_s']-time)<1e-12;selected.append(row)
        x=np.array([q['reference_position_m'][0] for q in row['starter_line']])*1e3-3.
        mean=np.array([q['mean_of_pressure_traces_Pa'] for q in row['starter_line']])/1e3
        bounds=np.array([q['pressure_range_Pa'] for q in row['starter_line']])/1e3
        for ax in axes:
            ax.errorbar(x,mean,yerr=np.vstack([mean-bounds[:,0],bounds[:,1]-mean]),color=color,marker='o',markersize=3,linewidth=1.2,capsize=3,label=f"t = {time:g} s")
    tip=selected[-1]['reference_half_damage_indicator_x_m']*1e3-3.
    for ax in axes:
        ax.axhline(0,color='0.6',linewidth=.7)
        ax.axvline(1.,color='0.45',linestyle=':',linewidth=1)
        ax.axvline(tip,color='0.2',linestyle='--',linewidth=1)
        ax.set_xlabel('Reference distance from source center (mm)')
        ax.set_ylabel('Intrinsic water pressure (kPa)')
        ax.grid(alpha=.16)
    axes[0].axvspan(0,.125,color='0.8',alpha=.3)
    axes[0].set_xlim(0,1.5);axes[0].set_title('(a) Source and existing starter');axes[0].legend(frameon=False)
    axes[1].set_xlim(.45,1.5);axes[1].set_ylim(-17,2);axes[1].set_title('(b) Pressure near the damage tip')
    axes[1].annotate('prescribed d = 1 endpoint',xy=(1.,.4),xytext=(.49,1.1),fontsize=8,arrowprops=dict(arrowstyle='-',linewidth=.6))
    axes[1].annotate('d = 0.5 indicator at 1 s',xy=(tip,-8),xytext=(1.1,-6),fontsize=8,arrowprops=dict(arrowstyle='-',linewidth=.6))
    fig.suptitle('Physical-water control: reference-line pressure, unresolved opening',fontsize=11)
    for extension in ['pdf','png']:fig.savefig(base.with_suffix('.'+extension),dpi=180)
    plt.close(fig)
    out=E/'localwell-moving-water-through1s-seed-pressure-figure-r1.json';assert not out.exists()
    paths=[Path(__file__),source,base.with_suffix('.pdf'),base.with_suffix('.png')]
    out.write_text(json.dumps(dict(scope=__doc__,rendered=True,selected_saved_times_s=[q['time_s'] for q in selected],trace_intervals_shown=True,mean_of_raw_traces_used_only_for_plotting=True,reference_coordinates_used=True,canonical_manuscript_figure=False,physical_opening_or_propagation_verified=False,bindings={str(p):sha(p) for p in paths}),indent=2)+'\n');print(out,base.with_suffix('.png'))


if __name__=='__main__':main()
