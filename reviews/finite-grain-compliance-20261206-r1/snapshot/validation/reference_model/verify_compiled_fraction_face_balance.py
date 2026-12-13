"""Constant-pressure balance across a prescribed discontinuous fraction.

Continuous quadratic intrinsic velocity and a cellwise constant auxiliary
fraction isolate the existing pressure-fraction facet. Removing only that
facet is a negative control; neither case solves solid or phase mass balances.
"""
from pathlib import Path
import argparse,hashlib,json,re
import numpy as np
from netCDF4 import Dataset,chartostring
from diagnose_constant_pressure_fraction import generate
from input_file import block,section
import mpi_case_runner


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--name',required=True);p.add_argument('--app',required=True);a=p.parse_args()
    E=Path('validation/evidence/reference-model');out=E/(a.name+'.json');assert not out.exists()
    runtime=Path('.agent-runtime/reference-model')/a.name;runtime.mkdir(parents=True,exist_ok=False)
    mpi_case_runner.RANKS=1;records=[];paths=[Path(__file__),Path(__file__).with_name('diagnose_constant_pressure_fraction.py'),Path(mpi_case_runner.__file__)]
    for include in [True,False]:
        tag='paired' if include else 'omitted-facet';name=a.name+'-'+tag;deck=runtime/(tag+'.i')
        generate(deck,8,'FIFTH',False);text=deck.read_text()
        text=text.replace('[AuxVariables]\n','[AuxVariables]\n'+block('fraction_field',dict(family='MONOMIAL',order='CONSTANT'))+'\n')
        text=text.replace('[Functions]\n','[Functions]\n'+block('piecewise_fraction',dict(type='ParsedFunction',expression="'if(x<.5,.3,.6)'"))+'\n')
        text+=section('ICs',[block('fraction_field',dict(type='FunctionIC',variable='fraction_field',function='piecewise_fraction'))])
        properties=[block('fraction',dict(type='ADParsedMaterial',property_name='fraction',coupled_variables='fraction_field',expression='fraction_field')),
            block('mass',dict(type='ADParsedMaterial',property_name='mass',coupled_variables='fraction_field',expression="'1000*fraction_field'"))]
        text,count=re.subn(r'  \[fractions\]\n.*?  \[\]\n','\n'.join(properties)+'\n',text,flags=re.S);assert count==1
        if not include:
            text,count=re.subn(r'^\[DGKernels\]\n.*?^\[\]\n','',text,flags=re.S|re.M);assert count==1
        deck.write_text(text);base=Path('build/reference-model')/name
        mpi_case_runner.run(Path(a.app).resolve(),deck,base,runtime,name,dict(stage='fixed_state_discontinuous_fraction_pressure_test',
            pressure_fraction_facet_included=include,mean_pressure=1.,no_mass_or_solid_solve=True,mpi_entrypoint_source=str(Path(__file__).resolve())))
        with Dataset(base.with_suffix('.e')) as f:
            names=list(chartostring(f['name_nod_var'][:]))
            velocity=np.asarray(f[f'vals_nod_var{names.index("v")+1}'][-1])
        records.append(dict(facet_included=include,maximum_absolute_velocity=float(np.max(abs(velocity))),
            computed_zero_velocity=bool(np.all(velocity==0.)),execution_receipt=name))
        paths += [deck,E/(name+'.json'),base.with_suffix('.e')]
    passed=bool(records[0]['computed_zero_velocity'] and records[1]['maximum_absolute_velocity']>1e-3)
    out.write_text(json.dumps(dict(scope=__doc__,passed=passed,records=records,
        physical_model_and_pressure_terms_unchanged=True,coupled_fracture_or_transport_verified=False,
        bindings={str(path):hashlib.sha256(path.read_bytes()).hexdigest() for path in paths}),indent=2)+'\n');print(out,records)
    assert passed,'Preserve failed compiled fraction-face control.'


if __name__=='__main__':main()
