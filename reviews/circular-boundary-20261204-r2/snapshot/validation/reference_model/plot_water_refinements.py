"""Separate mass-audited temporal and spatial water-injection sensitivities."""
from pathlib import Path
import hashlib,json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    evidence=Path('validation/evidence/reference-model');records=[];bindings={}
    names=['arithmetic-water-n8-fixed-start-time-sensitivity','arithmetic-point-water-n8-n16-spatial-sensitivity']
    fig,axes=plt.subplots(2,2,figsize=(11,7),layout='constrained')
    for column,name in enumerate(names):
        path=evidence/(name+'.json');r=json.loads(path.read_text());assert abs(r['common_end_time']-3.2)<1e-12
        bindings[str(path)]=digest(path)
        for audit in r['audit_bindings']:assert digest(Path(audit['path']))==audit['sha256']
        for case in r['cases']:
            t=np.array([row['time'] for row in case['history']]);p=case['parameters'];label=f'n={p["cells"]}, dt={p["dt"]:g}'
            for row,key in enumerate(('inlet_water_pressure','maximum_damage_growth')):
                axes[row,column].plot(t,[value[key] for value in case['history']],label=label)
        reference=r['cases'][0]['history'][-1];refined=r['cases'][1]['history'][-1]
        differences={key:dict(reference=reference[key],refined=refined[key],final_change_percent=100*(refined[key]/reference[key]-1),maximum_absolute_difference=r['metrics'][1]['differences'][key]['maximum_absolute_difference'])
            for key in ('inlet_water_pressure','mean_water_pressure','normal_displacement_probe','maximum_damage_growth')}
        records.append(dict(comparison=name,final_differences=differences))
    for row in range(2):
        for column in range(2):
            axes[row,column].set(xlabel='Time',ylabel='Source-weighted water pressure' if row==0 else 'Maximum damage increase')
            axes[row,column].set_title(f'({"abcd"[2*row+column]}) '+('Time-step change at n=8' if column==0 else 'Mesh change at dt=0.01'))
            axes[row,column].grid(alpha=.2);axes[row,column].legend(fontsize=8)
    fig.suptitle('Water injection: completed time and mesh sensitivity checks')
    fig.supxlabel('Same arithmetic point source, physical start time 0.01 and total mass-rate history. All three runs pass full phase and element mass ledgers.\nPoint-source pressure and local damage are mesh sensitive; two resolutions do not establish spatial or temporal convergence.',fontsize=9)
    target=Path('build/reference-model/water-injection-refinements-labeled.pdf');fig.savefig(target);plt.close(fig)
    result=dict(scope='Completed mass-audited point-injection sensitivities; source pressure is the arithmetic containing-cell trace; no mesh convergence or Wilson–Landis match inferred',cases=records,bindings=bindings,
        artifact=str(target),artifact_sha256=digest(target),driver_sha256=digest(Path(__file__)))
    (evidence/'water-injection-refinements-labeled.json').write_text(json.dumps(result,indent=2)+'\n');print(target)


if __name__=='__main__':main()
