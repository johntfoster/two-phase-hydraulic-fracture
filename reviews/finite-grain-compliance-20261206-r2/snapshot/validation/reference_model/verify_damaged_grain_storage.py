"""Prescribed finite-compliance mass increments against 90-digit mineral roots.

Uniform constant damage/pressure/saturation fields avoid interpolation ambiguity.
Actual represented endpoint values are retained. This is material backward-Euler
storage, not a boundary-supplied-volume or conservative PDE test.
"""
from pathlib import Path
import argparse,csv,hashlib,json,os,subprocess,time
import mpmath as mp
from input_file import block,section


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--name',required=True);p.add_argument('--app',required=True);a=p.parse_args()
    root=Path('.agent-runtime/reference-model')/a.name;out=Path('validation/evidence/reference-model')/(a.name+'.json')
    assert not root.exists() and not out.exists();root.mkdir(parents=True)
    app=Path(a.app).resolve();lib=(app.parent/'lib/libfour_phase_fracture-opt.so.0').resolve()
    sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest();digest=sha(lib)
    env=dict(os.environ,LD_PRELOAD=str(lib),OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1');mp.mp.dps=90
    dt=.1;Ks=8/.3;phi=.8;definitions=[('full_water',1.,0.,0.,0.,1e-6,0.,0.,True),
        ('tiny_full_pressure',1.,.3,0.,0.,1e-12,0.,0.,True),
        ('tiny_damage_8',.35,.3,.25,1e-8,0.,0.,.04,False),
        ('tiny_damage_10',.35,.3,.25,1e-10,0.,0.,.04,False),
        ('tiny_damage_12',.35,.3,.25,1e-12,0.,0.,.04,False),
        ('mixed',.35,.3,.25,.01,.02,.03,.04,False),
        ('suction_damage',.4,-.1,.25,1e-10,0.,0.,.04,False)]
    records=[];paths=[]
    for choice,beta in [('zero',0.),('physical',1/Ks)]:
        for label,d0,p0,s0,dd,dp,ds,Gc,water in definitions:
            name=choice+'-'+label;J=1. if water else 1.05;cap0=0. if water else .05;cap2=0. if water else .2;bulk=[0.,0.] if water else [4.,8.]
            initial=dict(damage=d0,pw=p0,sg=s0);increments=dict(damage=dd,pw=dp,sg=ds)
            aux={n:dict(family='MONOMIAL',order='CONSTANT',initial_condition=v) for n,v in initial.items()}
            aux.update(ux=dict(order='SECOND'),uy=dict(order='SECOND'))
            functions={n:dict(type='ParsedFunction',expression=f"'{v:.17g}+({increments[n]/dt:.17g})*t'") for n,v in initial.items()}
            functions['ux']=dict(type='ParsedFunction',expression=f"'{J-1:.17g}*x'")
            auxkernels={n:dict(type='FunctionAux',variable=n,function=n,execute_on="'INITIAL TIMESTEP_BEGIN'") for n in initial}
            material=dict(type='ADReferenceDamageEnergy',displacements="'ux uy'",damage='damage',pressure_w='pw',gas_saturation='sg',G="'3'",K="'8'",K_s=f"'{Ks:.17g}'",reference_fraction="'.8'",reference_density="'2 .8 1.2'",fluid_bulk="'"+' '.join(map(str,bulk))+"'",toughness=f"'{Gc:.17g}'",length="'.6'",degradation_shape="'1.01'",capillary_offset=cap0,capillary_curvature=cap2,beta_s=f'{beta:.17g}')
            post={}
            for n in initial:post['state_'+n]=dict(type='ElementExtremeValue',variable=n,value_type='max',execute_on="'INITIAL TIMESTEP_END'")
            for phase in ['gas','water']:
                for tail in ['reference_mass','mass_rate']:
                    n='fracture_'+phase+'_'+tail;post[n]=dict(type='ADElementAverageMaterialProperty',mat_prop=n,execute_on="'INITIAL TIMESTEP_END'")
            objects=[('Mesh',dict(type='GeneratedMesh',dim=2,nx=1,ny=1,elem_type='QUAD9')),('Problem',dict(solve='false')),
                ('AuxVariables',aux),('Functions',functions),('ICs',dict(ux=dict(type='FunctionIC',variable='ux',function='ux'))),
                ('AuxKernels',auxkernels),('Materials',dict(active=material)),('Postprocessors',post),
                ('Executioner',dict(type='Transient',scheme='implicit-euler',dt=dt,end_time=dt)),
                ('Outputs',dict(csv=dict(type='CSV',precision=17)))]
            text=''.join(section(title,[f'  {k} = {v}' for k,v in values.items()]) if title in ['Mesh','Problem','Executioner'] else section(title,[block(k,v) for k,v in values.items()]) for title,values in objects)
            deck=root/(name+'.i');deck.write_text(text);log=root/(name+'.log');base=root/name;observed=None
            with log.open('w') as f:
                child=subprocess.Popen([str(app),'--n-threads=1','-i',str(deck),'Outputs/file_base='+str(base)],stdout=f,stderr=subprocess.STDOUT,env=env)
                while child.poll() is None:
                    if observed is None:
                        try:
                            libs={str(Path(v.split()[-1]).resolve()) for v in Path('/proc',str(child.pid),'maps').read_text().splitlines() if 'libfour_phase_fracture-opt.so' in v}
                            if libs:observed={p:sha(p) for p in libs}
                        except FileNotFoundError:pass
                    time.sleep(.01)
            assert child.returncode==0 and observed=={str(lib):digest},str(log)
            rows=list(csv.DictReader(base.with_suffix('.csv').open()));assert len(rows)==2
            def exact(row):
                d,pw,S=[mp.mpf(float(row['state_'+n])) for n in ['damage','pw','sg']]
                P,K,B,G,ell,g0,g2,j=[mp.mpf(v) for v in [phi,Ks,beta,Gc,.6,cap0,cap2,J]]
                chi=d*d*(3-2*d);C=(P-mp.mpf(8.)/K)/K*(1-chi)+P*B*chi;x=mp.mpf(8.)/K*(1-chi)
                load=pw-g0+g2*S*S/2+G*d*d/(2*ell);z=x*mp.log(j)/P
                for _ in range(100):
                    residual=P*z+C*load*mp.exp(z)-x*mp.log(j);tangent=P+C*load*mp.exp(z)
                    assert tangent>0
                    if abs(residual)<mp.mpf('1e-85'):break
                    z-=residual/tangent
                else:raise AssertionError('High-precision mineral root did not converge')
                volume=j-P*mp.exp(z);assert volume>0
                result=[]
                for f,fraction,pressure,density in [(0,S,pw+g2*S,mp.mpf(.8)),(1,1-S,pw,mp.mpf(1.2))]:
                    ratio=1+pressure/mp.mpf(bulk[f]) if bulk[f] else mp.mpf(1)
                    result.append(volume*fraction*density*ratio)
                return result
            old,new=exact(rows[0]),exact(rows[1]);delta_t=mp.mpf(float(rows[1]['time']))-mp.mpf(float(rows[0]['time']));errors={}
            for f,phase in enumerate(['gas','water']):
                expected=(new[f]-old[f])/delta_t;computed=mp.mpf(float(rows[1]['fracture_'+phase+'_mass_rate']))
                relative=float(abs(computed-expected)/abs(expected)) if expected else None
                passed=relative<2e-6 if expected else abs(computed)<mp.mpf('1e-25')
                errors[phase]=dict(expected_rate=float(expected),computed_rate=float(computed),relative_error=relative,passed=bool(passed))
            passed=all(r['passed'] for r in errors.values());records.append(dict(case=name,beta_s=beta,passed=passed,
                actual_states=[{n:float(row['state_'+n]) for n in initial} for row in rows],phases=errors,observed_libraries=observed))
            paths.extend([deck,log,base.with_suffix('.csv')]);print(name,passed,{k:r['relative_error'] for k,r in errors.items()},flush=True)
    paths+=[Path(__file__),app,lib,app.parent/'src/materials/ADReferenceDamageEnergy.C']
    passed=all(r['passed'] for r in records) and sha(lib)==digest
    out.write_text(json.dumps(dict(scope=__doc__,passed=passed,precision_digits=90,relative_increment_gate=2e-6,
        expected_zero_absolute_gate=1e-25,records=records,library_sha256=digest,full_damage_zero_load_reference_tangent=phi/Ks,
        conservative_PDE_or_boundary_volume_verified=False,bindings={str(p):sha(p) for p in paths}),indent=2)+'\n')
    print(out,passed,flush=True);assert passed


if __name__=='__main__':
    main()
