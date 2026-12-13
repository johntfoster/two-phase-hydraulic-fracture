"""Fixed-state intrinsic Brinkman/Poiseuille and variable-fraction weak-work fixtures."""
from pathlib import Path
import argparse,csv,hashlib,json,subprocess
import numpy as np
from netCDF4 import Dataset,chartostring
from input_file import block,section
from model import Data,evaluate


def generate(path,width=1.,fraction=.75,phases=('w',),cells=8,variable=False,blend=False):
    mu={'g':.2,'w':1.};phi={'g':1-fraction,'w':fraction};permeability=.3 if blend else 1.
    aux={'disp':{'order':'SECOND','initial_condition':0},'zero':{'initial_condition':0},'damage':{'initial_condition':.4 if blend else 1},'pw':{'initial_condition':0},'sg':{'initial_condition':1-fraction},'vs':{'initial_condition':0}}
    functions={};initials={};kernels={};bcs={};post={};auxkernels={};materials={};expected={}
    variables={'q'+f:{'order':'SECOND'} for f in phases}
    energy={'type':'ADReferenceDamageEnergy','displacements':'disp','damage':'damage','pressure_w':'pw','gas_saturation':'sg',
        'G':"'0 0'",'K':"'0 0'",'K_s':"'1 1'",'reference_fraction':"'0 0'",'reference_density':"'2 2 .8 1.2'",'fluid_bulk':"'0 0'",'toughness':"'.04 .06'",'length':"'.6 .8'",'degradation_shape':"'1.01 1.01'"}
    if blend:
        data=Data(G=np.array([.8,.4]),K=np.array([2.,1.]),Ks=np.array([40.,50.]),phi0=np.array([.4,.2]),
                  rho0=np.array([2.,2.,.8,1.2]),fluid_bulk=np.array([0.,0.]),shape=np.array([1.01,1.01]),capillary_offset=0,capillary_curvature=0)
        for key,values in (('G',data.G),('K',data.K),('K_s',data.Ks),('reference_fraction',data.phi0)):
            energy[key]="'"+' '.join(map(str,values))+"'"
        phi['w']=evaluate(np.eye(3),.4,np.zeros(3),0.,0.,data)['fractions'][1]
        aux['sg']['initial_condition']=0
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
            a,b,v0,slope=(.3,.3/width,1.,.3/width) if phase=='w' else (.7,-.3/width,.7,-.1/width)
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
    Path(path).write_text(text);return expected


def main():
    runtime=Path('.agent-runtime/reference-model/channels');runtime.mkdir(parents=True,exist_ok=True)
    output=Path('build/reference-model/channels');output.mkdir(parents=True,exist_ok=True)
    cases=[(f'water_fraction_{fraction:g}',dict(fraction=fraction)) for fraction in (1e-6,.25,.75,1.)]
    cases += [('pure_gas',dict(fraction=0.,phases=('g',))),('two_fluids',dict(fraction=.75,phases=('g','w'))),
              ('width_half',dict(width=.5)),('width_double',dict(width=2.)),('blend',dict(fraction=1.,blend=True,cells=48)),
              ('variable_fraction_work',dict(phases=('g','w'),variable=True))]
    results=[]
    for name,options in cases:
        path=runtime/(name+'.i');expected=generate(path,**options);base=output/name
        with (runtime/(name+'.log')).open('w') as log:
            subprocess.run(['moose_app/four_phase_fracture-opt','--n-threads=1','-i',str(path),'Outputs/file_base='+str(base)],stdout=log,stderr=subprocess.STDOUT,check=True)
        row={k:float(v) for k,v in list(csv.DictReader(Path(str(base)+'.csv').open()))[-1].items()}
        result={'case':name,'phases':{},'input_sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
        for phase,target in expected.items():
            error=abs(row['flux_'+phase]-target['flux'])/max(abs(target['flux']),1e-20)
            assert error<2e-7,(name,phase,error,row,target)
            skeleton=.2/options.get('width',1)*row['tau_integral_'+phase] if options.get('variable') else 0.
            if options.get('variable'):
                a,b,v0,slope=(.3,.3,1.,.3) if phase=='w' else (.7,-.3,.7,-.1)
                boundary=row[f'tau_{phase}_right']*(v0+slope-.2)-row[f'tau_{phase}_left']*v0
                assert abs(row['heating_'+phase]-target['heating'])<2e-11
            else:boundary=0.
            defect=abs(row['bodypower_'+phase]+boundary+skeleton-row['heating_'+phase]-row['dragpower_'+phase])
            assert defect<2e-10,(name,phase,defect,row)
            result['phases'][phase]={'flux':row['flux_'+phase],'exact_flux':target['flux'],'relative_flux_defect':error,
                'heating':row['heating_'+phase],'solid_viscous_work':skeleton,'weak_work_defect':defect}
        print(name,result['phases'],flush=True);results.append(result)
    record={'scope':'fixed-state intrinsic Newtonian flow; no fracture propagation claim','cases':results,
        'library_sha256':hashlib.sha256(Path('moose_app/lib/libfour_phase_fracture-opt.so.0').read_bytes()).hexdigest()}
    Path('validation/evidence/reference-model/fixed-channels.json').write_text(json.dumps(record,indent=2)+'\n')
    print('Passed intrinsic fraction sweep, both pure fluids, Brinkman blend and aggregate variable-fraction weak work.')

if __name__=='__main__':main()
