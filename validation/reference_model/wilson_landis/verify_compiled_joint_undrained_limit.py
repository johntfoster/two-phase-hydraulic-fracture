"""Verify the sealed intact path control in the existing compiled finite material.

Prescribed plane-strain compression and extension retain constant reference
water volume. Compare the mean Cauchy stress with the exact finite mineral
equation. This material check does not solve hydraulic fracture or establish
full AD tangent, mesh or propagation convergence.
"""
from pathlib import Path
import argparse
import csv
import json
import os
import subprocess
import time

import mpmath as mp
from verify_compiled_joint_limit import deck,sha


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--name',required=True)
    parser.add_argument('--app',required=True);parser.add_argument('--cpu',type=int,default=6);a=parser.parse_args()
    E=Path('validation/evidence/reference-model');source=E/'KGD-joint-material-undrained-limit-r1.json';analytic=json.loads(source.read_text());assert analytic['passed']
    for p,h in analytic['bindings'].items():assert sha(p)==h,p
    root=Path('.agent-runtime/reference-model/wilson-landis')/a.name;output=Path('build/reference-model/wilson-landis')/a.name;receipt=E/(a.name+'.json')
    assert not root.exists() and not output.exists() and not receipt.exists();root.mkdir();output.mkdir()
    os.sched_setaffinity(0,{a.cpu});mp.mp.dps=70
    app=Path(a.app).resolve();lib=app.parent/'lib/libfour_phase_fracture-opt.so.0';digest=sha(lib)
    assert digest=='f79f04a964e664433c6c673316f7dcf7b783399ac11807743939f6bba34284a5'
    env=dict(os.environ,LD_PRELOAD=str(lib),OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
    exact=lambda v:mp.mpf(float(v))
    G,K=mp.mpf('.375'),mp.mpf('.625');records=[];paths=[Path(__file__),source,Path(__file__).with_name('verify_compiled_joint_limit.py'),app,lib]
    for row in analytic['records']:
        eta=mp.mpf(str(row['eta']))
        if eta not in [mp.mpf('.01'),mp.mpf('.0001'),mp.mpf('.000001')]:continue
        solid=exact(1-row['reference_porosity']);phi=1-solid;Ks=exact(row['K_s']);x=K/Ks;Sp=(solid-x)/Ks
        assert Sp>0
        for theta in [mp.mpf('-.03'),mp.mpf('.03')]:
            H=exact(mp.expm1(eta*theta/2));F=mp.diag([1+H,1+H,1]);J=mp.det(F);r=(J-phi)/solid
            pressure=exact((x*mp.log(J)-solid*mp.log(r))/(Sp*r))
            # Evaluate the exact root at the rounded input pressure as well.
            r0=mp.exp(x*mp.log(J)/solid);z=Sp*pressure*r0/solid
            mineral=r0 if z==0 else r0*mp.lambertw(z)/z
            expected_mean=(K*mp.log(J)+x*pressure*mineral)/J-pressure
            expected_bulk=expected_mean/mp.log(J)
            label=row['path']+'-eta'+str(eta).replace('.','p')+('-compression' if theta<0 else '-extension')
            input_path=root/(label+'.i');input_path.write_text(deck(F,0,pressure,G,K,Ks,solid,mp.mpf('9.375e-7')*eta**2/solid))
            base=output/label;log=root/(label+'.log');observed=None
            with log.open('x') as stream:
                child=subprocess.Popen([str(app),'--n-threads=1','-i',str(input_path),'Outputs/file_base='+str(base)],stdout=stream,stderr=subprocess.STDOUT,env=env)
                while child.poll() is None:
                    try:
                        proc=Path('/proc',str(child.pid));loaded={v.split()[-1] for v in proc.joinpath('maps').read_text().splitlines() if 'libfour_phase_fracture-opt.so.' in v}
                        if loaded and observed is None:observed=dict(pid=child.pid,birth_ticks=int(proc.joinpath('stat').read_text().rsplit(')',1)[1].split()[19]),libraries={p:sha(p) for p in loaded})
                    except (FileNotFoundError,ProcessLookupError):pass
                    time.sleep(.01)
            assert child.returncode==0,f'Preserve failed material probe: {log}'
            assert observed and set(observed['libraries'].values())=={digest}
            values={key:mp.mpf(value) for key,value in list(csv.DictReader(base.with_suffix('.csv').open()))[-1].items()}
            mean=sum(values[f'fracture_P{i}{i}']*F[i,i] for i in range(3))/(3*values['fracture_J'])
            actual_bulk=mean/mp.log(J);bulk_error=float(abs(actual_bulk-expected_bulk))
            volume_error=float(abs(values['fracture_water_reference_mass']-phi)/phi)
            passed=bulk_error<2e-6 and volume_error<2e-6 and values['fracture_water_fraction']>0 and values['fracture_gas_fraction']==0
            records.append(dict(case=label,path=row['path'],eta=float(eta),passed=passed,
                compiled_mean_stress_secant_bulk=float(actual_bulk),exact_finite_mean_stress_secant_bulk=float(expected_bulk),linear_undrained_bulk=float(K+(1-x)**2/Sp),
                absolute_bulk_error=bulk_error,relative_sealed_water_volume_defect=volume_error,
                pore_fraction=float(values['fracture_water_fraction']),observed_process=observed))
            paths += [input_path,log,base.with_suffix('.csv')];print(label,passed,bulk_error,volume_error,flush=True)
    result=dict(scope=__doc__,passed=len(records)==12 and all(r['passed'] for r in records) and sha(lib)==digest,
        records=records,material_value_gate=2e-6,library_sha256=digest,library_unchanged=sha(lib)==digest,
        constitutive_model_changed=False,coupled_fracture_or_full_AD_tangent_verified=False,
        bindings={str(p):sha(p) for p in paths})
    receipt.write_text(json.dumps(result,indent=2)+'\n');print(receipt,result['passed'],flush=True)
    assert result['passed'],'Preserve failed compiled sealed-path evidence.'


if __name__=='__main__':main()
