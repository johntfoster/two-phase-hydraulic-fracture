"""Label and quantify fresh explicit-zero one-solid Figure2/3 counterparts.

Published digitized strokes, analytical slit flow and new MOOSE values remain
separate. Figure2 reconstruction choices are explicit. These prescribed-field
flow comparisons establish neither a coupled solid reduction nor propagation.
"""
from pathlib import Path
import argparse,csv,hashlib,json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--profiles',required=True)
    p.add_argument('--sweep',required=True);p.add_argument('--name',required=True);a=p.parse_args()
    E=Path('validation/evidence/reference-model');root=Path('build/reference-model/wilson-landis')
    data=Path('references/data/wilson-landis-published-curves');receipt=E/(a.name+'.json')
    pdf=root/(a.name+'.pdf');table=root/(a.name+'.csv');assert not receipt.exists() and not pdf.exists() and not table.exists()
    sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest();paths=[Path(__file__)]
    runs=[]
    for name,mode in [(a.profiles,'profiles'),(a.sweep,'sweep')]:
        path=E/(name+'.json');r=json.loads(path.read_text());assert r['passed'] and r['mode']==mode
        assert all(row['beta_s']==0 and row['material_interface']=='one_solid_s_g_w' for row in r['records'])
        for source,digest in r['bindings'].items():assert sha(source)==digest,source
        paths.append(path);runs.append(r)
    profiles,sweep=runs;comparisons=[];profile_errors=[]
    plt.rcParams.update({'font.size':10,'axes.spines.top':False})
    with PdfPages(pdf) as book:
        fig,axes=plt.subplots(1,2,figsize=(11,4.8),layout='constrained')
        for ax,row,label,panel in zip(axes,profiles['records'],['closed','open'],['a','b']):
            samplepath=Path(row['output_base']+'_profile_0001.csv');paths.append(samplepath)
            values=np.genfromtxt(samplepath,delimiter=',',names=True)
            x=values['x']-100+values['disp']-row['opening']/2;q=values['q']
            published=data/f'fig2-{label}-flux.csv';paths.append(published)
            points=np.genfromtxt(published,delimiter=',',names=True);order=np.argsort(points['x'])
            xx,qq=points['x'][order],points['value'][order];assert xx.min()>=x.min() and xx.max()<=x.max()
            predicted=np.interp(xx,x,q);scale=max(float(np.max(abs(qq))),np.finfo(float).tiny)
            peak_error=float(np.max(abs(predicted-qq)))/scale
            norm=np.trapezoid(qq*qq,xx);l2=float(np.sqrt(np.trapezoid((predicted-qq)**2,xx)/norm))
            profile_errors.append(dict(figure=2,panel=panel,opening=row['opening'],peak_normalized_maximum_error=peak_error,relative_L2_error=l2,points=len(xx)))
            ax.plot(xx,qq,'k--',lw=1,label='Published digitized curve');ax.plot(x,q,label='Current MOOSE')
            ax.set(xlim=(-10,10),xlabel=r'Current normal coordinate / $\ell_0$',ylabel=r'Relative volume flux / $w^*$',title=f'Figure 2({panel}): {label}, '+r'$a/\ell_0=$'+f'{row["opening"]:g}')
            twin=ax.twinx();twin.plot(x,1-values['damage'],color='tab:red',alpha=.6);twin.set(ylabel=r'Intactness $1-d$',ylim=(0,1.05));ax.legend(fontsize=8)
        fig.suptitle(r'One solid, explicit $\beta_s=0$: Wilson–Landis Figure 2 counterparts')
        fig.supxlabel(r'Prescribed fields; benchmark shear/correction. Selected reconstruction: $h/\ell_0=0.25$, $\kappa/\ell_0^2=0.001$, $\lambda_c=1.002$.',fontsize=8)
        book.savefig(fig);plt.close(fig)
        published=data/'fig3-flux-curves.csv';paths.append(published)
        points=np.genfromtxt(published,delimiter=',',names=True)
        fig,axes=plt.subplots(1,2,figsize=(11,5),layout='constrained')
        for ax,scaled,panel in zip(axes,[False,True],['a','b']):
            for h,color in zip([.5,.25,.125],['tab:purple','tab:green','tab:orange']):
                rows=[r for r in sweep['records'] if r['h']==h and r['scaled']==scaled and r['opening']>0]
                aperture=np.asarray([r['opening'] for r in rows]);flux=np.asarray([r['volume_flow'] for r in rows])
                selected=points[(abs(points['reference_cell_width']-h)<1e-8)&(points['scaled']==int(scaled))];selected=np.sort(selected,order='aperture')
                ax.loglog(selected['aperture'],selected['flux'],'--',color=color,lw=1)
                ax.loglog(aperture,flux,'o',ms=4,color=color,label=rf'Current MOOSE $h/\ell_0={h:g}$')
                for opening,q in zip(aperture,flux):
                    if not selected['aperture'].min()<=opening<=selected['aperture'].max():continue
                    expected=10**np.interp(np.log10(opening),np.log10(selected['aperture']),np.log10(selected['flux']))
                    half=np.interp(np.log10(opening),np.log10(selected['aperture']),selected['half_stroke_width_log10'])
                    error=abs(np.log10(q/expected))
                    comparisons.append(dict(figure=3,h=h,scaled=scaled,opening=float(opening),volume_flow=float(q),published_flow=float(expected),relative_difference=float(abs(q/expected-1)),log10_difference=float(error),published_half_stroke_log10=float(half),within_digitized_half_stroke=bool(error<=half)))
            aperture=np.geomspace(2.5e-5,250,300);ax.loglog(aperture,aperture**3/12,'k-',lw=1,label=r'Discrete slit $a^3/12$')
            ax.axhline(200e-14,color='.5',ls=':',label='Intact matrix Darcy flux')
            ax.set(xlabel=r'Opening / $\ell_0$',ylabel=r'Volume flux / $q^*$',title=f'Figure 3({panel}): '+('published correction' if scaled else 'unscaled benchmark shear'));ax.legend(fontsize=8)
        fig.suptitle(r'One solid, explicit $\beta_s=0$: Wilson–Landis Figure 3 counterparts')
        fig.supxlabel(r'Dashed: published strokes; points: fresh solves. Fixed strip $200\ell_0$; selected $\lambda_c=1.0001$. Prescribed fields do not test propagation.',fontsize=8)
        book.savefig(fig);plt.close(fig)
    with table.open('x') as f:
        writer=csv.DictWriter(f,fieldnames=list(comparisons[0]));writer.writeheader();writer.writerows(comparisons)
    paths.extend([pdf,table,Path('references/pdfs/wilson-landis-2016-phase-field-modeling-hydraulic-fracture-journal.pdf')])
    series=[]
    for h in [.5,.25,.125]:
        for scaled in [False,True]:
            rows=[r for r in comparisons if r['h']==h and r['scaled']==scaled]
            series.append(dict(h=h,scaled=scaled,points=len(rows),maximum_relative_difference=max(r['relative_difference'] for r in rows),median_relative_difference=float(np.median([r['relative_difference'] for r in rows])),points_within_digitized_half_stroke=sum(r['within_digitized_half_stroke'] for r in rows)))
    result=dict(scope=__doc__,profiles=profile_errors,series=series,comparisons=comparisons,
                PDF=str(pdf),CSV=str(table),figure2_selected_reconstruction_not_fully_tabulated_in_source=True,
                digitization_is_not_an_exact_solution_or_convergence_certificate=True,
                coupled_material_reduction_or_propagation_agreement_established=False,
                bindings={str(p):sha(p) for p in paths})
    receipt.write_text(json.dumps(result,indent=2)+'\n');print(receipt,profile_errors,series,flush=True)


if __name__=='__main__':main()
