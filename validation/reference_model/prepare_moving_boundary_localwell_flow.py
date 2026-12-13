"""Prepare and run the same physical injection with a moving impermeable wall."""
from pathlib import Path
import argparse
import copy
import json
import os
import re
import subprocess
import sys
import types

import mpi_case_runner as runner
sys.path.insert(0, str(Path(__file__).resolve().parent / 'wilson_landis'))
from verify_kgd_bracket_prefix import checked, sha


def section(text, name):
    matches = re.findall(r'^\[' + name + r'\]\n.*?^\[\]\n', text, re.M | re.S)
    assert len(matches) == 1, name
    return matches[0]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--execute', action='store_true')
    a = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    name = 'localwell-n48-moving-boundary-water-t1-r1'
    runtime = Path('.agent-runtime/reference-model') / name
    config_path = E / (name + '-input-r1.json')
    source_path = E / 'pressure-work-compliant-skeleton-low-permeability-localwell-n48-t1-r1.json'
    source = checked(source_path)
    assert checked(E / 'localwell-n48-stationary-ledger-audits-r2-execution.json')['passed']
    prep_name = 'localwell-n48-traction-free-preparation-r1-prepare'
    prep_path = E / (prep_name + '.json')
    prep = checked(prep_path)
    eq = E / 'localwell-n48-traction-free-preparation-r1-equilibrium-r2.json'
    domain = E / 'localwell-n48-traction-free-preparation-r1-domain-r1.json'
    controls = E / 'solid-following-fluid-boundary-controls-qualified-r1.json'
    for p in [eq, domain, controls]:
        assert checked(p)['passed']
    assert prep['exit_code'] == 0 and prep['all_ranks_library_verified']
    assert prep['parameters']['material'] == source['parameters']['material']
    app = Path(prep['parameters']['app']).resolve()
    library = app.parent / 'lib/libfour_phase_fracture-opt.so.0'
    assert sha(library) == prep['library_sha256']
    original = Path(source['command'][source['command'].index('-i') + 1])
    prep_deck = Path(prep['command'][prep['command'].index('-i') + 1])
    prep_field = Path('build/reference-model') / (prep_name + '.e')
    assert sha(original) == source['input_sha256']
    assert sha(prep_deck) == prep['input_sha256']
    if not a.execute:
        assert not config_path.exists()
        runtime.mkdir(exist_ok=False)
        before = original.read_text()
        text = before.replace(section(before, 'Mesh'), section(prep_deck.read_text(), 'Mesh'))
        for block, variable, boundary in [('ux_boundary','ux',"'pin_origin'"),
                ('uy_boundary','uy',"'pin_origin pin_rotation'"),
                ('ux','ux',"'pin_origin'"), ('uy','uy',"'pin_origin pin_rotation'")]:
            kind = 'ConstantIC' if block.endswith('_boundary') else 'DirichletBC'
            old = f"  [{block}]\n    type = {kind}\n    variable = {variable}\n    boundary = 'left right top bottom'"
            assert text.count(old) == 1
            text = text.replace(old, old.replace("'left right top bottom'", boundary))
        for velocity, displacement in [('vwx','ux'), ('vwy','uy')]:
            old = f"  [{velocity}]\n    type = DirichletBC\n    variable = {velocity}\n    boundary = 'left right top bottom'\n    value = 0\n  []"
            new = f"  [{velocity}]\n    type = ADFluidFollowsSolidBC\n    variable = {velocity}\n    boundary = 'left right top bottom'\n    displacement = {displacement}\n  []"
            assert text.count(old) == 1
            text = text.replace(old, new)
        old_field = str(Path('build/reference-model') / (source['parameters']['prepared_from'] + '.e'))
        assert text.count(old_field) == 1
        text = text.replace(old_field, str(prep_field))
        unchanged = ['Variables','AuxVariables','Functions','Materials','AuxKernels',
                     'Kernels','DGKernels','ScalarKernels','Bounds','Postprocessors','Executioner','Outputs']
        for name_section in unchanged:
            assert section(before, name_section) == section(text, name_section), name_section
        assert text.count('type = ADFluidFollowsSolidBC') == 2
        deck = runtime / 'flow.i'
        deck.write_text(text)
        parameters = copy.deepcopy(source['parameters'])
        parameters.update(name=name, app=str(app), prepared_from=prep_name,
            preparation_receipt_sha256=sha(prep_path), preparation_exodus_sha256=sha(prep_field),
            displacement_boundary=prep['parameters']['displacement_boundary'],
            phase_velocity_boundary='intrinsic vf equals discrete solid displacement rate; zero relative flow',
            moving_boundary_counterfactual=True, physical_opening_resolution_verified=False,
            mpi_entrypoint_source=str(Path(__file__).resolve()), mpi_entrypoint_sha256=sha(__file__))
        paths = [Path(__file__), original, source_path, prep_path, prep_deck, prep_field, eq, domain, controls, deck]
        result = dict(scope=__doc__, input_prepared=True, application_executed=False,
            deck=str(deck), deck_sha256=sha(deck), parameters=parameters,
            library_sha256=sha(library), unchanged_sections=unchanged,
            wall_cap_seconds=1800, ranks=1, affinity=[14], nice_increment=10,
            hypotheses=['Exterior confinement diverts injection to compression',
                        'Other loading or constitutive effects also control negligible growth'],
            decision='Compare independently audited domain expansion, mineral/water storage, pressure and damage growth with clamped T1 history',
            acceptance='Original mass, work, damage and domain gates; admissible tests use free exterior solid motion and zero relative fluid velocity',
            propagation_or_opening_resolution_inferred=False,
            bindings={str(p):sha(p) for p in paths})
        config_path.write_text(json.dumps(result, indent=2) + '\n')
        print(config_path)
        return
    config = checked(config_path)
    assert sha(library) == config['library_sha256']
    assert not (E / (name + '.json')).exists()
    os.sched_setaffinity(0, {14})
    os.nice(10)
    launcher = Path(sys.prefix) / 'bin/mpiexec'
    assert 'Open MPI) 5.0.8' in subprocess.check_output([str(launcher),'--version'],text=True)
    def launch(command, **kwargs):
        command[:] = ['/usr/bin/timeout','1800',str(launcher),'--bind-to','none',*command[1:]]
        return subprocess.Popen(command, **kwargs)
    runner.RANKS = 1
    runner.subprocess = types.SimpleNamespace(Popen=launch,STDOUT=subprocess.STDOUT)
    runner.run(app,Path(config['deck']),Path('build/reference-model') / name,
               runtime,name,config['parameters'])


if __name__ == '__main__':
    main()
