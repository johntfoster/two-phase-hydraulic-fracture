"""Compiled finite-compliance material versus unrelaxed scalar-energy derivatives.

Every deck explicitly selects beta_s. This is a material-value/force gate,
not transient storage, full AD tangent or coupled-flow verification.
"""
from pathlib import Path
from itertools import product
import argparse
import csv
import hashlib
import json
import os
import subprocess
import time
import numpy as np

from generate_one_solid_probe import one_solid_probe,reference_data
from damaged_grain_reference import properties


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--name',required=True);p.add_argument('--app',required=True);a=p.parse_args()
    runtime=Path('.agent-runtime/reference-model')/a.name;output=Path('build/reference-model')/a.name
    receipt=Path('validation/evidence/reference-model')/(a.name+'.json')
    assert not runtime.exists() and not output.exists() and not receipt.exists()
    runtime.mkdir(parents=True);output.mkdir(parents=True)
    app=Path(a.app).resolve();lib=app.parent/'lib/libfour_phase_fracture-opt.so.0'
    sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest();digest=sha(lib)
    env=dict(os.environ,LD_PRELOAD=str(lib),OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1')
    definitions=[('mixed',{}),('intact',{'d':0.}),('partial_compression',{'F':np.diag([.95,.98,1.])}),
        ('full_damage',{'d':1.,'F':np.diag([1.1,1.03,1.])}),
        ('nonuniform',{'q':[.12,-.08,0.],'pw_gradient':[.1,.02,0.],'saturation_gradient':[.05,-.03,0.]}),
        ('three_dimensional',{'F':[[1.08,.04,-.02],[-.02,.98,.03],[.01,-.02,1.04]],'q':[.08,-.04,.03]}),
        ('suction',{'F':np.eye(3),'pw':-.3})]
    zero_load=reference_data();zero_load.Gc[:]=0.;zero_load.fluid_bulk[:]=0.
    zero_load.capillary_offset=zero_load.capillary_curvature=0.
    definitions.append(('full_zero_load',{'data':zero_load,'d':1.,'pw':0.,'saturation':0.,'F':np.eye(3)}))
    qnodes,qweights=np.polynomial.legendre.leggauss(3);qnodes=(qnodes+1)/2;qweights=qweights/2
    records=[];paths=[]
    for choice in ['zero','physical']:
        for label,options in definitions:
            data=options.get('data',reference_data());beta=0. if choice=='zero' else 1/float(data.Ks[0])
            name=choice+'-'+label;deck=runtime/(name+'.i');keys=one_solid_probe(deck,**options)
            text=deck.read_text();assert text.count('    type = ADReferenceDamageEnergy\n')==1
            deck.write_text(text.replace('    type = ADReferenceDamageEnergy\n',f'    type = ADReferenceDamageEnergy\n    beta_s = {beta:.17g}\n'))
            F=np.array(options.get('F',[[1.08,.04,0],[-.02,.98,0],[0,0,1.]]),float)
            d=options.get('d',.35);pw=options.get('pw',.3);S=options.get('saturation',.25)
            q=np.array(options.get('q',[0.,0.,0.]));pg=np.array(options.get('pw_gradient',[0.,0.,0.]));sg=np.array(options.get('saturation_gradient',[0.,0.,0.]))
            dim=3 if '  dim = 3\n' in deck.read_text() else 2
            expected={key:0. for key in keys}
            for ids in product(range(3),repeat=dim):
                point=np.zeros(3);point[:dim]=qnodes[list(ids)];weight=float(np.prod(qweights[list(ids)]))
                row=properties(F,d+q@point,q,pw+pg@point,S+sg@point,data,beta,pg,sg)
                for key in expected:expected[key]+=weight*row[key]
            base=output/name;log=runtime/(name+'.log')
            observed=None
            with log.open('w') as f:
                child=subprocess.Popen([str(app),'--n-threads=1','-i',str(deck),'Outputs/file_base='+str(base)],env=env,stdout=f,stderr=subprocess.STDOUT)
                while child.poll() is None:
                    if observed is None:
                        try:
                            proc=Path('/proc',str(child.pid))
                            libs={str(Path(v.split()[-1]).resolve()) for v in (proc/'maps').read_text().splitlines() if 'libfour_phase_fracture-opt.so' in v}
                            if libs:
                                observed=dict(pid=child.pid,libraries={p:sha(p) for p in libs},
                                    birth_ticks=int((proc/'stat').read_text().split(') ',1)[1].split()[19]))
                        except (FileNotFoundError,ProcessLookupError):pass
                    time.sleep(.01)
                status=child.returncode
            if status:
                raise RuntimeError(f'Preserve failed material execution {name}, exit{status}; see {log}')
            actual=list(csv.DictReader(base.with_suffix('.csv').open()))[-1]
            assert observed is not None and observed['libraries']=={str(lib.resolve()):digest}
            errors={key:float(abs(float(actual[key])-value)/max(1.,abs(value))) for key,value in expected.items()}
            passed=bool(max(errors.values())<2e-6)
            records.append(dict(case=name,beta_s=beta,K_s=float(data.Ks[0]),compliance_choice=choice,
                compliance_units='inverse material pressure unit',passed=passed,maximum_scaled_defect=max(errors.values()),component_defects=errors,observed_app_process=observed))
            paths.extend([deck,log,base.with_suffix('.csv')]);print(name,max(errors.values()),flush=True)
    rejections=[];template=(runtime/'zero-mixed.i').read_text()
    for label,replacement in [('missing',''),('negative','    beta_s = -1\n'),('nonfinite','    beta_s = inf\n')]:
        deck=runtime/('reject-'+label+'.i');deck.write_text(template.replace('    beta_s = 0\n',replacement))
        log=runtime/('reject-'+label+'.log')
        with log.open('w') as f:
            code=subprocess.run([str(app),'--n-threads=1','-i',str(deck),'Outputs/file_base='+str(output/('reject-'+label))],env=env,stdout=f,stderr=subprocess.STDOUT).returncode
        rejected=code!=0 and 'beta_s' in log.read_text()
        rejections.append(dict(case=label,exit_code=code,rejected=rejected));paths.extend([deck,log])
        assert rejected
    paths += [Path(__file__),Path(__file__).with_name('damaged_grain_reference.py'),Path(__file__).with_name('generate_one_solid_probe.py'),
              Path(__file__).with_name('generate_material_probe.py'),Path(__file__).with_name('model.py'),app,lib,
              app.parent/'src/materials/ADReferenceDamageEnergy.C',app.parent/'include/materials/ADReferenceDamageEnergy.h']
    passed=all(r['passed'] for r in records) and sha(lib)==digest
    receipt.write_text(json.dumps(dict(scope=__doc__,passed=passed,records=records,unchanged_material_gate=2e-6,
        library_sha256=digest,parameter_rejections=rejections,storage_full_tangents_and_coupled_flow_verified=False,
        bindings={str(p):sha(p) for p in paths}),indent=2)+'\n');print(receipt,passed,flush=True);assert passed


if __name__=='__main__':
    main()
