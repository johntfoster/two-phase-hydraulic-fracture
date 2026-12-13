"""Prepare a flow/mechanics split comparison from an audited growing crack.

Transfer the complete loaded solution through Exodus because the two-system
split cannot load a one-system native checkpoint. Require a separate zero-step
transfer check before advancing either comparison. This prepares inputs only.
"""
from pathlib import Path
import argparse
import copy
import hashlib
import json
import re
import sys
from netCDF4 import Dataset, chartostring
from verify_unused_gradient_coupled_parity import read
from compare_joint_startup_scales import section as get_section

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from input_file import block, section


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def checked(path):
    result = json.loads(path.read_text())
    for source, digest in result.get('bindings', {}).items():
        assert sha(source) == digest, source
    return result


def replace_section(text, name, replacement):
    old = get_section(text, name)
    assert text.count(old) == 1
    return text.replace(old, replacement)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-summary', required=True)
    parser.add_argument('--split-app', type=Path, required=True)
    parser.add_argument('--comparison-step', type=float, default=.01)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    evidence = Path('validation/evidence/reference-model')
    summary_path = evidence/(args.source_summary+'.json')
    summary = checked(summary_path)
    assert summary['passed'] and summary['physical_tolerances_unchanged']
    assert {r['label'] for r in summary['stages']} == {
        'common-damage', 'damage-history', 'mass', 'admissibility', 'work', 'matrix-storage'}
    for row in summary['stages']:
        assert row['exit_code'] == 0 and checked(Path(row['receipt']))['passed']
    source = summary['case']
    receipt_path = evidence/(source+'.json')
    receipt = checked(receipt_path)
    assert receipt['exit_code'] == 0 and receipt['all_ranks_library_verified']
    params = receipt['parameters']
    assert params['beta_s'] == params['water_bulk'] == 0
    assert params['stage'] == 'coupled_loading' and params['regime'] == 'toughness'
    original = Path(receipt['command'][receipt['command'].index('-i')+1])
    assert sha(original) == receipt['input_sha256']
    source_root = Path(params['app']).resolve().parent
    destination_root = args.split_app.resolve().parent
    assert args.split_app.is_file()
    physical_sources = []
    for directory in ['src', 'include']:
        for left in sorted((source_root/directory).rglob('*')):
            if left.is_file() and left.suffix in ['.C', '.h']:
                right = destination_root/left.relative_to(source_root)
                assert right.is_file() and left.read_bytes() == right.read_bytes(), left
                physical_sources.extend([left, right])
    assert len(physical_sources) >= 140
    fields, field_path = read(source)
    with Dataset(field_path) as dataset:
        ids = list(dataset['eb_prop1'][:])
        names = list(chartostring(dataset['eb_names'][:]))
        source_boundary_name = names[ids.index(10)]
        assert source_boundary_name
    start = float(fields['time'][-1])
    assert start == params['end'] and start > 0
    step = args.comparison_step*params['time_scale']
    assert step > 0
    scalars = fields['glob']
    assert 'pressure_gauge' in scalars
    count = 2*params['modes']+1
    amplitudes = [float(scalars['amplitudes_'+str(i)][-1]) for i in range(count)]
    text = original.read_text()
    variables = ['ux', 'uy', 'qx', 'qy', 'd', 'pw', 'pressure_cell']
    ics = [block(v, dict(type='SolutionIC', variable=v,
        solution_uo='prepared_fields', from_variable=v, block='domain',
        from_subdomains='domain')) for v in variables]
    ics.append(block('normal_reaction_w', dict(type='SolutionIC',
        variable='normal_reaction_w', solution_uo='prepared_fields',
        from_variable='normal_reaction_w', block=10,
        from_subdomains=source_boundary_name)))
    for name, values in [('amplitudes', amplitudes),
                         ('pressure_gauge', [float(scalars['pressure_gauge'][-1])])]:
        ics.append(block(name, dict(type='ScalarComponentIC', variable=name,
            values="'"+' '.join(repr(v) for v in values)+"'")))
    text = replace_section(text, 'ICs', section('ICs', ics))
    old = re.search(r'^  \[prepared_fields\]\n.*?^  \[\]\n', text, re.M|re.S)
    assert old
    new = block('prepared_fields', dict(type='SolutionUserObject',
        mesh=str(field_path.resolve()),
        system_variables="'"+' '.join(variables+['normal_reaction_w'])+"'",
        timestep='LATEST', nodal_variable_order='SECOND'))+'\n'
    text = text[:old.start()]+new+text[old.end():]
    assert '  start_time = ' not in text
    text = text.replace('[Executioner]\n', '[Executioner]\n  start_time = '+repr(start)+'\n')
    for key, value in [('dtmin', step), ('dtmax', step), ('end_time', start+step)]:
        text, number = re.subn(r'^  '+key+r' = .*$', '  '+key+' = '+repr(value), text, flags=re.M)
        assert number == 1
    text, number = re.subn(r'^  \[TimeStepper\]\n.*?^  \[\]\n',
        '  [TimeStepper]\n    type = ConstantDT\n    dt = '+repr(step)+'\n  []\n',
        text, flags=re.M|re.S)
    assert number == 1
    text = text.replace('  checkpoint = true\n', '  checkpoint = false\n')
    for title in ['Variables', 'AuxVariables', 'Materials', 'Kernels', 'DGKernels',
                  'BCs', 'Bounds', 'ScalarKernels', 'DiracKernels', 'Mesh']:
        assert get_section(text, title) == get_section(original.read_text(), title), title
    runtime = Path('.agent-runtime/reference-model/wilson-landis')/args.name
    assert not runtime.exists()
    runtime.mkdir()
    paths = [Path(__file__), summary_path, receipt_path, original, field_path,
             args.split_app.resolve(), destination_root/'lib/libfour_phase_fracture-opt.so.0',
             *physical_sources]
    plans = []
    for mode in ['advance', 'readback']:
        deck = runtime/(mode+'.i')
        content = text if mode == 'advance' else re.sub(r'^  end_time = .*$',
            '  end_time = '+repr(start), text, flags=re.M)
        deck.write_text(content)
        p = copy.deepcopy(params)
        p.update(start=start, end=start+step if mode == 'advance' else start,
            dt=step, dtmin=step, dtmax=step, time_stepper='ConstantDT',
            restart_from=source, loaded_solution_transfer=True,
            initialization_method='Exodus solution-field transfer; not native checkpoint recovery',
            scientific_equations_changed=False, app=str(args.split_app.resolve()))
        manifest = runtime/(mode+'-input.json')
        manifest.write_text(json.dumps(dict(scope=__doc__, deck=str(deck),
            deck_sha256=sha(deck), parameters=p, source_summary=str(summary_path),
            zero_advance_transfer_required=True, initialization_verified=False, source_lower_block_name=source_boundary_name,
            full_KGD_agreement_verified=False,
            bindings={str(q): sha(q) for q in [*paths, deck]}), indent=2)+'\n')
        plans.append(str(manifest))
    output = evidence/(args.name+'-input.json')
    assert not output.exists()
    output.write_text(json.dumps(dict(scope=__doc__, prepared=True, source=source,
        start_time=start, step=step, physical_source_files_identical=len(physical_sources)//2,
        plans=plans, no_application_executed=True, loaded_state_transfer_verified=False,
        production_promoted=False, bindings={str(p): sha(p) for p in [Path(__file__),
            *[Path(p) for p in plans]]}), indent=2)+'\n')
    print(output)


if __name__ == '__main__':
    main()
