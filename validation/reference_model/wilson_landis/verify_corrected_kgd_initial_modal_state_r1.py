"""Verify the actual corrected MOOSE initialization before replaying its history.

Require identical initial nodal/cell fields and geometry, own-prepared modal
coefficients, and the unchanged exterior projection tolerance. The original
failed history is preserved and is not qualified by this zero-advance test.
"""
from pathlib import Path
import inspect, json, os, re
import numpy as np
import verify_circular_kgd_work as original
from circular_kgd_fields import Fields
from verify_kgd_bracket_prefix import checked, sha


def main():
    os.sched_setaffinity(0, {14})
    E = Path('validation/evidence/reference-model')
    case = 'KGD-coarse-fine-corrected-initial-state-r1'
    execution = E / (case + '.json')
    run = checked(execution)
    assert run['exit_code'] == 0 and run['all_ranks_library_verified'] and run['library_unchanged']
    correction = E / 'KGD-coarse-fine-history-initialization-correction-r1.json'
    proof = checked(correction)
    assert proof['passed'] and proof['only_nine_initial_modal_values_changed']
    f = Fields(case)
    old = Fields('KGD-coarse-fine-history-through0p09002-r1')
    assert f.times.tolist() == [0.]
    for key in ['conn', 'points']:
        np.testing.assert_array_equal(getattr(f, key), getattr(old, key))
    for group in ['nodal', 'cell']:
        for key, values in getattr(f, group).items():
            np.testing.assert_array_equal(values[0], getattr(old, group)[key][0])
    amplitudes = [float(f.global_values['modal_' + str(i)][0]) for i in range(9)]
    np.testing.assert_array_equal(amplitudes, proof['corrected_own_prepared_modal_values'])
    source = inspect.getsource(original.audit)
    prefix = source[source.index('    f=Fields(case);'):source.index("    records=[];components=mass['power_components']")]
    function = ('def boundary(case):\n' + prefix +
                '    return dict(error=modal_error, opening_scale=opening_scale, moments=moments, norms=norms, amplitudes=amplitudes)\n')
    context = dict(original.audit.__globals__)
    exec(compile(function, str(Path(original.__file__).resolve()) + '-boundary-prefix', 'exec'), context)
    measured = context['boundary'](case)
    normalized = measured['error'] / measured['opening_scale']
    assert normalized < 2e-10
    paths = [Path(__file__), execution, correction, Path(original.__file__), f.receipt_path,
             f.exodus, old.receipt_path, old.exodus, Path('validation/reference_model/wilson_landis/circular_kgd_fields.py')]
    result = dict(scope=__doc__, passed=True, case=case, no_physical_time_advance=True,
                  same_application_library_as_failed_replay=run['library_sha256'] == old.receipt['library_sha256'],
                  initial_nodal_cell_fields_and_geometry_exactly_unchanged=True,
                  own_prepared_modal_coefficients_verified=True, only_initial_modal_values_changed=True,
                  measured_normalized_initial_projection_defect=float(normalized),
                  unchanged_normalized_projection_gate=2e-10,
                  corrected_forward_history_verified=False, old_failed_history_promoted=False,
                  bindings={str(p): sha(p) for p in paths})
    assert result['same_application_library_as_failed_replay']
    out = E / (case + '-verification.json')
    assert not out.exists()
    out.write_text(json.dumps(result, indent=2) + '\n')
    print(out, normalized)


if __name__ == '__main__':
    main()
