"""Prescribed-state history test of full backward Euler phase storage (not a PDE solve)."""
import csv,hashlib,json,re,subprocess
from pathlib import Path
import numpy as np
from generate_one_solid_probe import one_solid_probe as generate,reference_data
import argparse
from model import properties


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--name',required=True);args=parser.parse_args()
    target=Path('validation/evidence/reference-model')/(args.name+'.json');assert not target.exists()
    root=Path('.agent-runtime/reference-model');root.mkdir(exist_ok=True)
    path=root/(args.name+'.i');base=Path('build/reference-model')/args.name
    assert not path.exists() and not base.with_suffix('.csv').exists()
    generate(path)
    text=path.read_text()
    for name in ('ux','uy'):
        pattern=r'(\['+name+r'_function\]\n.*?expression = \x27)(.*?)(\x27)'
        text=re.sub(pattern,lambda match:match[1]+'(1+t)*('+match[2]+')'+match[3],text,flags=re.S)
    times={'damage':(.35,.1),'pw':(.3,.2),'sg':(.25,.05)}
    functions=[]
    for name,(initial,rate) in times.items():
        functions += [f'  [{name}_time]','    type = ParsedFunction',f"    expression = '{initial}+{rate}*t'",'  []']
    text=text.replace('[Functions]\n','[Functions]\n'+'\n'.join(functions)+'\n')
    aux=[]
    for name in ('ux','uy','damage','pw','sg'):
        function=name+'_function' if name in ('ux','uy') else name+'_time'
        aux += [f'  [{name}_history]','    type = FunctionAux',f'    variable = {name}',f'    function = {function}',"    execute_on = 'INITIAL TIMESTEP_BEGIN'",'  []']
    text=text.replace('[AuxKernels]\n','[AuxKernels]\n'+'\n'.join(aux)+'\n')
    rates=[]
    for phase in ('gas','water'):
        rates += [f'  [fracture_{phase}_mass_rate]','    type = ADElementAverageMaterialProperty',f'    mat_prop = fracture_{phase}_mass_rate',"    execute_on = 'INITIAL TIMESTEP_END'",'  []']
    text=text.replace('[Postprocessors]\n','[Postprocessors]\n'+'\n'.join(rates)+'\n')
    text=text.replace('  type = Steady','  type = Transient\n  scheme = implicit-euler\n  dt = .1\n  end_time = .3')
    path.write_text(text)
    with path.with_suffix('.log').open('w') as log:
        subprocess.run(['moose_app/four_phase_fracture-opt','--n-threads=1','-i',str(path),'Outputs/file_base='+str(base)],stdout=log,stderr=subprocess.STDOUT,check=True)
    rows=list(csv.DictReader(base.with_suffix('.csv').open()));errors=[];previous=None;previous_time=None
    F0=np.array([[1.08,.04,0],[-.02,.98,0],[0,0,1.]])
    for row in rows:
        time=float(row['time']);F=np.eye(3)+(1+time)*(F0-np.eye(3))
        expected=properties(F,.35+.1*time,np.zeros(3),.3+.2*time,.25+.05*time,reference_data())
        for stem in ['fracture_solid_fraction','fracture_mineral_volume']:
            expected[stem]=expected.pop(stem+'_A');expected.pop(stem+'_B')
        expected['fracture_solid_reference_mass']=float(reference_data().phi0[0]*reference_data().rho0[0])
        defects={name:abs(float(row[name])-value)/max(1.,abs(value)) for name,value in expected.items()}
        if previous is not None:
            for phase in ('gas','water'):
                name=f'fracture_{phase}_reference_mass'
                exact=(expected[name]-previous[name])/(time-previous_time)
                defects[f'fracture_{phase}_mass_rate']=abs(float(row[f'fracture_{phase}_mass_rate'])-exact)
        assert max(defects.values())<2e-6,(time,sorted(defects.items(),key=lambda item:-item[1])[:5])
        errors.append({'time':time,'defects':defects});previous=expected;previous_time=time
    target.write_text(json.dumps({'scope':'one-solid manufactured material state history, not coupled PDE verification','cases':errors,
        'input':str(path),'input_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
        'material_sha256':hashlib.sha256(Path('moose_app/src/materials/ADReferenceDamageEnergy.C').read_bytes()).hexdigest(),
        'library_sha256':hashlib.sha256(Path('moose_app/lib/libfour_phase_fracture-opt.so.0').read_bytes()).hexdigest()},indent=2)+'\n')
    print('Passed full reconstructed backward Euler gas and water storage history.')

if __name__=='__main__':main()
