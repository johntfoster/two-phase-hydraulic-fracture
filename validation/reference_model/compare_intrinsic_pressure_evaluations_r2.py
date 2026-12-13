"""Compare fully audited same-library trajectories under two pressure evaluations.

Verify the complete generated-input contract and compare all saved fields
at identical stages. Iteration counts are reported separately. The existing
absolute field gate is retained; finite-quadrature differences are recorded.
"""
import argparse
import copy
import json
from pathlib import Path
import re

import numpy as np

from compare_qualified_pressure_gauge_histories import fields,sha
from accepted_history_snapshot import require_closed_history_data
from prepared_intrinsic_pressure_gradient import adapt
from verify_intrinsic_pressure_input import read_parts


def normalized(value):
    return {k:normalized(v) for k,v in value.items()} if isinstance(value,dict) else str(value)


def qualified(case,prefix):
    E=Path('validation/evidence/reference-model')
    receipt=E/(case+'.json');run=json.loads(receipt.read_text())
    assert require_closed_history_data(run) and run['all_ranks_library_verified']
    p=run['parameters']
    assert p['material_interface']=='one_solid_s_g_w' and 0<=p['gas']<1
    assert not p['matched'] and p['condense_solid_velocity'] and not p['freeze']
    paths=[receipt]
    for suffix,marker in [('domain-r1','passed'),('mass-r1','passed'),
                         ('damage-ledger-r1','normal_cone_ledger_passed'),
                         ('constrained-work-r1','passed'),('fluid-work-r1','passed'),
                         ('fluid-constraint-work-r1','passed')]:
        path=E/(prefix+suffix+'.json');record=json.loads(path.read_text())
        assert record['case']==case and record[marker],path
        if p['gas'] and suffix in ('mass-r1','fluid-work-r1'):
            assert record['both_phase_entropy']
            contract=record['entropy_contract']
            assert contract['active'] and contract['same_accepted_state_maximum_verified']
            assert contract['total_pressure_density_difference_wiring_verified']
        paths.append(path)
    for path in paths:
        for name,digest in json.loads(path.read_text())['bindings'].items():assert sha(name)==digest,name
    return run,paths


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('original');parser.add_argument('gradient')
    parser.add_argument('--original-gate-prefix',required=True)
    parser.add_argument('--gradient-gate-prefix',required=True)
    parser.add_argument('--name',required=True)
    args=parser.parse_args();E=Path('validation/evidence/reference-model')
    output=E/(args.name+'.json');assert not output.exists()
    original,paths=qualified(args.original,args.original_gate_prefix)
    gradient,more=qualified(args.gradient,args.gradient_gate_prefix);paths+=more
    assert original['exit_code']==gradient['exit_code']==0
    assert original['library_sha256']==gradient['library_sha256']
    for key in ('material','gas','rate','dt','end','source_start_time','well_half_width',
                'quadrature_order','unit_scales_SI','beta_s','water_bulk','condense_solid_velocity','prepared_from'):
        assert original['parameters'][key]==gradient['parameters'][key],key
    assert gradient['parameters']['intrinsic_pressure_work_evaluation']=='reference pressure gradient, interior pressure jump, exterior pressure work'
    mechanical=E/(args.gradient_gate_prefix+'constrained-work-r1.json')
    assert json.loads(mechanical.read_text())['actual_pressure_gradient_operator_audited']
    decks=[]
    for run in (original,gradient):
        command=run['command'];path=Path(command[command.index('-i')+1])
        assert run['bindings'][str(path)]==sha(path);paths.append(path);decks.append(path.read_text())
    expected=adapt(copy.deepcopy(read_parts(decks[0])))
    assert normalized(expected)==normalized(read_parts(decks[1]))
    sections=[dict(re.findall(r'^\[(\w+)\]\n(.*?)^\[\]\n',text,flags=re.M|re.S)) for text in decks]
    assert set(sections[0])==set(sections[1])
    changed=set(expected)
    for key in sections[0]:
        if key not in changed:assert sections[0][key]==sections[1][key],key
    a,pa=fields(args.original);b,pb=fields(args.gradient);paths += [pa,pb]
    for key in ('time','conn','points'):np.testing.assert_array_equal(a[key],b[key])
    errors={}
    for kind in ('nodal','cell','glob'):
        assert set(a[kind])==set(b[kind]),kind
        for name in a[kind]:
            if kind=='glob' and name in ('nonlinear_iterations','linear_iterations'):continue
            errors[kind+'/'+name]=float(np.max(abs(a[kind][name]-b[kind][name])))
    histories={}
    for kind in ('nonlinear_iterations','linear_iterations'):
        histories[kind]={label:f['glob'].get(kind,np.array([])).tolist()
                         for label,f in [('original',a),('gradient',b)]}
    for path in paths:
        if path.suffix=='.json':
            record=json.loads(path.read_text())
            for name,digest in record.get('bindings',{}).items():assert sha(name)==digest,name
    paths += [Path(__file__),Path('validation/reference_model/prepared_intrinsic_pressure_gradient.py'),
        Path('validation/reference_model/compare_qualified_pressure_gauge_histories.py'),
        Path('validation/reference_model/verify_intrinsic_pressure_input.py')]
    maximum=max(errors.values());passed=maximum<5e-11
    result=dict(passed=passed,scope=__doc__,original_case=args.original,gradient_case=args.gradient,
        maximum_absolute_field_difference=maximum,absolute_field_gate=5e-11,errors=errors,
        iteration_histories=histories,library_sha256=original['library_sha256'],
        complete_input_contract_verified=True,both_histories_passed_independent_actual_operator_mass_and_work=True,
        native_restart_or_performance_verified=False,physical_opening_resolution_verified=False,
        bindings={str(p):sha(p) for p in paths})
    with output.open('x') as stream:stream.write(json.dumps(result,indent=2)+'\n')
    print(output,passed,maximum,flush=True)
    assert passed,'Preserve failed equivalence; do not relax the existing field gate.'


if __name__=='__main__':main()
