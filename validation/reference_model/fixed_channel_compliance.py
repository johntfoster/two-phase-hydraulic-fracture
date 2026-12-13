"""Fresh fixed-state intrinsic flow with explicit damaged-grain compliance.

Adapt the historical twenty channel fixtures to the same current material.
The independent implicit mineral root sets every actual phase fraction used
by the analytic flux, boundary data, manufactured force and heating checks.
These prescribed-state flow checks do not solve pressure or saturation.
"""
from pathlib import Path
import argparse,csv,hashlib,json,subprocess
import numpy as np
from netCDF4 import Dataset,chartostring
from input_file import block,section
from model import Data,evaluate
from damaged_grain_reference import evaluate as compliant_evaluate
import mpi_case_runner


def generate(path,width=1.,fraction=.75,phases=('w',),cells=8,variable=False,blend=False,solid_fraction=.2,grain_compliance='physical'):
    assert 0<solid_fraction<1
    pore=1-solid_fraction
    mu={'g':.2,'w':1.};phi={'g':pore*(1-fraction),'w':pore*fraction};permeability=.3 if blend else 1.
    aux={'disp':{'order':'SECOND','initial_condition':0},'zero':{'initial_condition':0},'damage':{'initial_condition':.4 if blend else 1},'pw':{'initial_condition':0},'sg':{'initial_condition':1-fraction},'vs':{'initial_condition':0}}
    functions={};initials={};kernels={};bcs={};post={};auxkernels={};materials={};expected={}
    variables={'q'+f:{'order':'SECOND'} for f in phases}
    energy={'type':'ADReferenceDamageEnergy','displacements':'disp','damage':'damage','pressure_w':'pw','gas_saturation':'sg',
        'G':str(solid_fraction/2),'K':str(solid_fraction),'K_s':'10','reference_fraction':str(solid_fraction),'reference_density':"'2 .8 1.2'",'fluid_bulk':"'0 0'",'toughness':'.04','length':'.6','degradation_shape':'1.01'}
    if blend:
        data=Data(G=np.array([1.2,0.]),K=np.array([3.,0.]),Ks=np.array([40.,1.]),phi0=np.array([.6,0.]),
                  rho0=np.array([2.,1.,.8,1.2]),fluid_bulk=np.array([0.,0.]),Gc=np.array([.04,0.]),
                  ell=np.array([.6,1.]),shape=np.array([1.01,1.01]),capillary_offset=0,capillary_curvature=0)
        for key,values in (('G',data.G),('K',data.K),('K_s',data.Ks),('reference_fraction',data.phi0)):
            energy[key]=str(values[0])
        aux['sg']['initial_condition']=0
    else:
        data=Data(G=np.array([solid_fraction/2,0.]),K=np.array([solid_fraction,0.]),Ks=np.array([10.,1.]),
                  phi0=np.array([solid_fraction,0.]),rho0=np.array([2.,1.,.8,1.2]),fluid_bulk=np.array([0.,0.]),
                  Gc=np.array([.04,0.]),ell=np.array([.6,1.]),shape=np.array([1.01,1.01]),capillary_offset=0,capillary_curvature=0)
    assert grain_compliance in ['zero','physical']
    beta=1/data.Ks[0] if grain_compliance=='physical' else 0.
    energy['beta_s']=str(beta)
    state=compliant_evaluate(np.eye(3),.4 if blend else 1.,np.zeros(3),0.,0. if blend else 1-fraction,data,beta)
    pore=state['pore']
    phi={'g':pore*(1-fraction),'w':pore*fraction}
    if blend:phi['w']=pore
    if variable:
        for name,expr in (('sg',f'.7-.3*x/{width}'),('vs',f'.2*x/{width}')):
            aux[name].pop('initial_condition');functions[name]={'type':'ParsedFunction','expression':"'"+expr+"'"}
            initials[name]={'type':'FunctionIC','variable':name,'function':name}
    materials['active_energy']=energy
    for phase in phases:
        kind='gas' if phase=='g' else 'water';q='q'+phase
        materials['flow_'+phase]={'type':'ADFractureFluidBalance','phase':phase,'velocity':f"'zero {q}'",'solid_velocity':"'zero vs'",'damage':'damage',
            'mass_property':f'fracture_{kind}_reference_mass','fraction_property':f'fracture_{kind}_fraction','fraction_gradient_property':f'fracture_{kind}_fraction_gradient',
            'pressure_property':f'fracture_pressure_{phase}','viscosity':mu[phase],'permeability':permeability,'include_inertia':'false','relative_volume_flux_form':'true',
            'mean_pressure_gradient':"'0 0 0'" if variable else "'0 -1 0'"}
        kernels['momentum_'+phase]={'type':'ADFractureWeakBalance','variable':q,'local':f'fracture_momentum_local_{phase}_1','gradient':f'fracture_momentum_gradient_{phase}_1'}
        left=right=0.
        if variable:
            a,b,v0,slope=(pore*.3,pore*.3/width,1.,.3/width) if phase=='w' else (pore*.7,-pore*.3/width,.7,-.1/width)
            relative=slope-.2/width;left=a*v0;right=(a+b*width)*(v0+relative*width)
            functions['body_'+phase]={'type':'ParsedFunction','expression':f"'{-mu[phase]*b*slope}/({a}+{b}*x)'"}
            kernels['body_'+phase]={'type':'ADBodyForce','variable':q,'function':'body_'+phase}
            power=f'-({mu[phase]*b*slope})*{q}/fracture_{kind}_fraction'
            materials['bodypower_'+phase]={'type':'ADParsedMaterial','property_name':'bodypower_'+phase,'coupled_variables':q,
                'material_property_names':f'fracture_{kind}_fraction','expression':"'"+power+"'"}
            exact_flux=width*(a*v0+(a*relative+b*v0)*width/2+b*relative*width*width/3)
            heat=mu[phase]*slope*slope*(a*width+b*width*width/2)
            expected[phase]={'flux':exact_flux,'heating':heat,'solid_viscous_work':mu[phase]*slope*(.2/width)*(a*width+b*width*width/2)}
        elif blend:
            gd=-1.01*np.expm1(np.log(.01/1.01)*.6**2);gs=1-gd
            drag=mu[phase]*gd/permeability;decay=np.sqrt(phi[phase]*gd/(permeability*gs))
            expected[phase]={'flux':(width-2*np.tanh(decay*width/2)/decay)/drag}
            materials['bodypower_'+phase]={'type':'ADParsedMaterial','property_name':'bodypower_'+phase,'coupled_variables':q,'expression':"'"+q+"'"}
        else:
            expected[phase]={'flux':phi[phase]*width**3/(12*mu[phase])}
            materials['bodypower_'+phase]={'type':'ADParsedMaterial','property_name':'bodypower_'+phase,'coupled_variables':q,'expression':"'"+q+"'"}
        materials['dragpower_'+phase]={'type':'ADParsedMaterial','property_name':'dragpower_'+phase,'coupled_variables':q,'material_property_names':'fracture_drag_weight',
            'expression':f"'{mu[phase]/permeability}*fracture_drag_weight*{q}^2'"}
        for end,value in (('left',left),('right',right)):
            bcs[f'{phase}_{end}']={'type':'DirichletBC','variable':q,'boundary':end,'value':value}
            post[f'tau_{phase}_{end}']={'type':'ADSideAverageMaterialProperty','property':f'fracture_viscous_piola_{phase}','component':"'1 0'",'boundary':end}
        aux['tau_'+phase]={'family':'MONOMIAL','order':'CONSTANT'}
        auxkernels['tau_'+phase]={'type':'ADMaterialRankTwoTensorAux','variable':'tau_'+phase,'property':f'fracture_viscous_piola_{phase}','i':1,'j':0,'execute_on':"'INITIAL TIMESTEP_END'"}
        post['tau_integral_'+phase]={'type':'ElementIntegralVariablePostprocessor','variable':'tau_'+phase}
        post['flux_'+phase]={'type':'ElementIntegralVariablePostprocessor','variable':q}
        post['fraction_integral_'+phase]={'type':'ADElementIntegralMaterialProperty','mat_prop':f'fracture_{kind}_fraction'}
        for name,property_name in (('heating',f'fracture_viscous_dissipation_{phase}'),('bodypower','bodypower_'+phase),('dragpower','dragpower_'+phase)):
            post[name+'_'+phase]={'type':'ADElementIntegralMaterialProperty','mat_prop':property_name}
    for params in post.values():params['execute_on']="'INITIAL TIMESTEP_END'"
    text=f'[Mesh]\n  type = GeneratedMesh\n  dim = 1\n  nx = {cells}\n  xmax = {width}\n  elem_type = EDGE3\n[]\n'
    for title,entries in (('Variables',variables),('AuxVariables',aux),('Functions',functions),('ICs',initials),('Materials',materials),('AuxKernels',auxkernels),('Kernels',kernels),('BCs',bcs),('Postprocessors',post)):
        if entries:text+=section(title,[block(name,params) for name,params in entries.items()])
    text+='''[Executioner]
  type = Steady
  solve_type = NEWTON
  nl_abs_tol = 1e-12
  petsc_options_iname = '-ksp_type -pc_type -pc_factor_mat_solver_type'
  petsc_options_value = 'preonly lu mumps'
  [Quadrature]
    order = FIFTH
  []
[]
[Outputs]
  exodus = true
  csv = true
[]
'''
    for phase,target in expected.items():
        target['uniform_phase_fraction']=None if variable else float(phi[phase])
        target['beta_s']=float(beta)
        target['pore_fraction']=float(pore)
        target['mineral_volume']=float(state['r'])
    Path(path).write_text(text);return expected


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--name',required=True)
    parser.add_argument('--grain-compliance',choices=['zero','physical'],required=True);args=parser.parse_args()
    runtime=Path('.agent-runtime/reference-model')/args.name
    output=Path('build/reference-model')/args.name
    receipt=Path('validation/evidence/reference-model')/(args.name+'.json')
    assert not runtime.exists() and not output.exists() and not receipt.exists()
    runtime.mkdir(parents=True);output.mkdir(parents=True)
    app=Path('.agent-runtime/damaged-grain-compliance-cohort-r1/moose_app/four_phase_fracture-opt').resolve()
    library=(app.parent/'lib/libfour_phase_fracture-opt.so.0').resolve();before=hashlib.sha256(library.read_bytes()).hexdigest()
    assert before=='f79f04a964e664433c6c673316f7dcf7b783399ac11807743939f6bba34284a5'
    mpi_case_runner.RANKS=1
    cases=[(f'water_fraction_{fraction:g}',dict(fraction=fraction)) for fraction in (1e-6,.25,.75,1.)]
    cases += [(f'gas_fraction_{gas:g}',dict(fraction=1-gas,phases=('g',))) for gas in (1e-6,.25,.75,1.)]
    cases += [('pure_gas',dict(fraction=0.,phases=('g',))),('two_fluids',dict(fraction=.75,phases=('g','w'))),
              ('width_half',dict(width=.5)),('width_double',dict(width=2.)),('blend',dict(fraction=1.,blend=True,cells=48)),
              ('variable_fraction_work',dict(phases=('g','w'),variable=True))]
    cases += [(f'zero_solid_limit_{phase}_{phi:g}',dict(solid_fraction=phi,fraction=0. if phase=='g' else 1.,phases=(phase,))) for phase in ('g','w') for phi in (1e-3,1e-6,1e-9)]
    results=[]
    for name,options in cases:
        name=name.replace('.','p')
        path=runtime/(name+'.i');expected=generate(path,grain_compliance=args.grain_compliance,**options);base=output/name
        execution=mpi_case_runner.run(app,path,base,runtime,args.name+'-'+name,
            dict(stage='prescribed_state_intrinsic_flow',grain_compliance_choice=args.grain_compliance,
                 beta_s=next(iter(expected.values()))['beta_s'],fixture_options=options,
                 app=str(app),mpi_entrypoint_source=str(Path(__file__).resolve())))
        row={k:float(v) for k,v in list(csv.DictReader(Path(str(base)+'.csv').open()))[-1].items()}
        result={'case':name,'phases':{},'input_sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
        for phase,target in expected.items():
            error=abs(row['flux_'+phase]-target['flux'])/max(abs(target['flux']),1e-20)
            assert error<2e-7,(name,phase,error,row,target)
            expected_average=target['uniform_phase_fraction']
            if expected_average is None:
                expected_average=target['pore_fraction']*(.55 if phase=='g' else .45)
            fraction_error=abs(row['fraction_integral_'+phase]/options.get('width',1.)-expected_average)
            assert fraction_error<2e-12,(name,phase,fraction_error)
            skeleton=.2/options.get('width',1)*row['tau_integral_'+phase] if options.get('variable') else 0.
            if options.get('variable'):
                a,b,v0,slope=(.3,.3,1.,.3) if phase=='w' else (.7,-.3,.7,-.1)
                boundary=row[f'tau_{phase}_right']*(v0+slope-.2)-row[f'tau_{phase}_left']*v0
                assert abs(row['heating_'+phase]-target['heating'])<2e-11
            else:boundary=0.
            defect=abs(row['bodypower_'+phase]+boundary+skeleton-row['heating_'+phase]-row['dragpower_'+phase])
            assert defect<2e-10,(name,phase,defect,row)
            result['phases'][phase]={'flux':row['flux_'+phase],'exact_flux':target['flux'],'relative_flux_defect':error,'uniform_phase_fraction':target['uniform_phase_fraction'],
                'heating':row['heating_'+phase],'solid_viscous_work':skeleton,'weak_work_defect':defect,
                'fraction_absolute_error':fraction_error,'beta_s':target['beta_s'],'pore_fraction':target['pore_fraction'],'mineral_volume':target['mineral_volume']}
        result['execution_receipt']=str(Path('validation/evidence/reference-model')/(args.name+'-'+name+'.json'))
        if name.startswith('zero_solid_limit'):
            phase=options['phases'][0];ideal=1/(12*(.2 if phase=='g' else 1.))
            result['zero_solid_limit']={'solid_fraction':options['solid_fraction'],'pure_fluid_flux':ideal,'relative_pure_fluid_error':abs(row['flux_'+phase]-ideal)/ideal}
            actual_solid=1-expected[phase]['pore_fraction']
            result['zero_solid_limit']['actual_solid_fraction']=actual_solid
            assert abs(result['zero_solid_limit']['relative_pure_fluid_error']-actual_solid)<2e-10
        print(name,result['phases'],flush=True);results.append(result)
    assert before==hashlib.sha256(library.read_bytes()).hexdigest()
    paths=[Path(__file__),Path(__file__).with_name('model.py'),Path(__file__).with_name('input_file.py'),Path(__file__).with_name('damaged_grain_reference.py'),app,library]
    paths += [Path(row['execution_receipt']) for row in results]
    paths += list(runtime.glob('*.i'))+list(runtime.glob('*.log'))+list(output.glob('*.csv'))+list(output.glob('*.e'))
    record={'passed':True,'bindings':{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},'scope':__doc__,'cases':results,
        'grain_compliance_choice':args.grain_compliance,'flow_closure':'phase-volume-weighted intrinsic Newtonian shear',
        'library_sha256':before,'propagation_verified':False}
    receipt.write_text(json.dumps(record,indent=2)+'\n')
    print('Passed intrinsic fraction sweep, both pure fluids, Brinkman blend and aggregate variable-fraction weak work.')

if __name__=='__main__':main()
