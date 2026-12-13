"""Prepare a fresh shorter-core growth replay at qualified long-core times.

The complete future sequence is present from the first chunk so native
recovery can retain it. Only a global step-count limit bounds each chunk.
The own shorter-core equilibrium supplies the initial fields.
"""
from pathlib import Path
import argparse
import json
import re

import numpy as np
from netCDF4 import Dataset

from prepare_kgd_extent_loading_r2 import checked, sha
from kgd_actual_mesh_metadata import measured_metadata, dependencies


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', required=True)
    parser.add_argument('--history', required=True)
    parser.add_argument('--steps', type=int, required=True)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    evidence = Path('validation/evidence/reference-model')
    source_path = evidence / (args.source+'.json')
    history_path = evidence / (args.history+'.json')
    source, history = checked(source_path), checked(history_path)
    gates = [evidence/(c+'-constraint-audits-r3-execution.json')
             for c in [args.source, args.history]]
    for path, case in zip(gates, [args.source, args.history]):
        audit = checked(path)
        assert audit['passed'] and audit['case'] == case
    recovery = evidence/'KGD-time-sequence-native-recovery-r2.json'
    assert checked(recovery)['passed']
    assert source['exit_code'] == history['exit_code'] == 0
    assert source['all_ranks_library_verified'] and history['all_ranks_library_verified']
    assert source['library_sha256'] == history['library_sha256']
    p, q = dict(source['parameters']), history['parameters']
    assert p['core_half_width'] == 40 and q['core_half_width'] == 120
    for key in ['G', 'K', 'K_s', 'Gc', 'ell_s', 'reference_solid_fraction',
                'beta_s', 'spacing', 'radius', 'opening_scale', 'time_scale']:
        assert p[key] == q[key], key
    assert p['beta_s'] == 0 and p['stage'] == 'coupled_loading'
    fields = Path('build/reference-model/wilson-landis')/(args.history+'.e')
    with Dataset(fields) as data:
        times = np.asarray(data['time_whole'][:], float)
    assert times[0] == 0 and np.isfinite(times).all() and np.all(np.diff(times) > 0)
    assert 0 < args.steps < len(times)
    original = Path(source['command'][source['command'].index('-i')+1])
    before = original.read_text()
    stepper = re.search(r'^  \[TimeStepper\]\n.*?^  \[\]', before, re.M | re.S)
    assert stepper and 'type = ConstantDT' in stepper[0]
    replacement = ("  [TimeStepper]\n    type = TimeSequenceStepper\n"
                   "    time_sequence = '"+' '.join(repr(t) for t in times.tolist())+
                   "'\n    use_last_t_for_end_time = true\n  []")
    text = before[:stepper.start()] + replacement + before[stepper.end():]
    text, n = re.subn(r'^  end_time = .*$', '  end_time = '+repr(float(times[-1]))+
                     '\n  num_steps = '+str(args.steps), text, flags=re.M)
    assert n == 1
    text, n = re.subn(r'^  dtmax = .*$', '  dtmax = '+repr(float(np.max(np.diff(times)))),
                     text, flags=re.M)
    assert n == 1
    # The full physical residual and all other execution settings are retained.
    def physical(deck):
        return re.sub(r'^\[Executioner\]\n.*?^\[Outputs\]', '[Outputs]', deck,
                      flags=re.M | re.S)
    assert physical(before) == physical(text)
    runtime = Path('.agent-runtime/reference-model/wilson-landis')/args.name
    runtime.mkdir(exist_ok=False)
    deck = runtime/'flow.i'
    deck.write_text(text)
    p.update(name=args.name, end=float(times[args.steps]), mpi_ranks=1,
             prescribed_time_sequence=times.tolist(), expected_accepted_steps=args.steps,
             executioner_end_time=float(times[-1]), execution_wall_limit_seconds=14400)
    metadata = measured_metadata(p, Path('build/reference-model/wilson-landis')/
                                 (p['prepared_case']+'.e'))
    assert all(p[k] == v for k, v in metadata['parameters'].items())
    paths = [Path(__file__), *dependencies(), source_path, history_path, *gates,
             recovery, original, fields, deck]
    record = dict(scope=__doc__, input_only_verified=True, application_executed=False,
                  source_execution=args.source, history_source=args.history, parameters=p,
                  measured_mesh_metadata=metadata, deck=str(deck),
                  physical_rows_unchanged=True, own_prepared_state_retained=True,
                  exact_time_history_required=True, full_KGD_agreement_verified=False,
                  bindings={str(path):sha(path) for path in paths})
    output = evidence/(args.name+'-input.json')
    assert not output.exists()
    output.write_text(json.dumps(record, indent=2)+'\n')
    print(output)


if __name__ == '__main__':
    main()
