"""Source-grounded Figure 7 target profiles; coupled MOOSE comparison remains open."""
from pathlib import Path
import hashlib,json
import numpy as np
from scipy.integrate import quad
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from kgd import parameters


def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p=parameters('toughness');published=Path('references/data/wilson-landis-published-curves')
    fig,axes=plt.subplots(1,2,figsize=(11,4.6),layout='constrained');records=[]
    for length,color in zip((25,50,75),('tab:blue','tab:orange','tab:green')):
        pressure=p['KIc']/np.sqrt(np.pi*length)
        volume=2*np.sqrt(np.pi)*p['KIc']*length**1.5/p['Eprime']
        half_opening=lambda x:2*pressure/p['Eprime']*np.sqrt(np.maximum(length**2-np.asarray(x)**2,0))
        integrated=4*quad(half_opening,0,length,epsabs=1e-12)[0]
        assert abs(integrated-volume)<1e-11
        x=np.linspace(0,100,801)
        axes[0].plot(x,half_opening(x),'--',color=color,label=f'LEFM, a={length}')
        source=published/f'fig7-toughness-{length}.csv'
        points=np.genfromtxt(source,delimiter=',',names=True)
        axes[0].plot(points['x'],points['upper_face_displacement'],color=color,label=f'Published, a~{length}')
        expected=half_opening(points['x']);error=points['upper_face_displacement']-expected
        # Tip position is only approximately specified in the source legend.
        # Report both the entire extracted curve and the interior x<=0.9a.
        interior=points['x']<=.9*length
        records.append(dict(nominal_half_length=length,reference_full_volume=volume,
            reference_pressure_over_sigma0=pressure/p['sigma0'],reference_center_upper_face_displacement=float(half_opening(0)),
            integrated_full_volume=integrated,volume_defect=abs(integrated-volume),
            maximum_absolute_profile_difference=float(np.max(abs(error))),
            interior_normalized_rms_difference=float(np.sqrt(np.mean(error[interior]**2))/half_opening(0)),
            published_stroke_half_width_maximum=float(points['half_stroke_width'].max()),
            published_curve=str(source),published_curve_sha256=digest(source)))
        source=published/f'fig7-viscosity-{length}.csv';points=np.genfromtxt(source,delimiter=',',names=True)
        axes[1].plot(points['x'],points['upper_face_displacement'],color=color,label=f'Published, a~{length}')
        records[-1].update(viscosity_curve=str(source),viscosity_curve_sha256=digest(source))
    for ax,panel,title in zip(axes,'ab',('Toughness: published curves and inviscid reference','Viscosity: published targets')):
        ax.set(xlabel=r'Position $x/\ell_0$',ylabel=r'Upper-face displacement $u_y/\ell_0$',title=f'Figure 7({panel}): {title}',xlim=(0,100))
        ax.grid(alpha=.2);ax.legend(fontsize=7)
    fig.suptitle('Wilson–Landis Figure 7: opening-profile targets at approximate half-lengths 25, 50 and 75',fontsize=12)
    fig.supxlabel('Published curves and independent reference only. New finite-deformation MOOSE profiles at these lengths remain pending.',fontsize=9)
    target=Path('build/reference-model/wilson-landis/figure-07-reference-targets-labeled.pdf');fig.savefig(target);plt.close(fig)
    result=dict(scope='Independent inviscid toughness reference and published Figure 7 opening targets; no new coupled MOOSE propagation result',
        source_location='Wilson–Landis journal page 284, Figure 7; legend specifies approximate crack half-lengths, not injection times or volumes',
        source_pdf_sha256=digest(Path('references/pdfs/wilson-landis-2016-phase-field-modeling-hydraulic-fracture-journal.pdf')),
        displacement_convention='upper-face displacement, half of the symmetric full opening; full crack volume is four times its positive-half-axis integral',
        parameters=p,cases=records,artifact=str(target),artifact_sha256=digest(target),driver_sha256=digest(Path(__file__)))
    Path('validation/evidence/reference-model/figure-07-reference-targets-labeled.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
