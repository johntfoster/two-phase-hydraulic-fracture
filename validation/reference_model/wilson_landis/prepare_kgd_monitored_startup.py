"""Prepare paired mesh controls with a larger first load and variable norms.

Trace the same finite material, mass, flow and damage rows as the original
startup decks. Restore the original text exactly after undoing the time
controls and diagnostic output. Use each mesh's own prepared fields.
No application is executed and no existing producer is modified.
"""
from pathlib import Path
import copy
import hashlib
import json
import re


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def checked(p):
    d = json.loads(Path(p).read_text())
    for source, digest in d.get('bindings', {}).items():
        assert sha(source) == digest, source
    return d


def main():
    E = Path('validation/evidence/reference-model')
    coarse_path = E/'KGD-preserved-porosity-pressure-rows-short-r1.json'
    fine_path = E/'KGD-source-resolution-h0p2-cold-r1-input.json'
    coarse, fine = checked(coarse_path), checked(fine_path)
    assert coarse['exit_code'] == 0 and coarse['all_ranks_library_verified']
    assert fine['input_only_verified'] and not fine['coarse_solution_used']
    originals = [Path(coarse['command'][coarse['command'].index('-i')+1]), Path(fine['deck'])]
    physics = [coarse['parameters'], fine['parameters']]
    assert physics[0]['prepared_case'] != physics[1]['prepared_case']
    for index, (original, old) in enumerate(zip(originals, physics)):
        case = ['KGD-h0p5-monitored-large-start-r1','KGD-h0p2-monitored-large-start-r1'][index]
        runtime = Path('.agent-runtime/reference-model/wilson-landis')/case
        output = E/(case+'-input.json')
        assert not runtime.exists() and not output.exists()
        text = original.read_text()
        assert '[Debug]' not in text
        block = re.search(r'^  \[TimeStepper\]\n.*?^  \[\]\n', text, re.M|re.S)
        end = re.search(r'^  end_time = .*$', text, re.M)
        cap = re.search(r'^  dtmax = .*$', text, re.M)
        assert block and end and cap
        dt = .01002*old['time_scale']
        assert dt > 0
        replacement = f'  [TimeStepper]\n    type = ConstantDT\n    dt = {dt!r}\n    reset_dt = true\n  []\n'
        adapted = text.replace(block[0], replacement).replace(end[0], '  end_time = '+repr(dt))
        adapted = adapted.replace(cap[0], '  dtmax = '+repr(dt))
        debug = '[Debug]\n  show_var_residual_norms = true\n[]\n'
        adapted += debug
        restored = adapted.removesuffix(debug).replace(replacement, block[0])
        restored = restored.replace('  end_time = '+repr(dt), end[0])
        restored = restored.replace('  dtmax = '+repr(dt), cap[0])
        assert restored == text
        p = copy.deepcopy(old)
        p.update(name=case, dt=dt, dtmax=dt, end=dt, initial_dt=dt,
            comparison_dt=.01002, comparison_end=.01002,
            time_stepper='ConstantDT', monitored_large_first_increment=True,
            expected_new_advances=1, original_startup_not_replaced=True)
        runtime.mkdir()
        deck = runtime/'flow.i'
        deck.write_text(adapted)
        source = ('KGD-preserved-porosity-pressure-rows-short-r1' if index == 0
                  else 'KGD-h0p5-monitored-large-start-r1')
        paths = [Path(__file__), coarse_path, fine_path, original, deck,
                 Path('agent_workflows/kgd-monitored-startup.md')]
        result = dict(scope=__doc__, input_only_verified=True, application_executed=False,
            source_execution=source, base_source_execution=coarse_path.stem,
            parameters=p, deck=str(deck), coarse_solution_used=False,
            own_six_physical_audits_required=True,
            original_input_exactly_restored=True,
            only_input_changes='TimeStepper block; endpoint and step cap; built-in variable-residual diagnostic output',
            matched_other_mesh_case=['KGD-h0p2-monitored-large-start-r1','KGD-h0p5-monitored-large-start-r1'][index],
            source_execution_receipt_required_before_run=True,
            bindings={str(path):sha(path) for path in paths})
        output.write_text(json.dumps(result, indent=2)+'\n')
        print(output, flush=True)


if __name__ == '__main__':
    main()
