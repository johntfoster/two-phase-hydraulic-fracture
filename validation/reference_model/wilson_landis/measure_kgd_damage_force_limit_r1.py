"""Compare finite and Wilson--Landis limiting damage coefficients on saved fields.

This is a held-field coefficient and Q1 weak-vector diagnostic, not a coupled
small-strain solution or a bound on errors in pressure or propagation. Both
formulas use the actual saved displacement, pressure and damage; no field is
re-solved and no material parameter is fitted.
"""
from pathlib import Path
import gc, json, os
import numpy as np
from circular_kgd_fields import Fields
from batched_pressure_potential import evaluate
from verify_kgd_bracket_prefix import checked, sha


def coefficients(s, data):
    F, d, grad, p = [s[k] for k in ['F', 'd', 'grad_d', 'pressure']]
    G, K, Ks, phi, ell, Gcs, shape = [float(getattr(data, k)[0]) for k in ['G','K','Ks','phi0','ell','Gc','shape']]
    r = s['mineral_volume']
    chi_d = 6*d*(1-d)
    dg = 2*shape*(1-d)*np.log((shape-1)/shape)*np.exp(np.log((shape-1)/shape)*(1-d)**2)
    e = .5*np.log(np.linalg.eigvalsh(np.swapaxes(F,-1,-2)@F))
    tr = np.sum(e, axis=-1)
    lam = K-2*G/3
    plus = lam/2*np.maximum(tr,0)**2+G*np.sum(np.maximum(e,0)**2,axis=-1)
    minus = lam/2*np.minimum(tr,0)**2+G*np.sum(np.minimum(e,0)**2,axis=-1)
    dev = 2*(e-tr[:,None]/3)
    drained = G/2*np.sum(np.expm1(dev)-dev,axis=-1)+K/2*tr**2
    spectral = plus+minus
    elastic_d = np.where(spectral<1e-24*(K+G),dg*plus,
                         dg*plus*drained/np.where(spectral==0,1,spectral))
    inv = np.linalg.inv(F)
    spatial = np.einsum('eji,ej->ei',inv,grad)
    h = Gcs/2*(d*d/ell+ell*np.sum(spatial**2,axis=-1))
    P = (p+h)*r
    C = (phi-K/Ks)/Ks
    finite = np.stack([elastic_d,-P*(K/Ks)*chi_d*tr,
                       P*P*C*chi_d/2,phi*r*Gcs*d/ell],axis=-1)
    micro_finite = phi*r[:,None]*Gcs*ell*np.einsum('eij,ej->ei',inv,spatial)
    H = F-np.eye(3)
    eps = (H+np.swapaxes(H,-1,-2))/2
    eig = np.linalg.eigvalsh(eps)
    trace = np.trace(eps,axis1=-2,axis2=-1)
    plus_linear = lam/2*np.maximum(trace,0)**2+G*np.sum(np.maximum(eig,0)**2,axis=-1)
    limit = np.stack([dg*plus_linear,-p*(K/Ks)*chi_d*trace,
                      p*p*C*chi_d/2,phi*Gcs*d/ell],axis=-1)
    micro_limit = phi*Gcs*ell*grad
    return finite, limit, micro_finite, micro_limit


def main():
    os.sched_setaffinity(0,{0});os.nice(15)
    E=Path('validation/evidence/reference-model')
    cases=['KGD-constraint-profile-range-mpi4-t0p51002-r2',
           'KGD-eta0p005-matched-schedule-to0p51002-r1',
           'KGD-predictor-profile-t2p51002-r1']
    records=[];paths=[Path(__file__),Path(__file__).with_name('circular_kgd_fields.py'),
        Path(__file__).with_name('batched_pressure_potential.py'),Path('moose_app/src/materials/ADReferenceDamageEnergy.C'),
        Path('moose_app/src/kernels/ADFractureWeakBalance.C'),Path('sections/reference_equations.tex')]
    for case in cases:
        ap=E/(case+'-constraint-audits-r3-execution.json');audit=checked(ap)
        assert audit['passed'] and audit['physical_tolerances_unchanged']
        f=Fields(case);assert f.p['beta_s']==0 and f.p['regime']=='toughness'
        for row in audit['stages']:
            gate=checked(row['receipt']);assert gate['passed'] and gate['bindings'].get(str(f.exodus))==sha(f.exodus)
        k=len(f.times)-1;elements=np.arange(len(f.conn));nodes=f.conn[:,:4]
        sums=np.zeros((3,4));micro_sums=np.zeros(3)
        vf=np.zeros(len(f.points));vl=np.zeros_like(vf);terms=np.zeros((4,len(vf)))
        q,w=np.polynomial.legendre.leggauss(3);controls=[]
        for i,x in enumerate(q):
            for j,y in enumerate(q):
                s=f.state(k,elements,x,y,material=True)
                finite,limit,mf,ml=coefficients(s,f.data)
                measure=s['reference_det']*w[i]*w[j]
                sums[0]+=np.sum(measure[:,None]*finite**2,axis=0)
                sums[1]+=np.sum(measure[:,None]*limit**2,axis=0)
                sums[2]+=np.sum(measure[:,None]*(finite-limit)**2,axis=0)
                micro_sums += [np.sum(measure*np.sum(z*z,axis=-1)) for z in [mf,ml,mf-ml]]
                ef=s['P']*np.sum(finite,axis=-1)[:,None]+np.einsum('eni,ei->en',s['B'],mf[:,:2])
                el=s['P']*np.sum(limit,axis=-1)[:,None]+np.einsum('eni,ei->en',s['B'],ml[:,:2])
                np.add.at(vf,nodes.ravel(),(measure[:,None]*ef).ravel())
                np.add.at(vl,nodes.ravel(),(measure[:,None]*el).ravel())
                for t in range(4):np.add.at(terms[t],nodes.ravel(),(measure[:,None]*s['P']*limit[:,t,None]).ravel())
                if i==j==1:
                    ids=np.flatnonzero((s['d']>1e-3)&(s['d']<.999))
                    ids=ids[np.linspace(0,len(ids)-1,min(len(ids),32)).astype(int)]
                    assert len(ids)>0
                    step=1e-4
                    upper=evaluate(s['F'][ids],s['d'][ids]+step,s['grad_d'][ids],s['pressure'][ids],f.data)['potential']
                    lower=evaluate(s['F'][ids],s['d'][ids]-step,s['grad_d'][ids],s['pressure'][ids],f.data)['potential']
                    fd=(upper-lower)/(2*step);actual=np.sum(finite[ids],axis=-1)
                    scale=max(np.max(abs(actual)),f.p['Gc']/f.p['ell_s'])
                    error=float(np.max(abs(fd-actual))/scale)
                    assert error<2e-5,error
                    controls.append(dict(samples=len(ids),step=step,maximum_derivative_difference_over_force_scale=error))
        lf,ll,ld=np.sqrt(sums);mfn,mln,mdn=np.sqrt(micro_sums)
        finite_weak_norm=float(np.linalg.norm(vf));limit_weak_norm=float(np.linalg.norm(vl));difference=float(np.linalg.norm(vf-vl))
        local_reference_scale=float(np.sum(ll));micro_reference_scale=float(mln)
        row=dict(case=case,state=k,opening_scale=f.p['opening_scale'],normalized_volume=float(f.times[k]/f.p['time_scale']),
            local_components=['degraded_elastic','pressure_strain','pressure_storage','local_fracture'],
            finite_component_L2=lf.tolist(),limit_component_L2=ll.tolist(),difference_component_L2=ld.tolist(),
            local_coefficient_difference_over_sum_limit_component_norms=float(np.sum(ld)/local_reference_scale),
            microstress_relative_L2_difference=float(mdn/micro_reference_scale),
            finite_Q1_weak_vector_norm=finite_weak_norm,limit_Q1_weak_vector_norm=limit_weak_norm,
            Q1_weak_vector_difference_norm=difference,
            Q1_weak_difference_over_limit_vector_norm=difference/max(limit_weak_norm,1e-300),
            independent_relaxed_potential_derivative_controls=controls,
            nodes_with_any_support=len(np.unique(nodes)),quadrature_points_per_direction=3,
            active_or_prescribed_reaction_nodes_included=True)
        records.append(row);paths += [ap,f.receipt_path,f.exodus]
        print(case,row['local_coefficient_difference_over_sum_limit_component_norms'],row['microstress_relative_L2_difference'],row['Q1_weak_difference_over_limit_vector_norm'],flush=True)
        del f;gc.collect()
    out=E/'KGD-held-field-damage-force-limit-r1.json';assert not out.exists()
    result=dict(scope=__doc__,diagnostic_completed=True,records=records,
        equation_trace=['eq:ct-native-wl-limit-damage','eq:ct-damage-force'],
        physical_or_nonlinear_tolerances_changed=False,coupled_pressure_error_bounded=False,
        independent_compiled_material_probe=False,full_KGD_agreement_verified=False,
        canonical_manuscript_changed=False,bindings={str(p):sha(p) for p in paths})
    out.write_text(json.dumps(result,indent=2)+'\n');print(out,flush=True)


if __name__=='__main__':main()
