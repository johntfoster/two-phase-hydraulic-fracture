"""Labeled Figure 4 explicit-surface comparison using the fresh parent-EG runs."""
from pathlib import Path
import hashlib,json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def main():
    evidence=Path('validation/evidence/reference-model');output=Path('build/reference-model/wilson-landis')
    published=Path('references/data/wilson-landis-published-curves')
    fig,axes=plt.subplots(1,2,figsize=(11,4.8),layout='constrained');cases=[];inputs={}
    for n,steps in ((100,40),(200,80),(400,160)):
        path=evidence/f'consolidation-eg-explicit-n{n}-t{steps}.json';case=json.loads(path.read_text());rows=case['records']
        inputs[str(path)]=hashlib.sha256(path.read_bytes()).hexdigest();tau=np.array([r['tau'] for r in rows])
        item={'cells':n,'steps':steps,'maximum_global_water_mass_defect':case['maximum_global_water_mass_defect'],'comparisons':{}}
        for ax,key in zip(axes,('settlement','pressure')):
            values=np.array([r[key] for r in rows]);ax.semilogx(tau,values,label=f'EG, {n} cells / {steps} steps')
            source_path=published/f'fig4-explicit-{key}.csv';source=np.genfromtxt(source_path,delimiter=',',names=True)
            mask=(source['dimensionless_time']>=tau.min())&(source['dimensionless_time']<=tau.max())
            difference=np.interp(np.log10(source['dimensionless_time'][mask]),np.log10(tau),values)-source['value'][mask]
            item['comparisons'][key]={'maximum_error_against_series':max(r[key+'_error'] for r in rows),
                'maximum_difference_from_digitized_curve':float(np.max(abs(difference))),
                'rms_difference_from_digitized_curve':float(np.sqrt(np.mean(difference**2))),'digitized_samples':int(mask.sum())}
            inputs[str(source_path)]=hashlib.sha256(source_path.read_bytes()).hexdigest()
        cases.append(item)
    for ax,key,panel in zip(axes,('settlement','pressure'),('c','d')):
        source=np.genfromtxt(published/f'fig4-explicit-{key}.csv',delimiter=',',names=True)
        ax.semilogx(source['dimensionless_time'],source['value'],'k:',label='Published explicit-surface curve')
        ax.semilogx(tau,[r['reference_'+key] for r in rows],'k--',label='Independent Biot series')
        ax.set(title=f'Figure 4({panel}): '+('surface settlement' if key=='settlement' else 'far-boundary pressure'),
            xlabel=r'$\tau=ct/(4L^2)$',ylabel=r'$u(0)/u^*$' if key=='settlement' else r'$\bar p(L)/p_0$',xlim=(1e-4,1))
        ax.grid(alpha=.2);ax.legend(fontsize=8)
    fig.suptitle('Wilson–Landis Figure 4: explicit reservoir surface, finite constituent law and parent EG')
    fig.supxlabel('Listed effective storage matched with compressible water; the incompressible caption is incompatible with the listed Poisson ratios. Diffuse surface remains pending.',fontsize=8)
    pdf=output/'figure-04-eg-explicit-labeled.pdf';png=pdf.with_suffix('.png');fig.savefig(pdf);fig.savefig(png,dpi=160)
    receipt={'scope':'fresh parent centered EG explicit-surface consolidation only; distinct from baseline plots; diffuse-surface Figure 4(a,b) remains pending',
        'comparison_method':'Log-time interpolation of numerical values at digitized stroke samples, without fitting; retain digitization uncertainty',
        'cases':cases,'input_sha256':inputs,'artifacts':{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in (pdf,png)},
        'driver_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    (evidence/'figure4-eg-explicit-comparison.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print('Wrote',pdf)

if __name__=='__main__':main()
