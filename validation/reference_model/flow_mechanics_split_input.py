"""Partition an existing finite-model input without changing its physical rows.

Use a fresh start from its prepared initial fields, not a single-system native
restart. Preserve displacement and damage in one block, and all mobile-phase
velocities, pressure and saturation in the other. An optional pressure-iterate
term vanishes when the original coupled residual meets its tolerance.
"""
from pathlib import Path
import argparse
import hashlib
import json
import re

from input_file import block, section
from verify_intrinsic_pressure_input import read_parts


def convert(text, coefficient):
    parts = read_parts(text)
    before = read_parts(text)
    mechanics = {'ux', 'uy', 'uz', 'd', 'amplitudes'}
    partition = {}
    for name, values in parts['Variables'].items():
        assert 'solver_sys' not in values
        values['solver_sys'] = 'mechanics' if name in mechanics else 'flow'
        partition[name] = values['solver_sys']
    assert partition['d'] == 'mechanics'
    assert partition['pw'] == partition['pressure_cell'] == 'flow'
    assert '[Preconditioning]' not in text and 'multi_system_fixed_point' not in text
    names = re.findall(r'^  petsc_options_iname = (.+)$', text, re.M)
    values = re.findall(r'^  petsc_options_value = (.+)$', text, re.M)
    assert len(names) == len(values) == 1
    assert 'vinewtonrsls' in values[0]
    for title in ['Variables', 'Materials', 'Kernels']:
        if title == 'Materials' and coefficient > 0:
            parts[title]['split_iteration_weight'] = dict(type='ADParsedMaterial',
                property_name='split_iteration_weight', coupled_variables='d',
                expression='d*d+1e-6', block='domain')
        if title == 'Kernels' and coefficient > 0:
            for var in ['pw', 'pressure_cell']:
                parts[title]['split_'+var] = dict(type='ADFlowMechanicsSplitStabilization',
                    variable=var, pressure='pw', enrichment='pressure_cell',
                    coefficient=coefficient, weight='split_iteration_weight', block='domain')
        pattern = r'^\['+title+r'\]\n.*?^\[\]\n'
        replacement = section(title, [block(n,v) for n,v in parts[title].items()])
        text, count = re.subn(pattern, lambda _:replacement, text, flags=re.M|re.S)
        assert count == 1
    text = text.replace('[Problem]\n', "[Problem]\n  nl_sys_names = 'mechanics flow'\n  extra_tag_solutions = 'split_previous'\n", 1)
    lag = block('split_lag', dict(type='FlowMechanicsSplitLag', flow_system='flow'))
    text = text.replace('[UserObjects]\n', '[UserObjects]\n'+lag+'\n', 1)
    assert text.count('type = FlowMechanicsSplitLag') == 1
    text = re.sub(r'^  petsc_options_(?:iname|value) = .+\n', '', text, flags=re.M)
    text = text.replace('[Executioner]\n', "[Executioner]\n  system_names = 'flow mechanics'\n  multi_system_fixed_point = true\n  multi_system_fixed_point_convergence = split_root\n", 1)
    text += '\n[Preconditioning]\n'
    for system in ['mechanics', 'flow']:
        text += '  ['+system+']\n    type = SMP\n    full = true\n    nl_sys = '+system+'\n'
        text += '    petsc_options_iname = '+names[0]+'\n'
        text += '    petsc_options_value = '+(values[0] if system == 'mechanics' else values[0].replace('vinewtonrsls','newtonls'))+'\n  []\n'
    text += '[]\n[Convergence]\n'+block('split_root', dict(type='FlowMechanicsSplitConvergence',
        flow_system='flow', absolute_tolerance=1e-12, max_iterations=100))+'\n[]\n'
    after = read_parts(text)
    for title in ['DGKernels', 'BCs', 'ScalarKernels']:
        assert after[title] == before[title], title
    for title in ['Materials', 'Kernels']:
        for key, value in before[title].items():
            assert after[title][key] == value, (title, key)
    for key, value in before['Variables'].items():
        changed = dict(after['Variables'][key])
        changed.pop('solver_sys')
        assert changed == value, key
    return text, partition


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('source', type=Path)
    p.add_argument('output', type=Path)
    p.add_argument('--stabilization', type=float, default=1.6)
    a = p.parse_args()
    assert a.stabilization >= 0 and not a.output.exists()
    text, partition = convert(a.source.read_text(), a.stabilization)
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(text)
    sha = lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    a.output.with_suffix('.contract.json').write_text(json.dumps(dict(
        scope=__doc__, source=str(a.source), output=str(a.output),
        partition=partition, numerical_stabilization=a.stabilization,
        coupled_residual_tolerance=1e-12, original_physical_rows_unchanged=True,
        scientific_equations_changed=False, numerical_qualification_passed=False,
        bindings={str(p):sha(p) for p in [Path(__file__), a.source, a.output]}), indent=2)+'\n')
    print(a.output)


if __name__ == '__main__':
    main()
