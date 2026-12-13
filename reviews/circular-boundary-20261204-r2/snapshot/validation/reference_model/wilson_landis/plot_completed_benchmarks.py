"""Labeled plots of fresh completed benchmark stages; no archived solver curves."""
from pathlib import Path
import hashlib,json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

ROOT=Path('build/reference-model/wilson-landis');EVIDENCE=Path('validation/evidence/reference-model');PUBLISHED=Path('references/data/wilson-landis-published-curves')
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False})


def main():
    comparisons=[];artifacts=[]
    with PdfPages(ROOT/'completed-benchmark-stages.pdf') as pdf:
        profiles=json.loads((EVIDENCE/'fixed-strip-profiles.json').read_text())
        fig,axes=plt.subplots(1,2,figsize=(11,4.6),layout='constrained')
        for axis,record,source_name,panel in zip(axes,profiles['records'],('closed','open'),('a','b')):
            samples=np.genfromtxt(record['output_base']+'_profile_0001.csv',delimiter=',',names=True)
            physical=samples['x']-100+samples['disp']-record['opening']/2
            axis.plot(physical,samples['q'],label='New MOOSE flow')
            source=np.genfromtxt(PUBLISHED/f'fig2-{source_name}-flux.csv',delimiter=',',names=True)
            axis.plot(source['x'],source['value'],'k--',lw=1,label='Published digitized flow')
            twin=axis.twinx();twin.plot(physical,1-samples['damage'],color='tab:red',alpha=.7,label='Intactness');twin.set_ylim(0,1.05);twin.set_ylabel('Intactness $1-d$',color='tab:red')
            axis.set(xlim=(-4,4),xlabel='Current transverse coordinate / $\\ell_0$',ylabel='Relative volume flux / $w^*$',title=f'Figure 2({panel}): '+source_name+f' opening, $a/\\ell_0={record["opening"]:g}$')
            axis.legend(loc='upper left',fontsize=8)
        fig.suptitle('Wilson–Landis Figure 2: fresh fixed-state flow counterparts')
        fig.supxlabel('Matched flux-gradient closure; prescribed opening; $h/\\ell_0=0.25$, $\\kappa/\\ell_0^2=0.001$, selected cutoff $\\lambda_c=1.002$.',fontsize=8)
        path=ROOT/'figure-02-labeled.pdf';fig.savefig(path);pdf.savefig(fig);artifacts.append(path);plt.close(fig)

        sweep=json.loads((EVIDENCE/'fixed-strip.json').read_text());published=np.genfromtxt(PUBLISHED/'fig3-flux-curves.csv',delimiter=',',names=True)
        fig,axes=plt.subplots(1,2,figsize=(11,5.2),layout='constrained')
        for scaled,axis,panel in zip((False,True),axes,('a','b')):
            for h,color in zip((.5,.25,.125),('tab:purple','tab:green','tab:orange')):
                values=[r for r in sweep['records'] if r['h']==h and r['scaled']==scaled and r['opening']>0]
                aperture=np.array([r['opening'] for r in values]);flow=np.array([r['volume_flow'] for r in values])
                source=published[(abs(published['reference_cell_width']-h)<1e-8)&(published['scaled']==int(scaled))]
                axis.loglog(source['aperture'],source['flux'],'--',color=color,lw=1)
                axis.loglog(aperture,flow,'o',color=color,ms=4,label=f'New MOOSE $h/\\ell_0={h:g}$')
                valid=(aperture>=source['aperture'].min())&(aperture<=source['aperture'].max())
                predicted=10**np.interp(np.log10(aperture[valid]),np.log10(source['aperture']),np.log10(source['flux']))
                stroke=np.interp(np.log10(aperture[valid]),np.log10(source['aperture']),source['half_stroke_width_log10'])
                for a,q,qref,half in zip(aperture[valid],flow[valid],predicted,stroke):
                    comparisons.append({'figure':3,'h':h,'scaled':scaled,'opening':a,'flow':q,'published_flow':qref,'relative_difference':abs(q/qref-1),'log10_difference':abs(np.log10(q/qref)),'published_half_stroke_log10':half})
            a=np.geomspace(2.5e-5,250,300);axis.loglog(a,a**3/12,'k-',lw=1,label='Discrete slit $a^3/12$')
            axis.axhline(200e-14,color='grey',ls=':',label='Intact matrix Darcy flux')
            axis.set(xlabel='Crack opening / $\\ell_0$',ylabel='Volume flux / $q^*$',title='Figure 3: '+('scaled viscosity' if scaled else 'physical viscosity'));axis.legend(fontsize=8)
        fig.suptitle('Wilson–Landis Figure 3: published dashed curves and fresh MOOSE points')
        fig.supxlabel('Same new finite solid material; prescribed opening; matched flow only. Selected small-opening cutoff $\\lambda_c=1.0001$; cutoff sensitivity remains explicit.',fontsize=8)
        path=ROOT/'figure-03-labeled.pdf';fig.savefig(path);pdf.savefig(fig);artifacts.append(path);plt.close(fig)

        fig,axes=plt.subplots(1,2,figsize=(11,4.8),layout='constrained');consolidation=[]
        for n,steps in ((100,40),(200,80),(400,160)):
            case=json.loads((EVIDENCE/f'consolidation-explicit-n{n}-t{steps}.json').read_text());rows=case['records'];tau=np.array([r['tau'] for r in rows])
            for axis,key in zip(axes,('settlement','pressure')):axis.semilogx(tau,[r[key] for r in rows],label=f'New MOOSE {n} cells, {steps} steps')
            consolidation.append({'cells':n,'steps':steps,'max_settlement_error':max(r['settlement_error'] for r in rows),'max_pressure_error':max(r['pressure_error'] for r in rows)})
        for axis,key,panel in zip(axes,('settlement','pressure'),('c','d')):
            source=np.genfromtxt(PUBLISHED/f'fig4-explicit-{key}.csv',delimiter=',',names=True);axis.semilogx(source['dimensionless_time'],source['value'],'k:',label='Published explicit-surface curve')
            axis.semilogx(tau,[r['reference_'+key] for r in rows],'k--',lw=1,label='Independent Biot series')
            axis.set(xlabel='$\\tau=ct/(4L^2)$',ylabel='Surface displacement / $u^*$' if key=='settlement' else 'Far-boundary pressure / $p_0$',title=f'Figure 4({panel}): '+key,xlim=(1e-4,1));axis.legend(fontsize=8)
        fig.suptitle('Wilson–Landis Figure 4: explicit-surface finite-material reduction')
        fig.supxlabel('Listed effective storage matched with compressible water. The caption’s incompressibility and listed Poisson ratios are incompatible in Eq. (4.7). Diffuse-surface case pending.',fontsize=8)
        path=ROOT/'figure-04-explicit-labeled.pdf';fig.savefig(path);pdf.savefig(fig);artifacts.append(path);plt.close(fig)
    result={'scope':'completed benchmark stages only; Figures 1, 5–11 and the diffuse Figure 4 surface are not certified by this partial dossier','figure3_comparison_method':'log-linear interpolation of digitized published strokes; retain stroke uncertainty','figure3':comparisons,'figure4':consolidation,'artifacts':{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in artifacts}}
    (EVIDENCE/'completed-benchmark-stages.json').write_text(json.dumps(result,indent=2)+'\n')
    print('Wrote labeled Figure 2, Figure 3 and explicit-surface Figure 4 stages.')

if __name__=='__main__':main()
