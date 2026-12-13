"""Summarize the audited EG pressure-penalty control study at fixed geometry."""
from pathlib import Path
import hashlib
import json

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def main():
    evidence=Path('validation/evidence/reference-model')
    records=[]
    fig,ax=plt.subplots(figsize=(7,4),layout='constrained')
    for p,q,repeat in ((2,1,48),(1,1,68)):
        baseline=f'orientation-p{p}q{q}-a0p01-repeat{repeat}-width4'
        base=json.loads((evidence/(baseline+'.json')).read_text())
        parameters=base['parameters']
        rows=[]
        for gamma in (1,4,16,64):
            name=baseline if gamma==4 else baseline+f'-gamma{gamma}'
            rp=evidence/(name+'.json');ap=evidence/(name+'-mass-work.json')
            run,audit=json.loads(rp.read_text()),json.loads(ap.read_text())
            assert run['exit_code']==0 and run['library_unchanged_during_run']
            assert audit['receipt_sha256']==hashlib.sha256(rp.read_bytes()).hexdigest()
            assert run['mesh_sha256']==base['mesh_sha256']
            assert run['parameters'].get('pressure_penalty',4)==gamma
            for key,value in parameters.items():
                if key!='pressure_penalty':assert run['parameters'][key]==value,(name,key)
            row=dict(case=name,angle=parameters['angle_degrees'],gamma=gamma,
                     mean_reference_flow=run['mean_reference_flow'],
                     relative_change_from_gamma4=run['mean_reference_flow']/base['mean_reference_flow']-1,
                     maximum_cell_mass_rate_defect=audit['maximum_cell_mass_rate_defect'],
                     relative_energy_balance_defect=audit['relative_energy_balance_defect'],
                     receipt_sha256=hashlib.sha256(rp.read_bytes()).hexdigest(),
                     audit_sha256=hashlib.sha256(ap.read_bytes()).hexdigest())
            rows.append(row);records.append(row)
        ax.semilogx([r['gamma'] for r in rows],[100*r['relative_change_from_gamma4'] for r in rows],'o-',label=f'{parameters["angle_degrees"]:.2f}°')
    ax.axhline(0,color='k',ls='--',lw=1)
    ax.set(xticks=[1,4,16,64],xticklabels=['1','4','16','64'],
           xlabel='EG pressure-penalty multiplier γ',ylabel='Flow change from γ=4 (%)',
           title='Figure 11 diagnostic: pressure-penalty sensitivity')
    ax.grid(alpha=.2);ax.legend(title='Lattice angle')
    fig.supxlabel('Same material, mesh, opening a/ℓ₀=.01 and corner aperture. The production default remains γ=4; no fitting to published curves.',fontsize=8)
    target=Path('build/reference-model/wilson-landis/figure-11-pressure-penalty-diagnostic-labeled.pdf')
    fig.savefig(target);plt.close(fig)
    result=dict(scope='Audited sensitivity of the centered EG pressure penalty at fixed physical geometry and constitutive law',
                records=records,maximum_absolute_relative_flow_change=max(abs(r['relative_change_from_gamma4']) for r in records),
                artifact=str(target),artifact_sha256=hashlib.sha256(target.read_bytes()).hexdigest(),
                driver_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (evidence/'figure-11-pressure-penalty-diagnostic-labeled.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
