"""Extract the qualified selected initial state for existing mass-audit rows.

This is a diagnostic file, not a new application run or native checkpoint.
"""
from pathlib import Path
import argparse
import json

import numpy as np
from netCDF4 import Dataset
from verify_kgd_bracket_prefix import checked, sha


def main():
    E = Path('validation/evidence/reference-model')
    B = Path('build/reference-model/wilson-landis')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case')
    args = parser.parse_args()
    case = args.case
    config_path = E / (case + '-input.json')
    config = checked(config_path)
    suite_path = E / (config['source_case'] + '-constraint-audits-r3-execution.json')
    assert checked(suite_path)['passed']
    source = B / (config['source_case'] + '.e')
    selected_case = case + '-selected-initial-state-r1'
    target = B / (selected_case + '.e')
    output = E / (case + '-selected-initial-state-r1.json')
    assert not target.exists() and not output.exists()
    index = config['initial_index']
    with Dataset(source) as a, Dataset(target, 'w', format=a.data_model) as b:
        b.setncatts({key: a.getncattr(key) for key in a.ncattrs()})
        for name, dimension in a.dimensions.items():
            b.createDimension(name, None if dimension.isunlimited() else len(dimension))
        for name, variable in a.variables.items():
            attrs = {key: variable.getncattr(key) for key in variable.ncattrs()}
            fill = attrs.pop('_FillValue', None)
            options = dict(fill_value=fill) if fill is not None else {}
            copied = b.createVariable(name, variable.datatype, variable.dimensions, **options)
            copied.setncatts(attrs)
            if 'time_step' in variable.dimensions:
                assert variable.dimensions[0] == 'time_step'
                copied[0] = variable[index]
            else:
                copied[:] = variable[:]
    records = []
    with Dataset(source) as a, Dataset(target) as b:
        assert set(a.variables) == set(b.variables) and len(b['time_whole']) == 1
        selected_time = float(b['time_whole'][0])
        for name, variable in a.variables.items():
            expected = variable[index] if 'time_step' in variable.dimensions else variable[:]
            actual = b[name][0] if 'time_step' in variable.dimensions else b[name][:]
            exact = (np.array_equal(np.ma.getmaskarray(expected), np.ma.getmaskarray(actual))
                and np.array_equal(np.ma.filled(expected, 0), np.ma.filled(actual, 0)))
            records.append(dict(variable=name, exact=exact))
    assert all(row['exact'] for row in records)
    paths = [Path(__file__), config_path, suite_path, source, target]
    output.write_text(json.dumps(dict(scope=__doc__, passed=True, source_is_qualified=True,
        source_case=config['source_case'], selected_source_index=index,
        selected_state_case=selected_case, selected_time=selected_time,
        all_arrays_and_masks_exact=True, records=records,
        new_application_run=False, native_checkpoint_created=False,
        bindings={str(p): sha(p) for p in paths}), indent=2) + '\n')
    print(output, flush=True)


if __name__ == '__main__':
    main()
