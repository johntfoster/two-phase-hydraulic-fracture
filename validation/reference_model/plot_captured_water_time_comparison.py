"""Render qualified short-interval timestep differences with explicit scope."""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',required=True);parser.add_argument('--name',required=True)
    args=parser.parse_args();E=Path('validation/evidence/reference-model');B=Path('build/reference-model')
    source=E/(args.source+'.json');receipt=E/(args.name+'.json')
    artifacts=[B/(args.name+suffix) for suffix in ['.pdf','.png','.csv']]
    assert not any(p.exists() for p in [receipt,*artifacts])
    data=json.loads(source.read_text());assert data['comparison_completed']
    sha=lambda path:hashlib.sha256(Path(path).read_bytes()).hexdigest()
    for path,h in data['bindings'].items():assert sha(path)==h,path
    rows=sorted(data['records'],key=lambda row:row['factor']);assert [r['factor'] for r in rows]==[1,2,4]
    dt=np.array([r['maximum_dt_s']*1000 for r in rows])
    coefficient=np.array([max(r['final_field_absolute_differences_from_quarter_ND'].values()) if r['factor']!=4 else 0 for r in rows])
    damage=np.array([r['tip_damage'] for r in rows]);heat=np.array([r['total_physical_heat_J_per_m'] for r in rows])
    damage_delta=abs(damage-damage[-1]);heat_delta=abs(heat-heat[-1])
    fig,axes=plt.subplots(1,3,figsize=(11,4),layout='constrained')
    specifications=[(coefficient,'Maximum saved-coefficient difference\n(nondimensional)','(a) Saved fields'),
                    (damage_delta,'Absolute tip-damage difference','(b) Damage probe'),
                    (heat_delta,'Absolute physical-dissipation difference [J/m]','(c) Integrated dissipation')]
    for ax,(values,label,title) in zip(axes,specifications):
        ax.plot(dt,values,'o-',color='tab:blue')
        ax.set_xscale('log',base=2);ax.invert_xaxis();ax.set_xticks(dt,[f'{v:g}' for v in dt])
        ax.set(xlabel='Time step [ms]',ylabel=label,title=title)
        ax.grid(alpha=.25);ax.ticklabel_format(axis='y',style='sci',scilimits=(0,0))
    fig.suptitle('Single-water native timestep preflight, 45–45.5 ms\n'
                 'Differences from quarter-step history; no new upper-bound damage events',fontsize=11)
    fig.savefig(artifacts[0]);fig.savefig(artifacts[1],dpi=160);plt.close(fig)
    with artifacts[2].open('w') as stream:
        writer=csv.writer(stream)
        writer.writerow(['factor','maximum_dt_s','maximum_saved_coefficient_difference_ND',
                         'tip_damage','tip_damage_difference_from_quarter',
                         'physical_dissipation_J_per_m','dissipation_difference_from_quarter_J_per_m',
                         'upper_constraint_work_J_per_m','lower_constraint_work_J_per_m'])
        for i,row in enumerate(rows):
            writer.writerow([row['factor'],row['maximum_dt_s'],coefficient[i],damage[i],damage_delta[i],
                             heat[i],heat_delta[i],row['upper_constraint_J_per_m'],row['lower_constraint_J_per_m']])
    def ratio(values):
        denominator=values[1]-values[2]
        return float((values[0]-values[1])/denominator) if denominator else None
    result=dict(scope=__doc__,source=str(source),figure_generated=True,
        quarter_step_is_numerical_reference=True,
        successive_tip_damage_change_ratio=ratio(damage),
        successive_physical_dissipation_change_ratio=ratio(heat),
        any_new_upper_damage_event=data['any_new_upper_damage_event'],
        maximum_absolute_lower_constraint_work_J_per_m=max(abs(r['lower_constraint_J_per_m']) for r in rows),
        all_upper_constraint_work_zero=all(r['upper_constraint_J_per_m']==0 for r in rows),
        event_time_convergence_verified=False,physical_opening_resolution_verified=False,
        bindings={str(path):sha(path) for path in [Path(__file__),source,*artifacts]})
    receipt.write_text(json.dumps(result,indent=2)+'\n');print(receipt)


if __name__=='__main__':main()
