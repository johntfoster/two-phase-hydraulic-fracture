"""Labeled fixed-state profile, mesh convergence and inner-limit comparison."""
from pathlib import Path
import argparse,hashlib,json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import NullFormatter
from netCDF4 import Dataset,chartostring
from diffuse_brinkman_strip import Strip,solve


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--name',required=True)
    p.add_argument('--compiled',default='compiled-diffuse-strip-r2');p.add_argument('--reference',default='diffuse-brinkman-strip-reference-r1')
    p.add_argument('--asymptote',default='diffuse-strip-inner-asymptote-r1');a=p.parse_args()
    E=Path('validation/evidence/reference-model');out=E/(a.name+'.json');assert not out.exists()
    inputs=[E/(name+'.json') for name in [a.compiled,a.reference,a.asymptote]]
    compiled,reference,asymptote=[json.loads(path.read_text()) for path in inputs]
    assert all(r['passed'] for r in [compiled,reference,asymptote])
    case=Strip();solution,_=solve(case);y=np.linspace(-20e-6,20e-6,1001)
    velocity=case.pressure_gradient_magnitude*case.scale**2/case.viscosity*solution.sol(abs(y)/case.scale)[0]
    plt.rcParams.update({'font.size':14,'axes.titlesize':14,'axes.labelsize':14})
    fig,axes=plt.subplots(1,3,figsize=(13,4.5),layout='constrained')
    axes[0].plot(y*1e6,velocity*1e3,'k-',lw=1.7,label='Independent BVP')
    field_paths=[]
    for row in compiled['records']:
        path=Path('build/reference-model')/(row['execution_receipt']+'.e');field_paths.append(path)
        with Dataset(path) as f:
            x=np.asarray(f['coordx'][:]);names=list(chartostring(f['name_nod_var'][:]))
            q=np.asarray(f[f'vals_nod_var{names.index("q")+1}'][-1]);order=np.argsort(x)
            choose=order[abs(x[order])<=20e-6]
            axes[0].plot(x[choose]*1e6,q[choose]/case.fraction*1e3,'--',lw=.9,label=f"{row['cells']} elements")
    axes[0].set(xlabel='Current normal coordinate [μm]',ylabel='Intrinsic velocity [mm/s]',title='(a) Prescribed diffuse strip')
    axes[0].legend(fontsize=11)
    spacing=np.array([r['reference_normal_spacing_m']/case.scale for r in compiled['records']])
    axes[1].loglog(spacing,[r['relative_profile_error'] for r in compiled['records']],'o-',label='Velocity profile')
    axes[1].loglog(spacing,[r['relative_integrated_flux_error'] for r in compiled['records']],'s-',label='Integrated phase flux')
    axes[1].set(xlabel='Element spacing / inner scale',ylabel='Relative error',title='(b) Flow-row refinement')
    axes[1].set_xticks(sorted(spacing))
    axes[1].set_xticklabels([f'{value:.2f}' for value in sorted(spacing)])
    axes[1].xaxis.set_minor_formatter(NullFormatter())
    axes[1].legend(fontsize=11)
    rows=[r for r in asymptote['records'] if r['length_m']==case.length]
    permeability=[r['permeability_m2'] for r in rows]
    axes[2].loglog(permeability,[r['actual_excess_flux_m2_s']/case.pressure_gradient_magnitude for r in rows],'o-',label='Full diffuse profile')
    axes[2].loglog(permeability,[r['inner_asymptotic_excess_flux_m2_s']/case.pressure_gradient_magnitude for r in rows],'--',label='Inner limit, κ exponent 3/4')
    axes[2].set(xlabel='Permeability [m²]',ylabel='Excess flux / gradient [m³ Pa⁻¹ s⁻¹]',title='(c) Separate diffuse flow scale')
    axes[2].legend(fontsize=11)
    for ax in axes:ax.grid(True,alpha=.25)
    fig.suptitle('Stationary skeleton; uniform current water fraction 0.2; prescribed exponential damage',fontsize=16)
    base=Path('build/reference-model')/a.name;pdf=base.with_suffix('.pdf');png=base.with_suffix('.png')
    assert not pdf.exists() and not png.exists();fig.savefig(pdf);fig.savefig(png,dpi=160);plt.close(fig)
    paths=[Path(__file__),Path(__file__).with_name('diffuse_brinkman_strip.py'),*inputs,*field_paths]
    out.write_text(json.dumps(dict(scope=__doc__,physical_aperture_or_propagation_verified=False,
        artifacts={str(path):hashlib.sha256(path.read_bytes()).hexdigest() for path in [pdf,png]},
        bindings={str(path):hashlib.sha256(path.read_bytes()).hexdigest() for path in paths}),indent=2)+'\n');print(pdf)


if __name__=='__main__':main()
