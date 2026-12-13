"""Locate damage-regularization energy in fully audited KGD states.

Separate the local term and both spatial-gradient directions in the reference
energy from eq:ct-fracture-density. Regions use reference cell centers and
represent a diagnostic partition, not a tip energy-release integral. Sample
wake profiles only inside the verified rectangular core. The uniform 1D
minimum is a control; it is not a convergence result for the coupled crack.
"""
from pathlib import Path
import json,os
import numpy as np
from scipy.linalg import solve_banded
from circular_kgd_fields import Fields
from rectangular_core_lookup import RectangularCore
from verify_kgd_bracket_prefix import checked,sha
from extract_graded_circular_kgd_profiles import tips
from measure_kgd_pressure_and_damage_energy import density

def uniform_control(h,ell):
    # Minimize integral(d^2/ell + ell*d_y^2) with d(0)=1 and d(40ell)=0.
    n=round(40*ell/h);s=h/ell;diagonal=2/s+2*s/3;off=-1/s+s/6
    ab=np.zeros((3,n-1));ab[0,1:]=off;ab[1]=diagonal;ab[2,:-1]=off
    rhs=np.zeros(n-1);rhs[0]=-off;d=np.r_[1.,solve_banded((1,1),ab,rhs),0.]
    value=float(np.sum(s*(d[:-1]**2+d[:-1]*d[1:]+d[1:]**2)/3+np.diff(d)**2/s))
    expected=float(np.sqrt(1+s*s/12));error=abs(value-expected)/expected;assert error<1e-12
    return dict(h=h,ell=ell,half_domain=40*ell,numerical_two_sided_energy_over_Gc=value,semi_infinite_exact_discrete_ratio=expected,relative_error=error)

def main():
    os.sched_setaffinity(0,{10});E=Path('validation/evidence/reference-model');case='KGD-main-iteration80-accepted-step-r1';f=Fields(case)
    ap=E/(case+'-constraint-audits-r3-execution.json');audit=checked(ap);assert audit['passed'];paths=[Path(__file__),ap,f.receipt_path,f.exodus,Path(__file__).with_name('circular_kgd_fields.py'),Path(__file__).with_name('rectangular_core_lookup.py'),Path(__file__).with_name('measure_kgd_pressure_and_damage_energy.py')]
    for row in audit['stages']:
        gate=checked(row['receipt']);assert gate['passed'] and gate['bindings'][str(f.exodus)]==sha(f.exodus);paths.append(Path(row['receipt']))
    previous_path=E/'KGD-main-pressure-damage-energy-r1.json';previous=checked(previous_path);paths.append(previous_path)
    primary=np.array(tips(f,.5));core=RectangularCore(f.X,f.p['core_half_width'],f.p['core_height']);elements=np.arange(len(f.conn));centers=np.mean(f.X[:,:4],axis=1);Gc=f.p['Gc'];ell=f.p['ell_s'];records=[]
    for old in previous['records']:
        k=old['state'];tip=primary[k];measured=[]
        masks=dict(wake=centers[:,0]<.8*tip,tip_region=(centers[:,0]>=.8*tip)&(centers[:,0]<1.2*tip),ahead=centers[:,0]>=1.2*tip)
        for order in [3,5]:
            q,w=np.polynomial.legendre.leggauss(order);cell=np.zeros((len(elements),3));identity_error=0.
            for i,x in enumerate(q):
                for j,y in enumerate(q):
                    s=f.state(k,elements,x,y,material=True);g=np.linalg.solve(np.swapaxes(s['F'],-1,-2),s['grad_d'][...,None])[...,0]
                    parts=Gc*s['mineral_volume'][:,None]/2*np.column_stack([s['d']**2/ell,ell*g[:,0]**2,ell*g[:,1]**2])
                    total=density(s['F'],s['d'],s['grad_d'],s['mineral_volume'],Gc,ell)
                    identity_error=max(identity_error,float(np.max(abs(parts.sum(axis=1)-total))))
                    cell+=parts*(s['reference_det']*w[i]*w[j])[:,None]
            total=float(cell.sum());assert identity_error<1e-20
            totals=cell.sum(axis=0);regions={name:dict(bulk_cells=int(mask.sum()),quarter_energy_terms=cell[mask].sum(axis=0).tolist(),fraction_of_total=float(cell[mask].sum()/total)) for name,mask in masks.items()}
            beyond=centers[:,1]>f.p['core_height']
            measured.append(dict(order=order,quarter_energy_terms=totals.tolist(),quarter_total=total,two_sided_terms_per_contour_length_over_Gc=(2*totals/(Gc*tip)).tolist(),regions=regions,fraction_outside_rectangular_core_height=float(cell[beyond].sum()/total),density_identity_maximum_absolute_error=identity_error))
        expected=old['energies'][-1]['quarter_damage_energy'];assert abs(measured[-1]['quarter_total']/expected-1)<1e-12
        profiles=[];yy=np.linspace(0,f.p['core_height'],81)
        for fraction in [.1,.25,.5,.75,.9]:
            e,xi,eta=core.locate(np.full_like(yy,fraction*tip),yy);s=f.state(k,e,xi,eta)
            profiles.append(dict(reference_x_over_tip=fraction,reference_y=yy.tolist(),damage=s['d'].tolist(),stationary_unit_peak_AT2_profile=np.exp(-yy/ell).tolist(),profile_truncated_at_core_height=True))
        records.append(dict(state=k,normalized_time=float(f.times[k]/f.p['time_scale']),reference_half_damage_tip=float(tip),quadrature=measured,wake_damage_profiles=profiles))
        print('state',k,'terms',measured[-1]['two_sided_terms_per_contour_length_over_Gc'],'regions',{key:row['fraction_of_total'] for key,row in measured[-1]['regions'].items()},flush=True)
    result=dict(scope=__doc__,passed=True,case=case,energy_terms=['d_squared_over_ell','ell_times_spatial_dx_d_squared','ell_times_spatial_dy_d_squared'],energy_integrated_over_reference_volume=True,no_extra_J_factor=True,region_assignment='reference bulk cell centroid; wake x<0.8a, tip0.8a<=x<1.2a, ahead x>=1.2a',all_bulk_cells_partitioned=True,uniform_1D_controls=[uniform_control(h,ell) for h in [.5,.2]],records=records,nominal_Gc_recalibrated=False,pressure_discrepancy_cause_proven=False,spatial_convergence_verified=False,physical_aperture_inferred=False,bindings={str(p):sha(p) for p in paths})
    out=E/'KGD-main-damage-energy-partition-r1.json';assert not out.exists();out.write_text(json.dumps(result,indent=2)+'\n');print(out)

if __name__=='__main__':main()
