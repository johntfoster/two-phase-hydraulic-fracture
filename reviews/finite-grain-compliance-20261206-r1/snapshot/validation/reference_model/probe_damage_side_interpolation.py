"""Native side interpolation of bounded Q1 damage and a constant-one field.

A passive problem measures interpolation errors without changing admissibility
checks or evaluating a constitutive law. It is not flow verification.
"""
from pathlib import Path
import argparse,csv,hashlib,json,os,subprocess,time

from input_file import block,section


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--name',required=True);args=parser.parse_args()
    output=Path('validation/evidence/reference-model')/(args.name+'.json');assert not output.exists()
    source=Path('.agent-runtime/reference-model/preparation-reader-order-probe-r1/single_second_order_reader.i');text=source.read_text()
    marker='  [starter]\n    type = BoundingBoxNodeSetGenerator\n    input = domain\n';assert text.count(marker)==1
    extra=block('upper',dict(type='SubdomainBoundingBoxGenerator',input='domain',bottom_left="'0 3 0'",top_right="'6 6 0'",block_id=2,block_name='upper'))
    extra+=block('midline',dict(type='SideSetsBetweenSubdomainsGenerator',input='upper',primary_block='domain',paired_block='upper',new_boundary='midline'))
    text=text.replace(marker,extra+marker.replace('input = domain','input = midline'))
    text=text.replace('    block = domain\n','')
    marker='[Variables]\n';assert text.count(marker)==1;text=text.replace(marker,marker+block('unit',dict(initial_condition=1)))
    marker='[Kernels]\n';assert text.count(marker)==1;text=text.replace(marker,marker+block('unit',dict(type='NullKernel',variable='unit')))
    additions=section('Materials',[block('damage_error',dict(type='ADParsedMaterial',property_name='damage_error',coupled_variables='d',expression="'max(d-1,0)'")),block('unit_error',dict(type='ADParsedMaterial',property_name='unit_error',coupled_variables='unit',expression="'max(unit-1,0)'"))])
    entries=[]
    for variable in ['d','unit']:
        for extreme in ['max','min']:
            entries.append(block(variable+'_'+extreme,dict(type='SideExtremeValue',variable=variable,boundary='midline',value_type=extreme,execute_on="'INITIAL FINAL'")))
    for kind in ['damage_error','unit_error']:entries.append(block(kind+'_average',dict(type='ADSideAverageMaterialProperty',property=kind,boundary='midline',execute_on="'INITIAL FINAL'")))
    additions+=section('Postprocessors',entries)
    text=text.replace('[Executioner]\n',additions+'[Executioner]\n');text=text.replace('  type = Steady\n','  type = Steady\n  [Quadrature]\n    order = FIFTH\n  []\n');text=text.replace('  exodus = true\n','  exodus = true\n  csv = true\n')
    runtime=Path('.agent-runtime/reference-model')/args.name;runtime.mkdir(exist_ok=False);deck=runtime/'probe.i';deck.write_text(text)
    app=Path('.agent-runtime/hydraulic-small-opening-cohort-r2/moose_app/four_phase_fracture-opt').resolve();library=(app.parent/'lib/libfour_phase_fracture-opt.so.0').resolve();base=Path('build/reference-model')/args.name;log=runtime/'probe.log'
    environment=dict(os.environ,OMP_NUM_THREADS='1');environment.pop('LD_PRELOAD',None)
    observed={}
    with log.open('w') as f:
        process=subprocess.Popen([str(app),'--n-threads=1','-i',str(deck),'Outputs/file_base='+str(base)],stdout=f,stderr=subprocess.STDOUT,env=environment)
        while process.poll() is None:
            try:
                mapped={str(Path(v.split()[-1]).resolve()) for v in (Path('/proc')/str(process.pid)/'maps').read_text().splitlines() if 'libfour_phase_fracture-opt.so' in v}
                if mapped:observed={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in mapped}
            except (FileNotFoundError,ProcessLookupError):pass
            time.sleep(.02)
    exit_code=process.returncode
    assert set(observed.values())=={hashlib.sha256(library.read_bytes()).hexdigest()}

    rows=list(csv.DictReader(base.with_suffix('.csv').open())) if base.with_suffix('.csv').exists() else []
    paths=[Path(__file__),Path(__file__).with_name('input_file.py'),source,deck,log,app,library]+[p for p in [base.with_suffix('.csv'),base.with_suffix('.e')] if p.exists()]
    output.write_text(json.dumps(dict(scope=__doc__,exit_code=exit_code,observed_application_libraries=observed,history=rows,constitutive_or_flow_verification_established=False,bindings={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),indent=2)+'\n');print(output,rows);assert exit_code==0


if __name__=='__main__':main()
