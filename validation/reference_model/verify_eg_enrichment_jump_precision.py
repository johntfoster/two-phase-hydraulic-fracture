"""Compiled facet roundoff control for the centered EG pressure penalty.

Two P0 tests receive equal/opposite fluxes; no volume law or flow is solved.
Continuous pressure/saturation offsets cancel analytically. Compare assembled
residual norm against the decimal-exact P0 jump, including linear capillarity.
"""
from pathlib import Path
from decimal import Decimal, localcontext
import argparse
import csv
import hashlib
import json
import os
import subprocess
import time

import numpy as np
from input_file import block, section


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--name',required=True);p.add_argument('--app',required=True);a=p.parse_args()
    root=Path('.agent-runtime/reference-model')/a.name;out=Path('validation/evidence/reference-model')/(a.name+'.json')
    assert not root.exists() and not out.exists();root.mkdir(parents=True)
    sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    app=Path(a.app).resolve();library=(app.parent/'lib/libfour_phase_fracture-opt.so.0').resolve();digest=sha(library)
    environment=dict(os.environ,OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1')
    environment.pop('LD_PRELOAD',None)
    records=[];paths=[Path(__file__),app,library]
    for gas in [False,True]:
        for cg in [0.,1e-4]:
            for split in [False,True]:
                label=f'{"gas" if gas else "water"}-cg{cg:g}-'+('P0' if split else 'full')
                base=root/label;deck=root/(label+'.i');log=root/(label+'.log');curvature=.001 if gas else 0.
                aux=dict(cg=dict(family='LAGRANGE',order='FIRST',initial_condition=cg),
                         sg=dict(family='LAGRANGE',order='FIRST',initial_condition=.25),
                         sc=dict(family='MONOMIAL',order='CONSTANT'))
                expression='pc' if split else 'cg+pc'
                if gas:expression+='+'+str(curvature)+'*'+('sc' if split else '(sg+sc)')
                materials=dict(pressure=dict(type='ADParsedMaterial',property_name='pressure',coupled_variables="'cg pc sg sc'",expression="'"+expression+"'"),
                               flux=dict(type='ADGenericConstantVectorMaterial',prop_names='W',prop_values="'0 0 0'"),
                               mobility=dict(type='ADGenericConstantRankTwoTensor',tensor_name='M',tensor_values="'1e8 0 0 0 1e8 0 0 0 1e8'"))
                objects=[('Mesh',dict(type='GeneratedMesh',dim=1,nx=2,elem_type='EDGE3')),
                         ('Problem',dict(solve='false')),
                         ('Variables',dict(pc=dict(family='MONOMIAL',order='CONSTANT'))),('AuxVariables',aux),
                         ('Functions',dict(pc=dict(type='ParsedFunction',expression="'if(x<.5,1e-16,3e-16)'"),sc=dict(type='ParsedFunction',expression="'if(x<.5,2e-13,-1e-13)'"))),
                         ('ICs',{n:dict(type='FunctionIC',variable=n,function=n) for n in ['pc','sc']}),
                         ('Materials',materials),('DGKernels',dict(face=dict(type='ADEGPhaseMassFlux',variable='pc',negative_mass_flux='W',pressure='pressure',mobility='M'))),
                         ('Postprocessors',dict(residual=dict(type='Residual',residual_type='COMPUTE',execute_on='INITIAL'))),
                         ('Executioner',dict(type='Steady')),('Outputs',dict(csv=dict(type='CSV',precision=17)))]
                deck.write_text(''.join(section(n,[f'  {k} = {v}' for k,v in values.items()]) if n in ['Mesh','Problem','Executioner'] else section(n,[block(k,v) for k,v in values.items()]) for n,values in objects))
                observed=None
                with log.open('w') as stream:
                    child=subprocess.Popen([str(app),'--n-threads=1','-i',str(deck),'Outputs/file_base='+str(base)],stdout=stream,stderr=subprocess.STDOUT,
                                           env=environment)
                    while child.poll() is None:
                        if observed is None:
                            try:
                                libs={str(Path(v.split()[-1]).resolve()) for v in Path('/proc',str(child.pid),'maps').read_text().splitlines() if 'libfour_phase_fracture-opt.so' in v}
                                if libs:observed={p:sha(p) for p in libs}
                            except FileNotFoundError:pass
                        time.sleep(.01)
                assert child.returncode==0 and observed=={str(library):digest},str(log)
                row=list(csv.DictReader(Path(str(base)+'.csv').open()))[-1]
                with localcontext() as ctx:
                    ctx.prec=90;D=Decimal.from_float
                    jump=D(1e-16)-D(3e-16)+D(curvature)*(D(2e-13)-D(-1e-13))
                    expected=float(abs(jump)*Decimal(800000000)*Decimal(2).sqrt())
                actual=float(row['residual']);relative=abs(actual-expected)/expected
                records.append(dict(case=label,gas=gas,continuous_pressure=cg,split=split,expected_norm=expected,computed_norm=actual,
                                    relative_error=relative,within_existing_2e_minus6_gate=relative<2e-6,observed_libraries=observed))
                paths += [deck,log,Path(str(base)+'.csv')]
                print(label,relative,flush=True)
    passed=all(r['within_existing_2e_minus6_gate'] for r in records if r['split']) and all(not r['within_existing_2e_minus6_gate'] for r in records if not r['split'] and r['continuous_pressure']==1e-4)
    out.write_text(json.dumps(dict(scope=__doc__,passed=passed,records=records,library_sha256=digest,
                                   bindings={str(p):sha(p) for p in paths}),indent=2)+'\n')
    print(out,passed,flush=True);assert passed


if __name__=='__main__':main()
