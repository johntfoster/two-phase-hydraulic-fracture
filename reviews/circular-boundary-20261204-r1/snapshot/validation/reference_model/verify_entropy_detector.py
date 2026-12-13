"""Compiled parent entropy detector: affine source cancellation and stationary face jumps."""
from pathlib import Path
import csv,hashlib,json,subprocess
from input_file import block,section


def generate(path,source,jump):
    aux={'saturation':{},'saturation_cell':{'family':'MONOMIAL','order':'CONSTANT'},
         'nu':{'family':'MONOMIAL','order':'CONSTANT'},'residual':{'family':'MONOMIAL','order':'CONSTANT'}}
    functions={'saturation':{'type':'ParsedFunction','expression':"'.2+.1*x+.05*y'"},
        'increment':{'type':'ParsedFunction','expression':"'if(x>.5,.1,0)'" if jump else "'0'"},
        'wx':{'type':'ParsedFunction','expression':"'-(1+3*x+2*y)'"},
        'wy':{'type':'ParsedFunction','expression':"'2+x-4*y'"}}
    materials={'constants':{'type':'ADGenericConstantMaterial','prop_names':"'fracture_J density porosity source'",'prop_values':f"'1 1 .25 {source}'"},
        'flux':{'type':'ADGenericFunctionVectorMaterial','prop_names':'negative_flux','prop_values':"'wx wy 0'"},
        'speed':{'type':'GenericFunctionVectorMaterial','prop_names':'speed','prop_values':"'1 0 0'"},
        'mass':{'type':'ADParsedMaterial','property_name':'mass','coupled_variables':"'saturation saturation_cell'",'expression':"'.25*(saturation+saturation_cell)'"}}
    coupled={'saturation':'saturation','saturation_enrichment':'saturation_cell','negative_mass_flux':'negative_flux','density':'density','porosity':'porosity','wave_speed':'speed'}
    userobjects={'jumps':dict(coupled,type='ReferenceEGFluxJumpIndicator',execute_on="'INITIAL TIMESTEP_END'",force_preaux='true')}
    posts={'spread':{'type':'ReferenceEGEntropySpread','saturation':'saturation','saturation_enrichment':'saturation_cell','execute_on':"'INITIAL TIMESTEP_END'",'force_preaux':'true'}}
    sensor=dict(coupled,type='ReferenceEGEntropyViscosityAux',reference_mass='mass',reference_mass_source='source',entropy_spread='spread',flux_jump_indicator='jumps',execute_on="'INITIAL TIMESTEP_END'")
    auxiliaries={name:dict(sensor,variable=name,quantity=quantity) for name,quantity in (('nu','viscosity'),('residual','residual'))}
    for name in ('nu','residual'):
        for extreme in ('min','max'):
            posts[name+'_'+extreme]={'type':'ElementExtremeValue','variable':name,'value_type':extreme,'execute_on':"'INITIAL TIMESTEP_END'"}
    text='[Mesh]\n  type = GeneratedMesh\n  dim = 2\n  nx = 2\n  ny = 2\n  elem_type = QUAD9\n[]\n[Problem]\n  solve = false\n[]\n'
    for title,objects in (('AuxVariables',aux),('Functions',functions),('ICs',{'saturation':{'type':'FunctionIC','variable':'saturation','function':'saturation'},'increment':{'type':'FunctionIC','variable':'saturation_cell','function':'increment'}}),('Materials',materials),('AuxKernels',auxiliaries),('UserObjects',userobjects),('Postprocessors',posts)):
        text+=section(title,[block(n,p) for n,p in objects.items()])
    text+='[Executioner]\n  type = Transient\n  scheme = implicit-euler\n  dt = .1\n  end_time = .1\n  [Quadrature]\n    order = FIFTH\n  []\n[]\n[Outputs]\n  csv = true\n[]\n'
    path.write_text(text)


def main():
    runtime=Path('.agent-runtime/reference-model/entropy-detector');runtime.mkdir(parents=True,exist_ok=True)
    output=Path('build/reference-model/entropy-detector');output.mkdir(parents=True,exist_ok=True);records=[]
    for name,source,jump in [('balanced_affine_source',7,False),('unbalanced_affine_source',6,False),('stationary_saturation_jump',7,True)]:
        path=runtime/(name+'.i');base=output/name;generate(path,source,jump)
        with (runtime/(name+'.log')).open('w') as log:subprocess.run(['moose_app/four_phase_fracture-opt','--n-threads=1','-i',str(path),'Outputs/file_base='+str(base)],stdout=log,stderr=subprocess.STDOUT,check=True)
        rows=[{k:float(v) for k,v in r.items()} for r in csv.DictReader(base.with_suffix('.csv').open())]
        for row in rows:
            if name=='balanced_affine_source':assert row['nu_max']<1e-11 and row['residual_max']<1e-10,row
            else:assert row['nu_min']>1e-5 and row['residual_min']>0,row
        records.append({'case':name,'source':source,'exact_physical_flux_divergence':7,'stationary_saturation_jump':jump,'values':rows,'input_sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
    Path('validation/evidence/reference-model/entropy-detector.json').write_text(json.dumps({'scope':'compiled numerical detector only; known affine physical flux and exact source cancellation, including a nonzero stationary facet signal','records':records,'library_sha256':hashlib.sha256(Path('moose_app/lib/libfour_phase_fracture-opt.so.0').read_bytes()).hexdigest()},indent=2)+'\n')
    print('Passed affine source cancellation, unresolved volume residual and stationary facet detection.')

if __name__=='__main__':main()
