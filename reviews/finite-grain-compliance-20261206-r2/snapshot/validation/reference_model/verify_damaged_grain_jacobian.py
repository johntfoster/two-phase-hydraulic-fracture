"""Volume constitutive AD actions for explicit zero and physical grain compliance.

The intentional diagnostic termination follows centered residual differences.
Local inventory rows are Jacobian fixtures, not transport equations or a flow
solution. Exact full damage fixes damage while testing all remaining columns.
"""
from pathlib import Path
import argparse
import hashlib
import json
import os
import re
import subprocess
import time

import numpy as np
from input_file import block,section


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--name',required=True);p.add_argument('--app',required=True);a=p.parse_args()
    root=Path('.agent-runtime/reference-model')/a.name;out=Path('validation/evidence/reference-model')/(a.name+'.json')
    assert not root.exists() and not out.exists();root.mkdir(parents=True)
    app=Path(a.app).resolve();lib=(app.parent/'lib/libfour_phase_fracture-opt.so.0').resolve()
    sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest();digest=sha(lib)
    env=dict(os.environ,LD_PRELOAD=str(lib),OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1');records=[];paths=[]
    for choice,beta in [('zero',0.),('physical',1/(8/.3))]:
        for label,d in [('nonuniform',.35),('near_full',.999),('full',1.)]:
            name=choice+'-'+label;variables={n:dict(order='SECOND') for n in ['ux','uy']}
            variables.update({n:{} for n in ['pw','sg']});variables.update({n:dict(family='MONOMIAL',order='CONSTANT') for n in ['pressure_cell','saturation_cell']})
            if label!='full':variables['damage']={}
            aux={} if label!='full' else dict(damage=dict(initial_condition=1.))
            expressions=dict(ux='.08*x+.04*y',uy='-.02*x-.02*y',pw='.3+.02*x+.01*y',sg='.25+.03*x-.01*y')
            if label!='full':expressions['damage']=str(d)+('+.08*x-.04*y' if label=='nonuniform' else '')
            functions={n:dict(type='ParsedFunction',expression="'"+expr+"'") for n,expr in expressions.items()}
            initials={n:dict(type='FunctionIC',variable=n,function=n) for n in expressions}
            material=dict(type='ADReferenceDamageEnergy',displacements="'ux uy'",damage='damage',pressure_w='pw',pressure_enrichment='pressure_cell',gas_saturation='sg',saturation_enrichment='saturation_cell',
                G="'3'",K="'8'",K_s=str(8/.3),reference_fraction="'.8'",reference_density="'2 .8 1.2'",fluid_bulk="'4 8'",toughness="'.04'",length="'.6'",degradation_shape="'1.01'",capillary_offset=.05,capillary_curvature=.2,beta_s=beta)
            kernels={n:dict(type='ADFractureMixtureMomentum',variable=n,component=i,include_inertia='false',fluid_phases="''") for i,n in enumerate(['ux','uy'])}
            if label!='full':kernels['damage']=dict(type='ADFractureWeakBalance',variable='damage',local='fracture_damage_force',gradient='fracture_microstress')
            for phase,fields in [('water',['pw','pressure_cell']),('gas',['sg','saturation_cell'])]:
                for n in fields:kernels[n]=dict(type='ADFractureWeakBalance',variable=n,local='fracture_'+phase+'_reference_mass')
            columns=list(variables)
            problem=dict(type='FractureJacobianProbeProblem',probe_variables="'"+' '.join(columns)+"'",probe_steps="'1e-5 1e-6 1e-7'",probe_row_blocks='true')
            text='[Mesh]\n  type = GeneratedMesh\n  dim = 2\n  nx = 2\n  ny = 2\n  elem_type = QUAD9\n[]\n'
            for title,entries in [('Problem',problem),('Variables',variables),('AuxVariables',aux),('Functions',functions),('ICs',initials),('Materials',dict(active=material)),('Kernels',kernels)]:
                text+=section(title,[f'  {k} = {v}' for k,v in entries.items()]) if title=='Problem' else section(title,[block(k,v) for k,v in entries.items()])
            text+='[Executioner]\n  type = Steady\n  solve_type = NEWTON\n[]\n'
            deck=root/(name+'.i');deck.write_text(text);log=root/(name+'.log');observed=None
            with log.open('w') as f:
                child=subprocess.Popen([str(app),'--n-threads=1','-i',str(deck)],stdout=f,stderr=subprocess.STDOUT,env=env)
                while child.poll() is None:
                    if observed is None:
                        try:
                            proc=Path('/proc',str(child.pid));loaded={str(Path(v.split()[-1]).resolve()) for v in (proc/'maps').read_text().splitlines() if 'libfour_phase_fracture-opt.so' in v}
                            if loaded:observed=dict(pid=child.pid,libraries={p:sha(p) for p in loaded})
                        except FileNotFoundError:pass
                    time.sleep(.01)
            message=log.read_text();complete='JACOBIAN_ACTION_PROBE_COMPLETE' in message
            actions=[dict(variable=m[0],step=float(m[1]),action_norm=float(m[2]),fd_norm=float(m[3]),error_norm=float(m[4]),relative_error=float(m[5])) for m in re.findall(r'JACOBIAN_ACTION variable=(\w+) step=([0-9.eE+-]+) action_norm=([0-9.eE+-]+) fd_norm=([0-9.eE+-]+) error_norm=([0-9.eE+-]+) relative_error=([0-9.eE+-]+)',message)]
            rows=[dict(column=m[0],row=m[1],step=float(m[2]),action_norm=float(m[3]),error_norm=float(m[4])) for m in re.findall(r'JACOBIAN_ROW column=(\w+) row=(\w+) step=([0-9.eE+-]+) action_norm=([0-9.eE+-]+) error_norm=([0-9.eE+-]+)',message)]
            mapped=observed is not None and observed['libraries']=={str(lib):digest}
            passed=bool(child.returncode!=0 and complete and mapped and len(actions)==3*len(columns)
                and len(rows)==len(actions)*len(columns) and all(np.isfinite(r['relative_error']) and r['relative_error']<2e-6 for r in actions)
                and all(r['error_norm']<2e-6*max(1.,r['action_norm']) for r in rows))
            records.append(dict(case=name,beta_s=beta,passed=passed,diagnostic_exit_code=child.returncode,
                intentional_termination_marker=complete,observed_app_process=observed,actions=actions,row_blocks=rows))
            paths.extend([deck,log]);print(name,passed,max((r['relative_error'] for r in actions),default=None),flush=True)
    paths += [Path(__file__),app,lib,app.parent/'src/materials/ADReferenceDamageEnergy.C',app.parent/'include/materials/ADReferenceDamageEnergy.h',app.parent/'src/problems/FractureJacobianProbeProblem.C']
    passed=all(r['passed'] for r in records) and sha(lib)==digest
    out.write_text(json.dumps(dict(scope=__doc__,passed=passed,records=records,unchanged_jacobian_gate=2e-6,library_sha256=digest,
        transient_increment_or_coupled_transport_verified=False,bindings={str(p):sha(p) for p in paths}),indent=2)+'\n');print(out,passed,flush=True);assert passed


if __name__=='__main__':
    main()
