"""Closed rigid-core capillary diffusion with the active finite material.

Trace: eq:ct-current-mass, eq:ct-capillary-chain, eq:ct-flow-brinkman.
Keep the parent centered EG operators and their accepted-state EV objects.
"""
from pathlib import Path
import argparse
import hashlib
import json
import re
import mpi_case_runner
from core_flood import deck
from input_file import block, section
from verify_explicit_grain_core_flood import current_deck

CURVATURE = .2
POROSITY = .25
DIFFUSIVITY = CURVATURE/(2*POROSITY)


def replace_section(text, name, transform):
    pattern = r'^\['+name+r'\]\n(.*?)^\[\]\n'
    matches = list(re.finditer(pattern,text,re.M|re.S))
    assert len(matches) == 1,name
    m = matches[0]
    return text[:m.start(1)]+transform(m[1])+text[m.end(1):]


def current_input(cells, end, dt):
    text = current_deck(cells)
    def variables(s):
        s,n = re.subn(r'^    initial_condition = 0.1\n','',s,flags=re.M)
        assert n == 1
        return s
    text = replace_section(text,'Variables',variables)
    text = replace_section(text,'Functions',lambda s: ''.join(block(n,dict(type='ParsedFunction',expression="'"+v+"'")) for n,v in {
        'initial_saturation':'.5+.1*cos(pi*x)',
        'initial_pressure':'-.01*cos(pi*x)',
        'initial_gas_flux':'.01*pi*sin(pi*x)',
        'initial_water_flux':'-.01*pi*sin(pi*x)'}.items()))
    text += section('ICs',[block(n,dict(type='FunctionIC',variable=v,function=f)) for n,v,f in [
        ('saturation','saturation','initial_saturation'),('pressure','pressure','initial_pressure'),
        ('gas_flux','qg','initial_gas_flux'),('water_flux','qw','initial_water_flux')]])
    text = replace_section(text,'BCs',lambda s: ''.join(block(n,dict(type='DirichletBC',variable=v,boundary="'left right'",value=0)) for n,v in [('gas_closed','qg'),('water_closed','qw')]))
    def materials(s):
        marker='    beta_s = 1e-14\n'
        assert s.count(marker) == 1
        s = s.replace(marker,marker+f'    capillary_offset = 0\n    capillary_curvature = {CURVATURE}\n')
        for name in ['relative_permeability_g','relative_permeability_w','log_sensitivity_g','log_sensitivity_w']:
            pattern=r'^  \['+name+r'\]\n.*?^  \[\]\n'
            m=re.search(pattern,s,re.M|re.S);assert m,name
            value,count=re.subn(r'^    expression = .*$',"    expression = '1'" if name.startswith('relative') else "    expression = '0'",m[0],flags=re.M)
            assert count == 1
            s=s[:m.start()]+value+s[m.end():]
        return s+block('gas_pressure_enrichment',dict(type='ADParsedMaterial',property_name='eg_gas_pressure_enrichment',coupled_variables="'pressure_cell saturation_cell'",expression="'pressure_cell+0.2*saturation_cell'"))
    text = replace_section(text,'Materials',materials)
    def facets(s):
        for name in ['pressure_g','saturation_g']:
            m=re.search(r'^  \['+name+r'\]\n.*?^  \[\]\n',s,re.M|re.S);assert m
            value=m[0].replace('pressure = eg_pressure_enrichment','pressure = eg_gas_pressure_enrichment')
            assert value != m[0]
            s=s[:m.start()]+value+s[m.end():]
        return s
    text = replace_section(text,'DGKernels',facets)
    def posts(s):
        for name in ['outlet_g','outlet_w']:
            s,n=re.subn(r'^  \['+name+r'\]\n.*?^  \[\]\n','',s,flags=re.M|re.S);assert n==1
        return s+block('stored_energy',dict(type='ADElementIntegralMaterialProperty',mat_prop='fracture_reference_energy',execute_on="'INITIAL TIMESTEP_END'"))
    text=replace_section(text,'Postprocessors',posts)
    def executioner(s):
        s,n=re.subn(r'^  end_time = .*$',f'  end_time = {end:.17g}',s,flags=re.M);assert n==1
        s,n=re.subn(r'^  dt = .*$',f'  dt = {dt:.17g}',s,flags=re.M);assert n==1
        return s
    text=replace_section(text,'Executioner',executioner)
    text=re.sub(r'^  sync_times = .*\n','',text,flags=re.M)
    return text


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name',required=True);parser.add_argument('--app',required=True)
    parser.add_argument('--cells',type=int,default=16);parser.add_argument('--end',type=float,default=.2)
    parser.add_argument('--dt',type=float);args=parser.parse_args()
    assert args.cells>=4 and args.end>0
    dt=args.dt or .2/args.cells
    runtime=Path('.agent-runtime/reference-model')/args.name;runtime.mkdir(exist_ok=False)
    path=runtime/'flow.i';path.write_text(current_input(args.cells,args.end,dt))
    sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    parameters=dict(name=args.name,stage='closed_capillary_matrix_redistribution',cells=args.cells,
        end=args.end,dt=dt,capillary_curvature=CURVATURE,reference_porosity=POROSITY,
        reference_diffusivity=DIFFUSIVITY,grain_compliance_choice='physical',beta_s=1e-14,K_s=1e14,
        constant_relative_permeabilities=True,external_mass_supply=False,displacement_order='SECOND',
        pressure_and_saturation='CG1+P0 centered conservative EG with accepted-state entropy viscosity',
        app=str(Path(args.app).resolve()),mpi_entrypoint_source=str(Path(__file__).resolve()))
    manifest=runtime/'input-control.json';parameters['physical_case_manifest']=str(manifest)
    manifest.write_text(json.dumps(dict(scope=__doc__,parameters=parameters,bindings={str(p):sha(p) for p in [Path(__file__),path,Path('agent_workflows/capillary-matrix-redistribution.md'),Path('validation/reference_model/core_flood.py'),Path('validation/reference_model/verify_explicit_grain_core_flood.py')]}),indent=2)+'\n')
    mpi_case_runner.RANKS=1
    mpi_case_runner.run(Path(args.app),path,Path('build/reference-model')/args.name,runtime,args.name,parameters)


if __name__ == '__main__':
    main()
