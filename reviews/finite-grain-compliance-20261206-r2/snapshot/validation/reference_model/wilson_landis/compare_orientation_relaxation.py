"""Bind verified static relaxation and audited EG flow to distinct opening measures."""
from pathlib import Path
import hashlib,json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    evidence=Path('validation/evidence/reference-model');records=[];bindings={}
    for p,q,repeat in ((1,0,96),(2,1,48),(1,1,68)):
        suffix=f'p{p}q{q}-a0p01024-repeat{repeat}-width4'
        names=['orientation-printed-'+suffix,'orientation-flow-relaxed-printed-'+suffix];data=[]
        for name in names:
            rp=evidence/(name+'.json');ap=evidence/(name+'-mass-work.json')
            run=json.loads(rp.read_text());audit=json.loads(ap.read_text());assert run['exit_code']==0
            assert audit['receipt_sha256']==digest(rp) and audit['relative_energy_balance_defect']<1e-5
            for path in (rp,ap):bindings[str(path)]=digest(path)
            data.append((run,audit))
        relaxed,flow_audit=data[1];assert flow_audit['displacement_transfer_defect']<1e-12
        mp=evidence/(relaxed['parameters']['relaxed_geometry_case']+'-verification.json');mechanics=json.loads(mp.read_text())
        assert digest(mp)==relaxed['parameters']['relaxation_verification_sha256'];bindings[str(mp)]=digest(mp)
        geometry=relaxed['parameters']['geometry_measure'];opening=geometry['volume_equivalent_band_opening'];nominal=relaxed['parameters']['opening']
        for path,value in geometry['bindings'].items():assert digest(Path(path))==value
        before,after=[x[0]['mean_reference_flow'] for x in data]
        records.append(dict(angle=relaxed['parameters']['angle_degrees'],nominal_far_opening=nominal,
            volume_equivalent_band_opening=opening,band_to_far_opening_ratio=opening/nominal,
            prescribed_geometry_flow=before,relaxed_geometry_flow=after,relative_flow_change_percent=100*(after/before-1),
            prescribed_cubic_conductance=before/(nominal**3/12),relaxed_band_cubic_conductance=after/(opening**3/12),
            initial_elastic_energy=mechanics['reference_initial_energy'],relaxed_elastic_energy=mechanics['reference_final_energy'],
            elastic_energy_reduction_fraction=1-mechanics['reference_final_energy']/mechanics['reference_initial_energy'] if mechanics['reference_initial_energy']>1e-20 else None,
            flow_transfer_defect=flow_audit['displacement_transfer_defect'],flow_cell_defect=flow_audit['maximum_cell_mass_rate_defect'],flow_relative_work_defect=flow_audit['relative_energy_balance_defect']))
    assert records[0]['prescribed_geometry_flow']==records[0]['relaxed_geometry_flow']
    fig,axes=plt.subplots(1,3,figsize=(13,4.7),layout='constrained');x=np.arange(2);selected=records[1:]
    for shift,key,label in ((-.18,'initial_elastic_energy','Prescribed opening'),(.18,'relaxed_elastic_energy','Relaxed opening')):
        axes[0].bar(x+shift,[r[key] for r in selected],width=.36,label=label)
    axes[0].set_yscale('log');axes[0].set(ylabel='Reference elastic energy',title='(a) Fixed-damage equilibrium');axes[0].legend(fontsize=7)
    axes[1].bar(x,[r['band_to_far_opening_ratio'] for r in selected],width=.5);axes[1].axhline(1,color='k',ls='--',lw=.7)
    axes[1].set(ylabel='Volume-equivalent band opening / far opening',title='(b) Opening retained in the damaged band',ylim=(0,1.05))
    for shift,key,label in ((-.18,'prescribed_cubic_conductance','Prescribed: nominal opening'),(.18,'relaxed_band_cubic_conductance','Relaxed: band opening')):
        axes[2].bar(x+shift,[r[key] for r in selected],width=.36,label=label)
    axes[2].axhline(1,color='k',ls='--',lw=.7);axes[2].set(ylabel=r'$Q/(a^3/12\mu)$',title='(c) Cubic-normalized flow diagnostic');axes[2].legend(fontsize=7)
    for ax in axes:ax.set_xticks(x,['26.57°','45°']);ax.set_xlabel('Mesh orientation');ax.grid(axis='y',alpha=.2)
    fig.suptitle('Figure 11 geometry diagnostic: active finite solid and printed-stress EG flow')
    fig.supxlabel('Fixed damage, Gc=0, p=0 relaxation, then separate steady flow. Band opening is volume-equivalent, not a uniform slit width.\nThis is a geometry sensitivity test; it does not establish the published opening definition or reproduce the complete source problem.',fontsize=8)
    target=Path('build/reference-model/wilson-landis/figure-11-mechanical-opening-diagnostic-labeled.pdf');fig.savefig(target);plt.close(fig)
    result=dict(scope='Verified finite mechanical relaxation and full EG mass/work comparison, with separate far-field and volume-equivalent band opening measures; no coupled fracture or full source-match claim',
        cases=records,bindings=bindings,default_input_preservation_sha256=digest(evidence/'relaxed-orientation-default-input-preservation.json'),
        artifact=str(target),artifact_sha256=digest(target),driver_sha256=digest(Path(__file__)))
    (evidence/'figure-11-mechanical-opening-diagnostic-labeled.json').write_text(json.dumps(result,indent=2)+'\n');print(target)


if __name__=='__main__':main()
