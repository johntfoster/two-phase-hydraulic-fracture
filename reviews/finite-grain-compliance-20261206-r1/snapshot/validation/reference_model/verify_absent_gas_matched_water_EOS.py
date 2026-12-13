"""Compiled domain witness for water with fixed absent gas.

At S_g=0 the restricted water energy, masses and forces do not depend on the
unused gas bulk modulus. Compare both continuations at positive pressure and
probe suction below the unused gas EOS bound while water and mineral remain
admissible. This does not diagnose an actual coupled solver failure.
"""
from pathlib import Path
import argparse,csv,hashlib,json,os,subprocess,time,copy
import numpy as np
from generate_one_solid_probe import one_solid_probe,reference_data
from damaged_grain_reference import properties


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--name',required=True)
    p.add_argument('--app',default='.agent-runtime/damaged-grain-compliance-cohort-r1/moose_app/four_phase_fracture-opt');a=p.parse_args()
    E=Path('validation/evidence/reference-model');out=E/(a.name+'.json');runtime=Path('.agent-runtime/reference-model')/a.name;output=Path('build/reference-model')/a.name
    assert not out.exists() and not runtime.exists() and not output.exists();runtime.mkdir();output.mkdir()
    app=Path(a.app).resolve();lib=(app.parent/'lib/libfour_phase_fracture-opt.so.0').resolve();sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest();digest=sha(lib)
    data=reference_data();data.G=np.array([1.,0.]);data.K=np.array([2.5,0.]);data.Ks=np.array([25.,1.]);data.phi0=np.array([.8,0.]);data.rho0=np.array([2.6,1.,.0012,1.]);data.Gc[:]=0.;data.ell=np.array([.1,1.]);data.fluid_bulk=np.array([1e5/1.2e9,2.2e9/1.2e9]);data.capillary_offset=data.capillary_curvature=0.;beta=1/25
    records=[];values={};paths=[Path(__file__),Path(__file__).with_name('generate_one_solid_probe.py'),Path(__file__).with_name('damaged_grain_reference.py'),Path('moose_app/src/materials/ADReferenceDamageEnergy.C'),app,lib]
    env=dict(os.environ,LD_PRELOAD=str(lib),OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1')
    for pressure in [1e5/1.2e9,-2e5/1.2e9]:
        for damage in [0.,1.]:
            reduced=copy.deepcopy(data);reduced.fluid_bulk[0]=0.
            expected=properties(np.eye(3),damage,np.zeros(3),pressure,0.,reduced,beta)
            for mode in ['physical_unused_gas','constant_unused_gas_density','water_matched_unused_gas']:
                case_data=copy.deepcopy(data)
                if mode=='constant_unused_gas_density':case_data.fluid_bulk[0]=0.
                elif mode=='water_matched_unused_gas':case_data.fluid_bulk[0]=case_data.fluid_bulk[1]
                label=f'p{int(round(pressure*1.2e9))}-d{int(damage)}-'+mode;deck=runtime/(label+'.i');base=output/label;log=runtime/(label+'.log')
                keys=one_solid_probe(deck,F=np.eye(3),d=damage,pw=pressure,saturation=0.,data=case_data)
                text=deck.read_text();marker='    type = ADReferenceDamageEnergy\n';assert text.count(marker)==1;deck.write_text(text.replace(marker,marker+f'    beta_s = {beta}\n'))
                observed={};command=[str(app),'--n-threads=1','-i',str(deck),'Outputs/file_base='+str(base)]
                with log.open('x') as stream:
                    child=subprocess.Popen(command,stdout=stream,stderr=subprocess.STDOUT,env=env)
                    while child.poll() is None:
                        try:
                            proc=Path('/proc',str(child.pid));maps={v.split()[-1] for v in (proc/'maps').read_text().splitlines() if 'libfour_phase_fracture-opt.so.' in v}
                            if maps and not observed:observed=dict(pid=child.pid,libraries={v:sha(v) for v in maps})
                        except (OSError,ProcessLookupError):pass
                        time.sleep(.005)
                assert observed and set(observed['libraries'].values())=={digest}
                rejection_expected=bool(pressure<0 and mode=='physical_unused_gas')
                row=dict(pressure=pressure,pressure_Pa=pressure*1.2e9,damage=damage,mode=mode,gas_saturation=0.,gas_bulk=case_data.fluid_bulk[0],beta_s=beta,water_density_ratio=1+pressure/data.fluid_bulk[1],reference_water_fraction=expected['fracture_water_fraction'],exit_code=child.returncode,observed_process=observed,rejection_expected=rejection_expected)
                if rejection_expected:
                    assert child.returncode!=0 and 'Fluid pressure gives nonpositive intrinsic density' in log.read_text()
                    row['expected_domain_rejection_observed']=True
                else:
                    assert child.returncode==0
                    csvpath=base.with_suffix('.csv');actual=list(csv.DictReader(csvpath.open()))[-1];paths.append(csvpath)
                    error=max(abs(float(actual[key])-expected[key])/max(1.,abs(expected[key])) for key in keys)
                    assert error<2e-6,error;row['maximum_scaled_water_restriction_error']=error
                    values[(pressure,damage,mode)]={key:float(actual[key]) for key in keys}
                records.append(row);paths.extend([deck,log]);print(label,child.returncode,flush=True)
    positive=1e5/1.2e9;invariance=max(abs(values[(positive,d,'physical_unused_gas')][k]-values[(positive,d,'constant_unused_gas_density')][k]) for d in [0.,1.] for k in values[(positive,d,'physical_unused_gas')]);assert invariance<1e-13
    negative=-2e5/1.2e9
    suction_invariance=max(abs(values[(negative,d,'constant_unused_gas_density')][k]-values[(negative,d,'water_matched_unused_gas')][k]) for d in [0.,1.] for k in values[(negative,d,'constant_unused_gas_density')]);assert suction_invariance<1e-13
    assert sha(lib)==digest
    result=dict(scope=__doc__,passed=True,records=records,positive_pressure_property_invariance_maximum=invariance,
        matched_water_EOS_suction_property_invariance_maximum=suction_invariance,
        matched_unused_gas_EOS_adds_no_water_density_bound=True,
        fixed_absent_gas_still_evaluates_EOS=True,reduced_water_reference_admissible_at_suction=True,
        present_gas_EOS_or_saturation_domain_changed=False,production_implementation_changed=False,
        actual_coupled_failure_cause_established=False,
        bindings={str(p):sha(p) for p in paths})
    out.write_text(json.dumps(result,indent=2)+'\n');print(out,True,flush=True)


if __name__=='__main__':main()
