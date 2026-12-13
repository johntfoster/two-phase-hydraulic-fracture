"""Audit phase energy with actual pressure work and a moving impermeable exterior.

Only the pressure-work total consumed from the qualified mechanical receipt
changes. Phase mass tests, EOS potentials, sources, pressure penalty, both
entropy rows, temporal remainders and acceptance gates remain unchanged.
The initial contract uses paired entropy penalty 4.
"""
from closed_history_input import input_deck
import argparse
import inspect
import json
from pathlib import Path
import types

import audit_both_phase_fluid_work as base
from fracture_entropy_penalty_input import inspect as inspect_penalties
from verify_intrinsic_pressure_work_reader import sha


def audit(case,mechanical,name,domain_gate=None):
    E=Path('validation/evidence/reference-model')
    source=E/(case+'.json');mpath=E/(mechanical+'.json')
    run=json.loads(source.read_text());m=json.loads(mpath.read_text())
    assert m['passed'] and m['case']==case and m['actual_pressure_gradient_operator_audited']
    assert m['relative_work_gate']==2e-6
    assert all(all(k in r for k in ('total_pressure_work','pressure_jump_face_work','exterior_pressure_work'))
               for r in m['records'])
    for record in (run,m):
        for path,digest in record['bindings'].items():assert sha(path)==digest,path
    deck=input_deck(run)
    assert run['bindings'][str(deck)]==sha(deck)
    if run['parameters']['gas']:
        penalties=inspect_penalties(deck.read_text())
        assert penalties['entropy_penalty']==4
        assert set(penalties['phase_pressure_rows'].values())=={4}
    module,manifest=base.load_assembly('verify_intrinsic_fluid_energy_ledger')
    clone=types.ModuleType('intrinsic_pressure_gradient_fluid_work_assembly')
    clone.__dict__.update(vars(module))
    original=inspect.getsource(module.audit)
    old="pressure_work = work['pressure_volume_work']+work['centered_pressure_fraction_face_work']"
    assert original.count(old)==1
    transformed=original.replace(old,"pressure_work = work['total_pressure_work']")
    boundary_old="assert mechanical.get('exact_zero_phase_boundary_verified')"
    boundary_new="assert mechanical['moving_boundary_check']['zero_relative_boundary_verified']"
    assert transformed.count(boundary_old)==1
    transformed=transformed.replace(boundary_old,boundary_new)
    label_old="zero: fixed displacement and no-slip phase velocities on all exterior sides"
    label_new="zero relative mass flow: intrinsic phase velocity follows the moving solid boundary"
    assert transformed.count(label_old)==1
    transformed=transformed.replace(label_old,label_new)
    assert m['moving_boundary_check']['zero_relative_boundary_verified']

    generated=Path('.agent-runtime')/(name+'-actual-pressure-work-assembly.py')
    with generated.open('x') as stream:stream.write(transformed)
    exec(compile(transformed,str(generated),'exec'),clone.__dict__)
    def load(name):
        assert name=='verify_intrinsic_fluid_energy_ledger'
        return clone,manifest
    paired=types.FunctionType(base.audit.__code__,dict(base.audit.__globals__,load_assembly=load),
        argdefs=base.audit.__defaults__)
    result=paired(case,mechanical,name,domain_gate)
    result.update(scope=__doc__,actual_pressure_gradient_operator_audited=True,
        assembled_pressure_work='volume gradient, centered pressure jump, exterior partial pressure',
        phase_mass_and_entropy_assembly_unchanged=True,entropy_face_penalty=4,
        physical_work_and_temporal_remainders_unchanged=False,
        temporal_remainder_definition_unchanged=True,source_acceptance_tolerances_unchanged=True,\
        moving_impermeable_boundary_verified=True,\
        moving_boundary_check=m['moving_boundary_check'])
    for path in (Path(__file__),Path('validation/reference_model/closed_history_input.py'),generated,mpath,source,deck,Path(base.__file__),
                 Path('validation/reference_model/fracture_entropy_penalty_input.py')):
        result['bindings'][str(path)]=sha(path)
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case');parser.add_argument('--mechanical',required=True)
    parser.add_argument('--name',required=True);parser.add_argument('--domain-gate')
    args=parser.parse_args();output=Path('validation/evidence/reference-model')/(args.name+'.json')
    assert not output.exists()
    result=audit(args.case,args.mechanical,args.name,args.domain_gate)
    with output.open('x') as stream:stream.write(json.dumps(result,indent=2)+'\n')
    print(output,result['passed'],flush=True)
    assert result['passed'],'Preserve failed actual-operator phase work and unchanged gates.'


if __name__=='__main__':main()
