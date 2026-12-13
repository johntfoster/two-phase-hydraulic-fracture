"""Confirm rejection of a missing mineral branch and negative fixed mass."""
from pathlib import Path
import hashlib,json,re,subprocess
import numpy as np
from generate_material_probe import generate
from model import Data,evaluate


def main():
    runtime=Path('.agent-runtime/reference-model/rejected-states');runtime.mkdir(parents=True,exist_ok=True)
    records=[]
    data=Data(fluid_bulk=np.zeros(2),capillary_offset=0,capillary_curvature=0)
    try:evaluate(np.eye(3),.35,np.zeros(3),-100,.25,data)
    except ValueError as error:assert 'positive-tangent' in str(error),error
    else:raise AssertionError('Independent reference accepted a missing mineral branch')
    for name,options,field,value,message in (
        ('no_mineral_root',{'data':data,'F':np.eye(3),'pw':0},'pw',-100,'no positive-tangent pressure-connected root'),
        ('negative_solid_mass',{'data':Data(mass=np.array([0.,.9]))},'mass_A',-.1,'reference mass must be nonnegative')):
        path=runtime/(name+'.i');generate(path,**options);text=path.read_text()
        pattern=r'(  \['+field+r'\]\n(?:(?!  \[\]).)*?initial_condition = )[^\n]+'
        text,count=re.subn(pattern,lambda match:match[1]+str(value),text,flags=re.S)
        assert count==1,(field,count)
        path.write_text(text)
        result=subprocess.run(['moose_app/four_phase_fracture-opt','--n-threads=1','-i',str(path),'Outputs/file_base=build/reference-model/rejected-'+name],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
        path.with_suffix('.log').write_text(result.stdout)
        assert result.returncode!=0 and message in result.stdout,(name,result.returncode,result.stdout[-2000:])
        records.append({'case':name,'expected_message':message,'exit_code':result.returncode,'input_sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
    receipt={'scope':'explicit no-positive-tangent mineral branch and negative fixed-solid-mass rejection; not a phase-appearance algorithm','records':records,'library_sha256':hashlib.sha256(Path('moose_app/lib/libfour_phase_fracture-opt.so.0').read_bytes()).hexdigest()}
    Path('validation/evidence/reference-model/rejected-states.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print('Passed explicit no-mineral-root and negative-solid-mass rejection checks.')

if __name__=='__main__':main()
