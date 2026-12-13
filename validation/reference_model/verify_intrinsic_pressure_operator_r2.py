"""Compare compiled intrinsic pressure work before any Newton update.

Two conforming Q2 cells have a common cofactor normal and a jump in the
normal deformation derivative. The finite material supplies the fractions.
This diagnostic verifies assembled pressure rows, not a coupled trajectory.
Constant-pressure volume/interface rows have a separate exact-zero control.
An uncoupled reaction row triggers export without exterior pressure assembly.
Complete work retains its exterior tests and unchanged row-difference gate.
"""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def block(name, values):
    return '  ['+name+']\n'+''.join('    '+k+' = '+str(v)+'\n' for k,v in values.items())+'  []\n'


def deck(mode, order, prefix, variable_pressure=False, omission=None):
    phases = ('g', 'w') if variable_pressure else ('w',)
    variables = ''.join(block('v'+a+b, dict(order='SECOND', initial_condition=0))
                        for a in phases for b in ('x','y'))
    expressions = dict(ux='0.03*x*x+0.04*x*y+if(x>1,0.02*(x-1)*(2-x),0)',
        uy='0.02*y*y-0.01*x*y+if(x>1,0.01*(x-1)*(2-x)*y*(1-y),0)',
        d='0.35+0.04*x-0.03*y+0.02*x*y',
        pw='0.02*x-0.01*y' if variable_pressure else '0',
        sg='0.25+0.02*x-0.01*y' if variable_pressure else '0',
        p0='if(x<1,0.3,0.34)' if variable_pressure else '0.3',
        s0='if(x<1,0.01,-0.01)' if variable_pressure else '0')
    aux = ''
    for n in expressions:
        values=dict(family='MONOMIAL' if n in ('p0','s0') else 'LAGRANGE',
            order='CONSTANT' if n in ('p0','s0') else 'SECOND' if n in ('ux','uy') else 'FIRST')
        text=block(n,values)
        aux += text[:-5]+('    [InitialCondition]\n      type = FunctionIC\n'
            '      function = '+n+'_function\n    []\n  []\n')
    aux += block('vsx', dict(order='SECOND'))+block('vsy', dict(order='SECOND'))
    functions = ''.join(block(n+'_function',dict(type='ParsedFunction',expression="'"+v+"'"))
                        for n,v in expressions.items())
    materials = block('active', dict(type='ADReferenceDamageEnergy', beta_s=.0375,
        displacements="'ux uy'", damage='d', pressure_w='pw', pressure_enrichment='p0',
        gas_saturation='sg', saturation_enrichment='s0', G=3, K=8, K_s=8/.3,
        reference_fraction=.8, reference_density="'2 0.8 1.2'", fluid_bulk="'4 8'",
        toughness=.04, length=.6, degradation_shape=1.01,
        capillary_offset=.05 if variable_pressure else 0,
        capillary_curvature=.2 if variable_pressure else 0,
        compute_fraction_gradients='true' if mode=='original' else 'false'))
    kernels, faces, bcs = '', '', ''
    for a in phases:
        phase = 'gas' if a=='g' else 'water'
        flow = dict(type='ADFractureFluidBalance',phase=a,velocity="'v"+a+"x v"+a+"y'",
            solid_velocity="'vsx vsy'",damage='d', mass_property='fracture_'+phase+'_reference_mass',
            fraction_property='fracture_'+phase+'_fraction', pressure_property='fracture_pressure_'+a,
            viscosity=.05, permeability=.2, include_inertia='false')
        if mode=='original':
            flow['fraction_gradient_property']='fracture_'+phase+'_fraction_gradient'
        else:
            flow['pressure_gradient_property']='pressure_gradient_'+a
            materials += block('gradient_'+a,dict(type='ADFracturePhasePressureGradient',phase=a,
                pressure_w='pw', pressure_enrichment='p0', gas_saturation='sg',saturation_enrichment='s0',
                capillary_curvature=.2 if variable_pressure else 0,property_name='pressure_gradient_'+a))
            materials += block('jump_'+a,dict(type='ADParsedMaterial',property_name='pressure_jump_'+a,
                coupled_variables="'p0 s0'" if a=='g' else "'p0'",
                expression="'p0+0.2*s0'" if a=='g' else "'p0'"))
        materials += block('flow_'+a,flow)
        for i,b in enumerate(('x','y')):
            v='v'+a+b
            kernels += block(v,dict(type='ADFractureWeakBalance', variable=v,
                local='fracture_momentum_local_'+a+'_'+str(i),
                gradient='fracture_momentum_gradient_'+a+'_'+str(i)))
            if omission!='face':
                faces += block(v,dict(type='ADFracturePressureFractionFace' if mode=='original'
                    else 'ADFracturePressureJumpFace', variable=v,component=i,
                    pressure='fracture_pressure_'+a if mode=='original' else 'pressure_jump_'+a,
                    fraction='fracture_'+phase+'_fraction'))
            if mode!='original' and omission!='exterior':
                bcs += block(v,dict(type='ADFracturePressureExteriorWork', variable=v,component=i,
                    boundary="'left right top bottom'",pressure='fracture_pressure_'+a,
                    fraction='fracture_'+phase+'_fraction'))
    return ("[Mesh]\n  type = GeneratedMesh\n  dim = 2\n  nx = 2\n  ny = 1\n"
        "  xmax = 2\n  elem_type = QUAD9\n[]\n[Problem]\n"
        "  type = FractureResidualExportProblem\n  export_variables = '"+
        ' '.join('v'+a+b for a in phases for b in ('x','y'))+"'\n  export_prefix = "+str(prefix)+
        '\n[]\n[Variables]\n'+variables+'[]\n[AuxVariables]\n'+aux+'[]\n[Functions]\n'+functions+
        '[]\n[Materials]\n'+materials+'[]\n[Kernels]\n'+kernels+'[]\n[DGKernels]\n'+faces+
        '[]\n'+('[BCs]\n'+bcs+'[]\n' if bcs else '')+
        '[Executioner]\n  type = Steady\n  solve_type = NEWTON\n  automatic_scaling = false\n'
        '  nl_abs_tol = 1e-30\n  nl_rel_tol = 1e-30\n  [Quadrature]\n    order = '+order+'\n  []\n[]\n')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name',required=True)
    parser.add_argument('--app',required=True,type=Path)
    parser.add_argument('--input-only',action='store_true')
    args=parser.parse_args()
    app=args.app.resolve(); cohort=app.parent.parent
    source=cohort/'source-manifest.json'; manifest=json.loads(source.read_text())
    for name,digest in manifest['all_source_bindings'].items():
        assert sha(app.parent/name)==digest,name
    runtime=Path('.agent-runtime/reference-model')/args.name
    runtime.mkdir(exist_ok=False)
    output=Path('validation/evidence/reference-model')/(args.name+'.json')
    assert not output.exists()
    library=(app.parent/'lib/libfour_phase_fracture-opt.so.0').resolve()
    paths=[Path(__file__),source,Path('validation/intrinsic_pressure_work_traceability.yml'),
        Path('references/notes/intrinsic-pressure-work-by-parts.md')]
    records=[]; vectors={}
    env=dict(os.environ, OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1')
    env.pop('LD_PRELOAD',None)
    for variable in (False,True):
        for order in ('FIFTH','NINTH','THIRTEENTH','SEVENTEENTH'):
            for mode,omission in [('original',None),('gradient',None)]+(
                [('gradient','face'),('gradient','exterior')] if variable and order=='SEVENTEENTH' else [])+(
                [('gradient','interior-only')] if not variable else []):
                name=('variable' if variable else 'constant')+'-'+order+'-'+mode+('-omit-'+omission if omission else '')
                prefix=runtime/name; inp=prefix.with_suffix('.i'); log=prefix.with_suffix('.log')
                text=deck(mode,order,prefix,variable,'exterior' if omission=='interior-only' else omission)
                if omission=='interior-only':
                    text=text.replace('[Variables]\n', '[Variables]\n  [trigger]\n    initial_condition = 0.25\n  []\n',1)
                    text=text.replace('[Kernels]\n', '[Kernels]\n  [trigger]\n    type = Reaction\n    variable = trigger\n  []\n',1)
                inp.write_text(text); paths.append(inp)
                if args.input_only:
                    continue
                observed={}
                command=[str(app),'--n-threads=1','-i',str(inp)]
                with log.open('x') as stream:
                    child=subprocess.Popen(command,env=env,stdout=stream,stderr=subprocess.STDOUT)
                    while child.poll() is None:
                        try:
                            loaded={str(Path(v.split()[-1]).resolve()) for v in
                                Path('/proc',str(child.pid),'maps').read_text().splitlines()
                                if 'libfour_phase_fracture-opt.so' in v}
                            if loaded: observed={p:sha(p) for p in loaded}
                        except FileNotFoundError:
                            pass
                        time.sleep(.02)
                paths.append(log)
                assert child.returncode!=0 and 'SAVED_STATE_RESIDUAL_EXPORT_COMPLETE' in log.read_text(),log
                assert observed=={str(library):sha(library)},observed
                vector={}; interior=[]
                for a in (('g','w') if variable else ('w',)):
                    for b in ('x','y'):
                        field='v'+a+b; exported=Path(str(prefix)+'.'+field+'.0.csv')
                        paths.append(exported)
                        rows=list(csv.DictReader(exported.open()))
                        assert len(rows)==15 and all(float(r['solution'])==0 for r in rows)
                        for r in rows:
                            x,y=float(r['x']),float(r['y']); value=float(r['residual'])
                            vector[field,x,y]=value
                            if 0<x<2 and 0<y<1: interior.append(abs(value))
                vectors[variable,order,mode,omission]=vector
                records.append(dict(case=name,exit_code=child.returncode,diagnostic_marker=True,
                    mapped_libraries=observed,maximum_interior_residual=max(interior)))
                print(name, 'interior',max(interior),flush=True)
    if args.input_only:
        print('Input generation only:',runtime,flush=True)
        return
    comparisons=[]
    for variable in (False,True):
        errors=[]
        for order in ('FIFTH','NINTH','THIRTEENTH','SEVENTEENTH'):
            old=vectors[variable,order,'original',None]; new=vectors[variable,order,'gradient',None]
            error=max(abs(old[k]-new[k]) for k in old)
            errors.append(error)
            comparisons.append(dict(variable_pressure=variable,quadrature=order,maximum_absolute_row_difference=error))
        assert errors[-1]<2e-12,errors
        assert errors[-1]<=errors[0]+1e-14,errors
    for r in records:
        if r['case'].startswith('constant') and r['case'].endswith('omit-interior-only'):
            assert r['maximum_interior_residual']==0,r
    negatives=[]
    full=vectors[True,'SEVENTEENTH','gradient',None]
    for omission in ('face','exterior'):
        bad=vectors[True,'SEVENTEENTH','gradient',omission]
        defect=max(abs(full[k]-bad[k]) for k in full)
        assert defect>1e-5,(omission,defect)
        negatives.append(dict(omitted=omission,maximum_row_defect=defect,rejected=True))
    paths += [app,library]
    result=dict(passed=True,scope=__doc__,records=records,comparisons=comparisons,
        omission_controls=negatives,absolute_row_gate=2e-12,
        exact_zero_control='volume and interior face only; full exterior work checked separately',
        first_full_assembly_zero_control_failure='validation/evidence/reference-model/intrinsic-pressure-compiled-residuals-r1-failure.json',library_sha256=sha(library),
        coupled_trajectory_or_opening_resolution_verified=False,
        AD_state_derivatives_verified=False,bindings={str(p):sha(p) for p in paths})
    with output.open('x') as stream: stream.write(json.dumps(result,indent=2)+'\n')
    print(output,flush=True)


if __name__=='__main__':
    main()
