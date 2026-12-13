"""Measure pressure variation and damage-regularization energy in audited KGD fields.

The energy is the component in eq:ct-fracture-density, not a measured critical
energy release rate. Ratios to contour extension include diffuse-tip and wake
changes. They cannot by themselves attribute a pressure discrepancy to mesh,
time integration or the constitutive law. No physical slit width is inferred.
"""
from pathlib import Path
import argparse,json,os
import numpy as np
from circular_kgd_fields import Fields,basis
from rectangular_core_lookup import RectangularCore
from verify_kgd_bracket_prefix import checked,sha


def density(F,d,grad,r,Gc,ell):
    spatial=np.linalg.solve(np.swapaxes(F,-1,-2),grad[...,None])[...,0]
    return Gc*r*(d*d/ell+ell*np.sum(spatial*spatial,axis=-1))/2


def analytical_control():
    L,ell,Gc,r,stretch=3.7,2.,7.,.92,np.diag([1.2,.8,1.])
    total=0.;positions=np.array([[-1,-1],[1,-1],[1,1],[-1,1],[0,-1],[1,0],[0,1],[-1,0],[0,0]])
    for lo,hi in [(0.,L/2),(L/2,L)]:
        X=np.column_stack([(positions[:,0]+1)/2,lo+(positions[:,1]+1)*(hi-lo)/2])
        u=X@(stretch[:2,:2]-np.eye(2)).T;dc=1-X[:4,1]/L
        q,w=np.polynomial.legendre.leggauss(2)
        for i,x in enumerate(q):
            for j,y in enumerate(q):
                N,G,P,B=basis(x,y);jac=X.T@G[0];inv=np.linalg.inv(jac)
                F=np.eye(3);F[:2,:2]+=u.T@(G[0]@inv)
                grad=np.zeros(3);grad[:2]=dc@(B[0]@inv)
                total+=float(density(F,float(P[0]@dc),grad,r,Gc,ell))*np.linalg.det(jac)*w[i]*w[j]
    expected=Gc*r*(L/(3*ell)+ell/(stretch[1,1]**2*L))
    error=abs(2*total-expected)/expected
    assert error<2e-14,error
    return dict(passed=True,finite_affine_map=True,linear_Q1_damage=True,constant_prescribed_mineral_volume=r,
        analytic_two_sided_energy_per_reference_length=expected,numerical=2*total,relative_error=error,
        mineral_equation_verified_by_this_control=False)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('case');p.add_argument('--profiles',required=True);p.add_argument('--name',required=True);p.add_argument('--cpu',type=int,default=14)
    a=p.parse_args();os.sched_setaffinity(0,{a.cpu})
    E=Path('validation/evidence/reference-model');out=E/(a.name+'.json');assert not out.exists()
    suite_path=E/(a.case+'-constraint-audits-r3-execution.json');suite=checked(suite_path);assert suite['passed']
    for row in suite['stages']:assert checked(row['receipt'])['passed']
    pp=E/(a.profiles+'.json');profiles=checked(pp);assert profiles['case']==a.case
    f=Fields(a.case);assert f.p['beta_s']==0 and f.p['regime']=='toughness'
    for row in suite['stages']:assert checked(row['receipt'])['bindings'].get(str(f.exodus))==sha(f.exodus)
    tip=np.array(profiles['reference_coordinate_tip_threshold_histories']['0.5']);assert np.all(tip>0)
    ids=sorted(set([0,len(f.times)-1,*[r['selected_accepted_state'] for r in profiles['target_profiles'] if r['available']]]))
    core=RectangularCore(f.X,f.p['core_half_width'],f.p['core_height'])
    records=[];elements=np.arange(len(f.conn));Gc=f.p['Gc'];ell=f.p['ell_s']
    for k in ids:
        energies=[]
        for order in [3,5]:
            q,w=np.polynomial.legendre.leggauss(order);actual=frozen=0.
            for i,x in enumerate(q):
                for j,y in enumerate(q):
                    s=f.state(k,elements,x,y,material=True)
                    measure=s['reference_det']*w[i]*w[j]
                    actual+=float(np.sum(measure*density(s['F'],s['d'],s['grad_d'],s['mineral_volume'],Gc,ell)))
                    frozen+=float(np.sum(measure*Gc*(s['d']**2/ell+ell*np.sum(s['grad_d']**2,axis=-1))/2))
            energies.append(dict(quadrature_points_per_direction=order,quarter_damage_energy=actual,quarter_reference_metric_unit_mineral_energy=frozen))
        fractions=np.array([0.,.1,.25,.5,.75,.9]);xx=fractions*tip[k]
        e,xi,eta=core.locate(xx,0.);s=f.state(k,e,xi,eta)
        pressure=s['pressure']/f.p['sigma0']
        endpoint=.8*tip[k];edges=np.unique(np.r_[core.x[(core.x>=0)&(core.x<endpoint)],endpoint]);q,w=np.polynomial.legendre.leggauss(2)
        integral=0.
        for x0,x1 in zip(edges[:-1],edges[1:]):
            e,xi,eta=core.locate((x0+x1)/2+q*(x1-x0)/2,0.)
            integral+=float(np.dot(w,f.state(k,e,xi,eta)['pressure']))*(x1-x0)/2/f.p['sigma0']
        observed=(f.global_values['pressure_continuous'][k]+f.global_values['pressure_enrichment'][k])/f.p['sigma0']
        assert abs(pressure[0]-observed)<1e-10
        energy=energies[-1]['quarter_damage_energy']
        records.append(dict(state=k,normalized_time=float(f.times[k])/f.p['time_scale'],half_damage_reference_tip=float(tip[k]),
            energies=energies,relative_quadrature_difference=abs(energies[0]['quarter_damage_energy']-energy)/max(abs(energy),1e-30),
            two_sided_energy_per_contour_length_over_nominal_Gc=2*energy/(Gc*tip[k]),
            reference_metric_energy_per_contour_length_over_nominal_Gc=2*energies[-1]['quarter_reference_metric_unit_mineral_energy']/(Gc*tip[k]),
            reference_x_over_tip=fractions.tolist(),centerline_pressure_over_sigma0=pressure.tolist(),
            mean_pressure_on_first_80_percent_over_sigma0=integral/endpoint,
            inlet_minus_mean_over_sigma0=observed-integral/endpoint))
    wp=E/(a.case+'-stable-enrichment-constraint-work-r1.json');work=checked(wp);assert work['passed']
    assert len(work['records'])==len(f.times)-1
    intervals=[]
    for left,right in zip(records[:-1],records[1:]):
        k0,k1=left['state'],right['state'];delta=right['energies'][-1]['quarter_damage_energy']-left['energies'][-1]['quarter_damage_energy']
        cone=sum((f.times[k]-f.times[k-1])*work['records'][k-1]['discrete_constraint_work'] for k in range(k0+1,k1+1))
        intervals.append(dict(states=[k0,k1],incremental_damage_energy_over_nominal_Gc_times_contour_extension=2*delta/(Gc*(tip[k1]-tip[k0])),
            quarter_signed_constraint_energy=float(cone),quarter_damage_energy_change=delta,
            signed_constraint_energy_over_damage_energy_change=float(cone/delta)))
    paths=[Path(__file__),f.receipt_path,f.exodus,suite_path,pp,wp,Path(__file__).with_name('circular_kgd_fields.py'),Path('moose_app/src/materials/ADReferenceDamageEnergy.C')]
    result=dict(scope=__doc__,passed=True,analytical_control=analytical_control(),case=a.case,records=records,intervals=intervals,
        equation='eq:ct-fracture-density',reference_bulk_Gc_equals_reference_solid_fraction_times_intrinsic_Gcs=True,
        actual_energy_formula='reference_bulk_Gc * mineral_volume * (d^2/ell_s + ell_s*|F^-T grad_X d|^2)/2',
        quarter_symmetry_accounted=True,critical_energy_release_rate_measured=False,pressure_discrepancy_cause_established=False,
        physical_opening_or_new_mesh_time_convergence_verified=False,bindings={str(p):sha(p) for p in paths})
    out.write_text(json.dumps(result,indent=2)+'\n');print(out,flush=True)
    for r in records:print(r['state'],r['two_sided_energy_per_contour_length_over_nominal_Gc'],r['inlet_minus_mean_over_sigma0'],flush=True)


if __name__=='__main__':main()
