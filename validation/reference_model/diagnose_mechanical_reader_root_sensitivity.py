"""Isolate mineral-root tolerance in one saved mechanical-work interval.

Keep the batch geometry and work assembly. Substitute only the scalar
auditor's Brent root for the batch bisection root. This diagnostic does not
alter either reader or establish full-history qualification.
"""
from pathlib import Path
import argparse
import hashlib
import inspect
import json
import types
import os
import numpy as np
import audit_batched_compliant_mechanical as batch
import batched_bracketed_compliant_reference as reference
from model import mineral_volume as scalar_root


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--scalar', required=True)
    parser.add_argument('--batched', required=True)
    parser.add_argument('--state', type=int, required=True)
    parser.add_argument('--name', required=True)
    args = parser.parse_args(); os.sched_setaffinity(0, {6})
    E = Path('validation/evidence/reference-model')
    output = E/(args.name+'.json'); assert not output.exists()
    paths = [E/(n+'.json') for n in [args.scalar, args.batched]]
    scalar, original = [json.loads(p.read_text()) for p in paths]
    sha = lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    for result in [scalar, original]:
        for p, h in result['bindings'].items(): assert sha(p) == h, p
    assert scalar['case'] == original['case']
    assert 1 <= args.state <= len(scalar['records']) == len(original['records'])
    source = inspect.getsource(batch.audit)
    before = 'for k in range(1, len(times)):'
    after = f'for k in [{args.state}]:'
    assert source.count(before) == 1
    selected = source.replace(before, after)
    generated = Path('.agent-runtime')/(args.name+'-selected-audit.py')
    assert not generated.exists(); generated.write_text(selected)
    baseline_namespace = dict(vars(batch))
    exec(compile(selected, str(generated), 'exec'), baseline_namespace)
    baseline = baseline_namespace['audit'](scalar['case'])
    assert baseline['records'][0] == original['records'][args.state-1]
    root_errors = []
    def substituted_root(phi, coefficient, target):
        b, t = np.broadcast_arrays(np.asarray(coefficient, float), np.asarray(target, float))
        actual = np.array([scalar_root(phi, bb, tt) for bb, tt in zip(b.ravel(), t.ravel())]).reshape(b.shape)
        expected = reference.mineral_volume(phi, b, t)
        root_errors.append(float(np.max(abs(actual-expected))))
        return actual
    evaluation_globals = dict(reference.evaluate.__globals__, mineral_volume=substituted_root)
    evaluation = types.FunctionType(reference.evaluate.__code__, evaluation_globals,
                                    argdefs=reference.evaluate.__defaults__)
    namespace = dict(vars(batch), evaluate=evaluation)
    exec(compile(selected, str(generated), 'exec'), namespace)
    changed = namespace['audit'](scalar['case'])
    expected, before_row, after_row = scalar['records'][args.state-1], baseline['records'][0], changed['records'][0]
    scale = max(abs(expected['material_pressure_potential_direction_power']),
        abs(expected['damage_dissipation']+expected['darcy_heating']+expected['intrinsic_shear_heating']),
        abs(expected['pressure_volume_work']+expected['centered_pressure_fraction_face_work']), 1e-20)
    keys = ['material_pressure_potential_direction_power', 'damage_dissipation', 'darcy_heating',
            'intrinsic_shear_heating', 'pressure_volume_work', 'centered_pressure_fraction_face_work',
            'absolute_weak_work_defect']
    differences = {key:dict(scalar=expected[key], baseline=before_row[key], substituted=after_row[key],
        baseline_error=before_row[key]-expected[key], substituted_error=after_row[key]-expected[key]) for key in keys}
    paths += [Path(__file__), generated, Path(batch.__file__), Path(reference.__file__),
              Path(inspect.getfile(scalar_root))]
    result = dict(scope=__doc__, case=scalar['case'], saved_state_index=args.state,
        baseline_record_exactly_reproduced=True, maximum_root_difference=max(root_errors),
        baseline_normalized_weak_work_difference=abs(before_row['absolute_weak_work_defect']-expected['absolute_weak_work_defect'])/scale,
        substituted_normalized_weak_work_difference=abs(after_row['absolute_weak_work_defect']-expected['absolute_weak_work_defect'])/scale,
        differences=differences, baseline_record=before_row, substituted_record=after_row,
        selected_loop_edit=dict(before=before, after=after), only_root_solver_substituted=True,
        full_history_reader_qualification_established=False, physical_acceptance_established=False,
        bindings={str(p):sha(p) for p in paths})
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(output, result['baseline_normalized_weak_work_difference'],
          result['substituted_normalized_weak_work_difference'], flush=True)


if __name__ == '__main__':
    main()
