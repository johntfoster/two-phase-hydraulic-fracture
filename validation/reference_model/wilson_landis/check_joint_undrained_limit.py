"""Check the sealed intact response along two admissible benchmark data paths.

The previous sqrt(eta) porosity / eta storage path has a valid bounded-pressure
potential limit, but its B0^2/Sp remains nonzero. A path with B0 proportional
to porosity also removes the undrained stiffness correction. Both use the same
finite mineral equation and share the qualified eta=0.01 calibration.
"""
from pathlib import Path
import argparse
import hashlib
import json

import mpmath as mp


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--name',required=True)
    a=parser.parse_args();E=Path('validation/evidence/reference-model');target=E/(a.name+'.json');assert not target.exists()
    source=E/'KGD-preserved-porosity-pressure-rows-short-r1.json';run=json.loads(source.read_text())
    assert run['exit_code']==0 and run['all_ranks_library_verified']
    p=run['parameters'];assert p['beta_s']==0 and p['water_bulk']==0
    mp.mp.dps=70;K=mp.mpf(p['K']);Ks0=mp.mpf(p['K_s']);solid0=mp.mpf(p['reference_solid_fraction'])
    eta0=mp.mpf(p['opening_scale']);phi0=1-solid0;B0=1-K/Ks0;Sp0=(solid0-K/Ks0)/Ks0
    ratio=B0/phi0;cp=phi0/mp.sqrt(eta0);cs=Sp0/eta0
    assert ratio>1 and Sp0>0
    old_bulk_limit=K+cp*cp/cs
    rows=[]
    for path in ['bounded_pressure_potential','vanishing_undrained_correction']:
        for exponent in range(2,9):
            eta=mp.mpf(10)**(-exponent);phi=cp*mp.sqrt(eta);solid=1-phi
            if path=='bounded_pressure_potential':
                Sp=cs*eta;B=phi+2*K*Sp/(1-phi+mp.sqrt((1-phi)**2-4*K*Sp))
            else:B=ratio*phi
            Ks=K/(1-B);Sp=(solid-K/Ks)/Ks
            assert 0<phi<B<1 and Sp>0
            x=K/Ks;responses=[]
            for theta in [mp.mpf('-.03'),mp.mpf('.03')]:
                J=mp.exp(eta*theta);r=(J-phi)/solid;assert r>0
                pressure=(x*mp.log(J)-solid*mp.log(r))/(Sp*r)
                residual=solid*mp.log(r)+Sp*pressure*r-x*mp.log(J)
                assert abs(residual)<mp.mpf('1e-65')
                mean_stress=(K*mp.log(J)+x*pressure*r)/J-pressure
                measured_bulk=mean_stress/(eta*theta)
                responses.append(dict(log_volume_strain=float(eta*theta),pressure=float(pressure),pressure_over_eta=float(pressure/eta),
                    mean_Cauchy_stress=float(mean_stress),measured_mean_stress_tangent=float(measured_bulk),
                    linear_undrained_bulk=float(K+B*B/Sp),minimum_pore_fraction=float(phi/J),
                    mineral_residual=float(abs(residual)),fluid_volume_constraint_defect=float(abs(J-solid*r-phi))))
            rows.append(dict(path=path,eta=float(eta),reference_porosity=float(phi),intact_B=float(B),K_s=float(Ks),storage=float(Sp),
                undrained_correction=float(B*B/Sp),responses=responses))
    by_path={key:[r for r in rows if r['path']==key] for key in ['bounded_pressure_potential','vanishing_undrained_correction']}
    rates={key:[float(mp.log(mp.mpf(str(v[i]['undrained_correction']))/mp.mpf(str(v[i+1]['undrained_correction'])))/mp.log(10)) for i in range(len(v)-1)] for key,v in by_path.items()}
    old=by_path['bounded_pressure_potential'][-1];new=by_path['vanishing_undrained_correction'][-1]
    checks=dict(previous_path_nonzero_undrained_correction_detected=abs((K+mp.mpf(old['undrained_correction']))/old_bulk_limit-1)<mp.mpf('.001'),
        revised_path_undrained_correction_vanishes=new['undrained_correction']<.0002 and .49<rates['vanishing_undrained_correction'][-1]<.51,
        finite_stress_matches_linear_undrained_limit=all(abs(r['responses'][0]['measured_mean_stress_tangent']-r['responses'][0]['linear_undrained_bulk'])<1e-7 for r in [old,new]),
        revised_normalized_sealed_pressure_bounded=abs(new['responses'][0]['pressure_over_eta'])<4,
        previous_normalized_sealed_pressure_unbounded=abs(old['responses'][0]['pressure_over_eta'])>1000,
        positive_pore_fractions=all(v['minimum_pore_fraction']>0 for row in rows for v in row['responses']))
    paths=[Path(__file__),source,Path('sections/coupled_theory.tex'),Path('sections/wl_hydraulic_scaling.tex'),
           Path('agent_workflows/joint-impermeable-benchmark-limit.md'),Path(p['app']).parent/'src/materials/ADReferenceDamageEnergy.C']
    result=dict(scope=__doc__,passed=all(checks.values()),checks=checks,precision_decimal_digits=70,
        equations=dict(intact_storage='Sp=(B0-varphi0)/Ks',linear_undrained_bulk='Ku=K+B0^2/Sp',
            revised_path='varphi0=c_phi sqrt(eta); B0=(B0_base/varphi0_base) varphi0; Ks=K/(1-B0); Sp=(B0-varphi0)/Ks',
            sealed_mineral_volume='barJ=(J-varphi0)/phi_s0',sealed_pressure='p=[(K/Ks)logJ-phi_s0 log(barJ)]/(Sp barJ)',
            mean_stress='[K logJ+(K/Ks)p barJ]/J-p'),
        base_calibration=dict(eta=float(eta0),reference_porosity=float(phi0),intact_B=float(B0),K_s=float(Ks0),storage=float(Sp0)),
        B_to_porosity_ratio=float(ratio),previous_path_limiting_undrained_bulk=float(old_bulk_limit),revised_limiting_undrained_bulk=float(K),
        undrained_correction_orders=rates,records=rows,existing_bounded_pressure_potential_evidence_invalidated=False,
        existing_main_KGD_calibration_changed=False,constitutive_model_changed=False,compiled_path_and_coupled_convergence_verified=False,
        bindings={str(path):hashlib.sha256(path.read_bytes()).hexdigest() for path in paths})
    target.write_text(json.dumps(result,indent=2)+'\n');print(target,result['passed'],checks,
        'previous Ku limit',float(old_bulk_limit),'revised Ku limit',float(K),flush=True)
    assert result['passed'],'Preserve a failed undrained-limit check.'


if __name__=='__main__':main()
