"""Compare a native preconditioner control with a successful overlapping replay.

Bind both terminal histories, retain the original field tolerance, include
all nodal/element diagnostics and pressure/saturation gauges, and check the
initial state separately from the loaded endpoint. Do not certify propagation.
"""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
from verify_captured_native_replay import fields, compare


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('baseline'); parser.add_argument('control')
    parser.add_argument('--name', required=True); args = parser.parse_args()
    base = Path('validation/evidence/reference-model')
    output = base/(args.name+'.json'); assert not output.exists()
    paths = [base/(n+'.json') for n in [args.baseline, args.control]]
    records = [json.loads(p.read_text()) for p in paths]
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    for record in records:
        assert record['exit_code'] == 0 and record['all_ranks_library_verified']
        assert record['parameters']['captured_native_replay_diagnostic']
        for p, digest in record['bindings'].items(): assert sha(p) == digest, p
    a, b = [r['parameters'] for r in records]
    assert a['native_restart_from'] == b['native_restart_from']
    assert a['native_checkpoint_files_sha256'] == b['native_checkpoint_files_sha256']
    assert records[0]['library_sha256'] == records[1]['library_sha256']
    assert b['preconditioner_only_change'] and b['nonlinear_and_linear_tolerances_unchanged']
    decks = [Path('.agent-runtime/reference-model')/n/'flow.i' for n in [args.baseline, args.control]]
    prefixes = [p.read_text().partition('[Preconditioning]\n')[0] for p in decks]
    assert prefixes[0] == prefixes[1]
    outputs = [Path('build/reference-model')/(n+'.e') for n in [args.baseline, args.control]]
    errors = {label: compare(fields(outputs[0], index), fields(outputs[1], index))
              for label, index in [('initial', 0), ('loaded_endpoint', -1)]}
    maximum = max(v for row in errors.values() for v in row.values())
    assert maximum < 5e-11, (maximum, errors)
    original = fields(outputs[0], -1); perturbed = {k: np.array(v, copy=True) for k, v in original.items()}
    key = next(k for k in perturbed if k.startswith('vals_nod_var'))
    perturbed[key].flat[0] += 1e-5
    assert max(compare(original, perturbed).values()) > 5e-11
    paths += outputs+decks+[Path(__file__), Path(__file__).with_name('verify_captured_native_replay.py'),
                           Path(__file__).with_name('verify_live_native_initial_fields.py')]
    result = dict(passed=True, baseline=args.baseline, case=args.control, scope=__doc__,
        absolute_gate=5e-11, maximum_absolute_field_difference=maximum, errors=errors,
        initial_fields_exactly_equal=max(errors['initial'].values()) == 0,
        preconditioner_only_change_verified=True, perturbation_negative_control_rejected=True,
        original_parent_failure_reclassified=False, production_restart_qualified=False,
        propagation_verified=False, physical_opening_resolution_verified=False,
        bindings={str(p): sha(p) for p in paths})
    output.write_text(json.dumps(result, indent=2)+'\n'); print(output, maximum, flush=True)


if __name__ == '__main__': main()
