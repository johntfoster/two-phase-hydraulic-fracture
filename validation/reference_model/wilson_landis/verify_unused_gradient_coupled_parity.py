"""Compare audited matched-flow trajectories with unused gradients enabled/off.

Keep the original finite material, printed shear, viscosity correction,
boundary conditions and numerical gates. This small coupled control does
not verify source figures, native cross-library reuse or physical openings.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import numpy as np
from netCDF4 import Dataset, chartostring


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(case):
    path = Path('build/reference-model/wilson-landis')/(case+'.e')
    with Dataset(path) as f:
        nn, en, gn = [list(chartostring(f[k][:])) if k in f.variables else [] for k in
                      ['name_nod_var', 'name_elem_var', 'name_glo_var']]
        # Include the lower-dimensional normal-flux multiplier, not only
        # the bulk element block. Inactive entries are compared by mask.
        nodal = {n:f'vals_nod_var{i+1}' for i,n in enumerate(nn)}
        cell = {}
        for key in f.variables:
            match = re.fullmatch(r'vals_elem_var(\d+)eb(\d+)', key)
            if match:
                cell[en[int(match[1])-1]+'@eb'+match[2]] = key
        masks = {key:np.ma.getmaskarray(f[key][:]) for key in [*nodal.values(), *cell.values()]}
        result = dict(time=np.asarray(f['time_whole'][:]),
            conn={key:np.asarray(f[key][:]) for key in f.variables if re.fullmatch(r'connect\d+', key)},
            points=np.column_stack([f['coordx'][:], f['coordy'][:]]),
            nodal={n:np.asarray(np.ma.filled(f[key][:], 0)) for n,key in nodal.items()},
            cell={n:np.asarray(np.ma.filled(f[key][:], 0)) for n,key in cell.items()}, masks=masks,
            glob=dict(zip(gn, np.asarray(f['vals_glo_var'][:]).T)))
    return result, path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name', required=True)
    parser.add_argument('--default', default='WL-unused-gradient-default-r1')
    parser.add_argument('--disabled', default='WL-unused-gradient-disabled-r1')
    parser.add_argument('--audit-suffix', default='audit-pipeline-r2')
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    output = E/(args.name+'.json')
    assert not output.exists()
    paths, records = [], []
    libraries = set()
    for case in [args.default, args.disabled]:
        pipeline_path = E/(case+'-'+args.audit_suffix+'.json')
        pipeline = json.loads(pipeline_path.read_text())
        assert pipeline['case'] == case and pipeline['passed']
        paths.append(pipeline_path)
        for stage in pipeline['stages']:
            path = Path(stage['receipt'])
            record = json.loads(path.read_text())
            assert record['case'] == case and record['passed']
            paths.append(path)
    for suffix in ['-prepare', '']:
        runs, fieldsets = [], []
        for case, choice in [(args.default, 'default'), (args.disabled, 'disabled')]:
            receipt = E/(case+suffix+'.json')
            run = json.loads(receipt.read_text())
            assert run['exit_code'] == 0 and run['all_ranks_library_verified']
            assert run['parameters']['fraction_gradient_evaluation'] == choice
            assert run['parameters']['beta_s'] == 0
            libraries.add(run['library_sha256'])
            paths.append(receipt)
            runs.append(run)
            fields, path = read(case+suffix)
            fieldsets.append(fields)
            paths.append(path)
        for key in ['time', 'points']:
            np.testing.assert_array_equal(fieldsets[0][key], fieldsets[1][key])
        for kind in ['conn', 'masks']:
            assert set(fieldsets[0][kind]) == set(fieldsets[1][kind])
            for key in fieldsets[0][kind]:
                np.testing.assert_array_equal(fieldsets[0][kind][key], fieldsets[1][kind][key])
        errors = {}
        for kind in ['nodal', 'cell', 'glob']:
            a,b = [f[kind] for f in fieldsets]
            assert set(a) == set(b), kind
            for key in a:
                if kind == 'glob' and key in ['nonlinear_iterations', 'linear_iterations']:
                    continue
                errors[kind+'/'+key] = float(np.max(abs(a[key]-b[key])))
        deck_name = 'prepare.i' if suffix else 'flow.i'
        texts = []
        for case, choice in [(args.default, 'default'), (args.disabled, 'disabled')]:
            deck = Path('.agent-runtime/reference-model/wilson-landis')/case/deck_name
            text = deck.read_text()
            count = text.count('    compute_fraction_gradients = false\n')
            assert count == (1 if choice == 'disabled' else 0)
            text = text.replace('    compute_fraction_gradients = false\n', '')
            gradient = '    fraction_gradient_property = fracture_water_fraction_gradient\n'
            assert text.count(gradient) == (1 if not suffix and choice == 'default' else 0)
            text = text.replace(gradient, '')
            texts.append(text.replace(case, 'CONTROL'))
            paths.append(deck)
        assert texts[0] == texts[1], 'Only unused-property calculation controls may differ.'
        records.append(dict(stage='preparation' if suffix else 'loading', errors=errors,
            maximum_absolute_field_difference=max(errors.values()),
            nonlinear_iterations={label:f['glob'].get('nonlinear_iterations', np.array([])).tolist()
                                  for label,f in zip(['default', 'disabled'],fieldsets)},
            linear_iterations={label:f['glob'].get('linear_iterations', np.array([])).tolist()
                               for label,f in zip(['default', 'disabled'],fieldsets)}))
    assert len(libraries) == 1
    for path in paths:
        if path.suffix == '.json':
            record = json.loads(path.read_text())
            for source, digest in record.get('bindings', {}).items():
                assert sha(source) == digest, source
    paths += [Path(__file__)]
    maximum = max(r['maximum_absolute_field_difference'] for r in records)
    result = dict(passed=maximum < 5e-11, scope=__doc__, records=records,
        maximum_absolute_field_difference=maximum, absolute_field_gate=5e-11,
        library_sha256=next(iter(libraries)), both_trajectories_passed_independent_physics_audits=True,
        input_equality_except_unused_property_controls_verified=True,
        cross_library_native_restart_verified=False, performance_improvement_established=False,
        physical_opening_or_full_source_figure_recovery_verified=False,
        bindings={str(p):sha(p) for p in paths})
    with output.open('x') as stream:
        stream.write(json.dumps(result, indent=2)+'\n')
    print(output, result['passed'], maximum, flush=True)
    assert result['passed'], 'Preserve failed coupled equality evidence.'


if __name__ == '__main__':
    main()
