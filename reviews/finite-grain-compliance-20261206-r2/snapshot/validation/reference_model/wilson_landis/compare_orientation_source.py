"""Compare audited orientation cases at exact published aperture markers."""
from pathlib import Path
import argparse
import hashlib
import json

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('cases',nargs='+')
    parser.add_argument('--name',default='figure-11-selected-source-openings-labeled')
    args=parser.parse_args()
    evidence=Path('validation/evidence/reference-model')
    published_path=Path('references/data/wilson-landis-published-curves/fig11-orientation-errors.csv')
    published=np.genfromtxt(published_path,delimiter=',',names=True)
    records=[]
    for name in args.cases:
        rp=evidence/(name+'.json');ap=evidence/(name+'-mass-work.json')
        r,a=json.loads(rp.read_text()),json.loads(ap.read_text())
        assert r['exit_code']==0 and r['library_unchanged_during_run']
        assert a['receipt_sha256']==hashlib.sha256(rp.read_bytes()).hexdigest()
        p=r['parameters'];assert p.get('pressure_penalty',4.)==4.
        records.append(dict(case=name,opening=p['opening'],angle=p['angle_degrees'],
                            printed_trace=p.get('printed_trace',False),
                            spacing=p['spacing'],half_width=p['half_width'],length=p['length'],
                            mean_reference_flow=r['mean_reference_flow'],
                            maximum_cell_mass_rate_defect=a['maximum_cell_mass_rate_defect'],
                            relative_energy_balance_defect=a['relative_energy_balance_defect'],
                            receipt_sha256=hashlib.sha256(rp.read_bytes()).hexdigest(),
                            audit_sha256=hashlib.sha256(ap.read_bytes()).hexdigest()))
    assert len({(r['spacing'],r['half_width']) for r in records})==1
    assert len({r['printed_trace'] for r in records})==1, 'Keep printed-source and legacy traces in separate comparisons'
    apertures=sorted({r['opening'] for r in records})
    comparisons=[]
    for aperture in apertures:
        rows=sorted((r for r in records if r['opening']==aperture),key=lambda r:r['angle'])
        assert len(rows)==3 and rows[0]['angle']==0.
        for row in rows[1:]:
            selected=published[np.isclose(published['angle'],row['angle'],rtol=0,atol=.01)&
                               np.isclose(published['aperture'],aperture,rtol=0,atol=1e-12)]
            assert len(selected)==1, (aperture,row['angle'])
            calculated=100*(row['mean_reference_flow']/rows[0]['mean_reference_flow']-1)
            source=float(selected[0]['error_percent'])
            comparisons.append(dict(opening=aperture,angle=row['angle'],new_signed_error_percent=calculated,
                                    published_signed_error_percent=source,difference_percentage_points=calculated-source))
    fig,axes=plt.subplots(1,2,figsize=(10,4),layout='constrained')
    colors={angle:color for angle,color in zip(sorted({r['angle'] for r in records}),('tab:blue','tab:orange','tab:green'))}
    for angle in sorted({r['angle'] for r in records}):
        rows=sorted((r for r in records if r['angle']==angle),key=lambda r:r['opening'])
        axes[0].semilogx([r['opening'] for r in rows],[r['mean_reference_flow']/(r['opening']**3/12) for r in rows],'o-',color=colors[angle],label=f'New {angle:.2f}°')
        if angle:
            rows=sorted((r for r in comparisons if r['angle']==angle),key=lambda r:r['opening'])
            line,=axes[1].semilogx([r['opening'] for r in rows],[r['new_signed_error_percent'] for r in rows],'o-',color=colors[angle],label=f'New {angle:.2f}°')
            axes[1].semilogx([r['opening'] for r in rows],[r['published_signed_error_percent'] for r in rows],'x--',color=line.get_color(),label=f'Published {angle:.2f}°')
    axes[0].axhline(1,color='k',ls='--',label='Poiseuille reference')
    axes[1].axhline(0,color='k',ls='--')
    axes[0].set(title='Figure 11: normalized flow',xlabel='Opening a / ℓ₀',ylabel='Flow / (a³ |∂p| / 12μ)')
    axes[1].set(title='Exact published aperture markers',xlabel='Opening a / ℓ₀',ylabel='Signed flow difference from aligned mesh (%)')
    for ax in axes:ax.grid(alpha=.2);ax.legend(fontsize=7)
    trace='printed one-third trace' if records[0]['printed_trace'] else 'retained deviatoric trace'
    fig.suptitle('Finite material, EG pressure and Q2 displacement; '+trace+' with corner aperture')
    fig.supxlabel('Finite pressure reservoirs and recorded cut-band geometry. Length sensitivity is separate; full published aperture range and mesh convergence remain open.',fontsize=8)
    target=Path('build/reference-model/wilson-landis')/(args.name+'.pdf');fig.savefig(target);plt.close(fig)
    result=dict(scope='Audited comparisons at selected exact published openings; no full Figure11 reproduction or active intrinsic-flow verification claim',
                records=records,comparisons=comparisons,
                comparison_definition='Signed flow change relative to the aligned case at the same opening; direct published right-axis marker, avoiding the separate absolute-flux scale ambiguity',
                published_marker_sha256=hashlib.sha256(published_path.read_bytes()).hexdigest(),
                artifact=str(target),artifact_sha256=hashlib.sha256(target.read_bytes()).hexdigest(),
                driver_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (evidence/(args.name+'.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(comparisons,indent=2))


if __name__=='__main__':main()
