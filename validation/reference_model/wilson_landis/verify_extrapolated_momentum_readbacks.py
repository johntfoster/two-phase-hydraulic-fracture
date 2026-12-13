"""Qualify loaded-field parity and the actual bounded damage predictor.

Compare the reconstructed stress at all volume quadrature points through its
squared difference integral. Check auxiliary damage against the two saved
accepted fields. These are initialization checks, not a split advance.
"""
from pathlib import Path
import argparse
import json
import subprocess
import sys

import numpy as np
from netCDF4 import Dataset, chartostring

from verify_kgd_bracket_prefix import checked, sha
from verify_unused_gradient_coupled_parity import read


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--alias', default='KGD-LW-extrapolated-momentum-alias-readback-r1')
    parser.add_argument('--predictor', default='KGD-LW-extrapolated-momentum-predictor-readback-r1')
    args = parser.parse_args()
    name = 'KGD-LW-extrapolated-momentum-readbacks-r1'
    E = Path('validation/evidence/reference-model')
    output = E / (name + '.json')
    assert not output.exists()
    paths = [Path(__file__)]
    records = []
    for mode, case in [('alias', args.alias), ('predictor', args.predictor)]:
        receipt = E / (case + '.json')
        run = checked(receipt)
        assert run['exit_code'] == 0 and run['all_ranks_library_verified']
        assert run['library_unchanged']
        transfer = E / (case + '-transfer-r1.json')
        if not transfer.exists():
            subprocess.run([sys.executable, str(Path(__file__).with_name('verify_loaded_kgd_transfer.py')),
                case, '--name', case + '-transfer-r1'], check=True)
        assert checked(transfer)['passed']
        actual, field = read(case)
        assert len(actual['time']) == 1
        difference = float(actual['glob']['lw_stress_difference_squared'][0])
        if mode == 'alias':
            assert difference == 0, difference
            records.append(dict(case=case, same_state_all_volume_quadrature_stress_difference_squared=0.,
                                initial_physical_fields_verified=True))
        else:
            source = run['parameters']['restart_from']
            source_field = Path('build/reference-model/wilson-landis') / (source + '.e')
            with Dataset(source_field) as f:
                names = list(chartostring(f['name_nod_var'][:]))
                old_damage = np.asarray(f['vals_nod_var' + str(names.index('d') + 1)][-2:])
                times = np.asarray(f['time_whole'][-2:])
                points = np.column_stack([f['coordx'][:], f['coordy'][:]])
                corners = np.unique(np.asarray(f['connect1'][:, :4], int) - 1)
            lookup = {tuple(point): i for i, point in enumerate(actual['points'])}
            nodes = np.array([lookup[tuple(p)] for p in points[corners]])
            previous, older = old_damage[1, corners], old_damage[0, corners]
            ratio = run['parameters']['dt'] / float(times[1] - times[0])
            raw = previous + ratio * (previous - older)
            expected = np.clip(raw, 0., 1.)
            errors = {}
            for variable, reference in [('lw_damage_previous', previous),
                                        ('lw_damage_older', older),
                                        ('lw_damage_predictor', expected)]:
                values = actual['nodal'][variable][0, nodes]
                errors[variable] = float(np.max(np.abs(values - reference)))
                assert errors[variable] < 2e-11, (variable, errors)
            prediction = actual['nodal']['lw_damage_predictor'][0, nodes]
            assert prediction.min() >= 0 and prediction.max() <= 1
            assert difference > 0, 'The candidate stress must respond to the distinct predictor.'
            records.append(dict(case=case, actual_predictor_field_verified=True,
                maximum_absolute_field_errors=errors, previous_time_step=float(times[1] - times[0]),
                next_to_previous_step_ratio=ratio, raw_predictor_range=[float(raw.min()), float(raw.max())],
                bounded_predictor_range=[float(prediction.min()), float(prediction.max())],
                nodes_requiring_predictor_limiting=int(np.count_nonzero(raw != expected)),
                all_volume_quadrature_stress_difference_squared=difference,
                accepted_damage_modified=False, initial_physical_fields_verified=True))
            paths.append(source_field)
        paths += [receipt, transfer, field]
    result = dict(scope=__doc__, passed=True, records=records,
        full_loaded_split_advance_verified=False, original_equation_defect_verified=False,
        production_adoption=False, bindings={str(p): sha(p) for p in paths})
    output.write_text(json.dumps(result, indent=2) + '\n')
    print(output, flush=True)


if __name__ == '__main__':
    main()
