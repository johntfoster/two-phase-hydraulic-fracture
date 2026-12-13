"""Compiled pressure reciprocity, compliance limit and pore-volume boundary.

Reciprocity uses independent pore-volume differences of the scalar mineral
root. Invalid compression states must be rejected, never clipped or relabeled.
These are material probes, not confined-flow or pressure-solver comparisons.
"""
from pathlib import Path
import argparse,csv,hashlib,json,os,subprocess,time
import numpy as np
from generate_one_solid_probe import one_solid_probe,reference_data
from damaged_grain_reference import evaluate


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--name',required=True);p.add_argument('--app',required=True);a=p.parse_args()
    root=Path('.agent-runtime/reference-model')/a.name;out=Path('validation/evidence/reference-model')/(a.name+'.json')
    assert not root.exists() and not out.exists();root.mkdir(parents=True)
    app=Path(a.app).resolve();lib=(app.parent/'lib/libfour_phase_fracture-opt.so.0').resolve()
    sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest();digest=sha(lib)
    env=dict(os.environ,LD_PRELOAD=str(lib),OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1');paths=[];executions=[]
    def run(label,data,F,d,pw,S,beta,reject=False):
        deck=root/(label+'.i');one_solid_probe(deck,data=data,F=F,d=d,pw=pw,saturation=S)
        text=deck.read_text();deck.write_text(text.replace('    type = ADReferenceDamageEnergy\n',f'    type = ADReferenceDamageEnergy\n    beta_s = {beta:.17g}\n'))
        log=root/(label+'.log');base=root/label;observed=None
        with log.open('w') as f:
            child=subprocess.Popen([str(app),'--n-threads=1','-i',str(deck),'Outputs/file_base='+str(base)],env=env,stdout=f,stderr=subprocess.STDOUT)
            while child.poll() is None:
                if observed is None:
                    try:
                        libs={str(Path(v.split()[-1]).resolve()) for v in Path('/proc',str(child.pid),'maps').read_text().splitlines() if 'libfour_phase_fracture-opt.so' in v}
                        if libs:observed={p:sha(p) for p in libs}
                    except FileNotFoundError:pass
                time.sleep(.01)
        assert observed=={str(lib):digest}
        rejected=child.returncode!=0 and 'Reference mineral state leaves inadmissible pore volume' in log.read_text()
        assert rejected if reject else child.returncode==0,str(log)
        executions.append(dict(case=label,beta_s=beta,exit_code=child.returncode,expected_rejection=reject,
            pore_volume_rejection=rejected,observed_libraries=observed));paths.extend([deck,log])
        if reject:return None
        path=Path(str(base)+'.csv');paths.append(path)
        return {k:float(v) for k,v in list(csv.DictReader(path.open()))[-1].items()}
    data=reference_data();F=np.array([[1.08,.04,0],[-.02,.98,0],[0,0,1.]]);q=np.zeros(3);hp=2e-5;hf=1e-5
    mixed=[]
    for choice,beta in [('zero',0.),('physical',1/float(data.Ks[0]))]:
        for d in [0.,.45,1.]:
            rows=[run(f'mixed-{choice}-d{d:g}-{sign}',data,F,d,.3+sign*hp,.25,beta) for sign in [-1,1]]
            def volume(f=F,damage=d):
                s=evaluate(f,damage,q,.3,.25,data,beta);return s['J']-data.phi0[0]*s['r']
            defects={};values={}
            for i in range(3):
                for j in range(3):
                    delta=np.zeros((3,3));delta[i,j]=hf
                    expected=-(volume(f=F+delta)-volume(f=F-delta))/(2*hf)
                    computed=(rows[1][f'fracture_P{i}{j}']-rows[0][f'fracture_P{i}{j}'])/(2*hp)
                    key=f'pressure_P{i}{j}';defects[key]=float(abs(computed-expected)/max(1.,abs(expected)))
                    values[key]=dict(expected=float(expected),computed=float(computed))
            expected=-(volume(damage=d+hf)-volume(damage=d-hf))/(2*hf)
            computed=(rows[1]['fracture_damage_force']-rows[0]['fracture_damage_force'])/(2*hp)
            defects['pressure_damage']=float(abs(computed-expected)/max(1.,abs(expected)))
            values['pressure_damage']=dict(expected=float(expected),computed=float(computed))
            mixed.append(dict(beta_s=beta,damage=d,passed=max(defects.values())<2e-6,defects=defects,values=values))
    sweep=[];beta0=1/float(data.Ks[0]);d=1.;F=np.diag([1.1,1.03,1.])
    for factor in [1.,.1,.01,1e-4,1e-6,0.]:
        beta=beta0*factor;row=run(f'limit-{factor:g}',data,F,d,.3,.25,beta)
        expected=evaluate(F,d,q,.3,.25,data,beta)['r'];actual=row['fracture_mineral_volume']
        error=abs(actual-expected)/abs(expected-1) if expected!=1 else abs(actual-1)
        sweep.append(dict(beta_s=beta,expected_r=expected,computed_r=actual,relative_response_error=float(error),passed=bool(error<2e-6)))
    assert all(abs(sweep[i+1]['computed_r']-1)<abs(sweep[i]['computed_r']-1) for i in range(len(sweep)-1))
    boundary=[];water=reference_data();water.Gc[:]=0.;water.fluid_bulk[:]=0.;water.capillary_offset=water.capillary_curvature=0.
    for choice,beta in [('zero',0.),('physical',beta0)]:
        for pressure in [.3,-.1]:
            r=evaluate(np.eye(3),1.,q,pressure,0.,water,beta)['r'];critical=float(water.phi0[0]*r)
            for sign in [-1,1]:
                target=critical+sign*.001;f=np.eye(3)*target**(1/3)
                state=evaluate(f,1.,q,pressure,0.,water,beta)
                row=run(f'boundary-{choice}-p{pressure:g}-{sign}',water,f,1.,pressure,0.,beta,reject=sign<0)
                error=abs(row['fracture_water_fraction']-state['pore']) if row else None
                boundary.append(dict(beta_s=beta,pressure=pressure,critical_J=critical,J=float(np.linalg.det(f)),
                    expected_pore=state['pore'],expected_rejection=sign<0,accepted_pore_error=error,
                    passed=bool(state['pore']<0 if sign<0 else state['pore']>0 and error<2e-6)))
    paths += [Path(__file__),Path(__file__).with_name('damaged_grain_reference.py'),Path(__file__).with_name('model.py'),
              Path(__file__).with_name('generate_one_solid_probe.py'),Path(__file__).with_name('generate_material_probe.py'),app,lib]
    passed=bool(all(r['passed'] for r in mixed+sweep+boundary) and sha(lib)==digest)
    out.write_text(json.dumps(dict(scope=__doc__,passed=passed,material_gate=2e-6,pressure_step=hp,reference_difference_step=hf,
        mixed_reciprocity=mixed,compliance_sweep=sweep,compression_boundary=boundary,executions=executions,
        physical_compliance_does_not_guarantee_unrestricted_positive_porosity=True,
        confined_boundary_flow_or_solver_comparison_verified=False,library_sha256=digest,
        bindings={str(p):sha(p) for p in paths}),indent=2)+'\n');print(out,passed,flush=True);assert passed


if __name__=='__main__':
    main()
