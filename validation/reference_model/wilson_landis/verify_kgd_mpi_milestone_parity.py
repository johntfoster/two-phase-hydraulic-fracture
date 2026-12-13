"""Compare audited serial/MPI KGD fields after exact geometric reindexing.

The application library and accepted times must be identical. Allow only the
explicitly qualified absolute stopping-tolerance difference in input;
all other input bytes and all numerical field gates remain unchanged. Match original mesh
coordinates and element node sets, without interpolating solution values.
Keep the normal-flux multiplier and both EG pressure components.
"""
from pathlib import Path
import argparse
import hashlib
import json
import re

import numpy as np
from verify_unused_gradient_coupled_parity import read


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def checked(path):
    row = json.loads(path.read_text())
    for name, digest in row.get('bindings', {}).items():
        assert sha(name) == digest, name
    return row


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('serial')
    p.add_argument('parallel')
    p.add_argument('--serial-audits', required=True)
    p.add_argument('--parallel-audits', required=True)
    p.add_argument('--name', required=True)
    a = p.parse_args()
    evidence = Path('validation/evidence/reference-model')
    paths, runs, fields = [Path(__file__), Path(__file__).with_name('verify_kgd_mpi_parity.py'), Path(__file__).with_name('verify_unused_gradient_coupled_parity.py')], [], []
    for case, summary in [(a.serial, a.serial_audits), (a.parallel, a.parallel_audits)]:
        receipt = evidence/(case+'.json')
        run = checked(receipt)
        assert run['exit_code'] == 0 and run['all_ranks_library_verified']
        audit_path = evidence/(summary+'.json')
        audit = checked(audit_path)
        assert audit['passed'] and audit['case'] == case and audit['original_physical_gates_unchanged']
        assert {row['label'] for row in audit['stages']} == {
            'common-damage', 'damage-history', 'mass', 'admissibility', 'work', 'matrix-storage'}
        for row in audit['stages']:
            gate = Path(row['receipt'])
            assert row['exit_code'] == 0 and checked(gate)['passed']
            paths.append(gate)
        values, exodus = read(case)
        runs.append(run)
        fields.append(values)
        paths += [receipt, audit_path, exodus]
    assert runs[0]['parameters']['mpi_ranks'] == 1 and runs[1]['parameters']['mpi_ranks'] > 1
    input_dispositions=[];normalized=[]
    for run in runs:
        deck=Path(run['command'][run['command'].index('-i')+1]);assert sha(deck)==run['input_sha256']
        text=deck.read_text();rows=re.findall(r'^  timestep_tolerance = (.+)$',text,re.M)
        assert len(rows)<=1 and (not rows or float(rows[0])==1e-10)
        input_dispositions.append(dict(deck=str(deck),explicit_endpoint_tolerance=None if not rows else float(rows[0])))
        normalized.append(re.sub(r'^  timestep_tolerance = .+\n','',text,flags=re.M));paths.append(deck)
    assert normalized[0]==normalized[1], 'All input bytes except the qualified stopping tolerance must match.'
    assert runs[0]['library_sha256'] == runs[1]['library_sha256']
    left, right = fields
    np.testing.assert_array_equal(left['time'], right['time'])
    lookup = {tuple(point): i for i, point in enumerate(right['points'])}
    assert len(lookup) == len(right['points']) == len(left['points'])
    nodes = np.array([lookup[tuple(point)] for point in left['points']])
    np.testing.assert_array_equal(left['points'], right['points'][nodes])
    right_to_left = np.empty(len(nodes), dtype=int)
    right_to_left[nodes] = np.arange(len(nodes))
    assert set(left['conn']) == set(right['conn'])
    elements = {}
    for block, conn in left['conn'].items():
        mapped = right_to_left[right['conn'][block]-1]+1
        lookup = {tuple(sorted(row)): i for i, row in enumerate(mapped)}
        assert len(lookup) == len(mapped) == len(conn)
        elements[block.removeprefix('connect')] = np.array([lookup[tuple(sorted(row))] for row in conn])
    assert set(left['masks']) == set(right['masks'])
    for name, mask in left['masks'].items():
        match = re.fullmatch(r'vals_elem_var\d+eb(\d+)', name)
        ordering = elements[match[1]] if match else nodes
        np.testing.assert_array_equal(mask, right['masks'][name][:, ordering])
    metrics = {}
    for kind in ['nodal', 'cell', 'glob']:
        assert set(left[kind]) == set(right[kind])
        for name, value in left[kind].items():
            if kind == 'glob' and name in ['nonlinear_iterations', 'linear_iterations']:
                continue
            other = right[kind][name]
            if kind == 'nodal':
                other = other[:, nodes]
            elif kind == 'cell':
                other = other[:, elements[name.rsplit('@eb', 1)[1]]]
            assert np.isfinite(value).all() and np.isfinite(other).all()
            error = float(np.max(abs(value-other)))
            scale = float(np.max(abs(value)))
            metrics[kind+'/'+name] = dict(maximum_absolute_difference=error,
                relative_maximum_difference=None if scale == 0 else error/scale,
                passed=error <= 1e-13+1e-6*scale)
    # Check the primary physical fields relatively, so the absolute allowance
    # for nearly zero auxiliary values cannot hide a small flux discrepancy.
    primary = {}
    for label, names in [('displacement_increment', ['ux', 'uy']),
                         ('relative_volume_flux', ['qx', 'qy'])]:
        value = np.stack([left['nodal'][name] for name in names], axis=-1)
        other = np.stack([right['nodal'][name][:, nodes] for name in names], axis=-1)
        if label == 'displacement_increment':
            value = value-value[0]
            other = other-other[0]
        error = float(np.max(np.linalg.norm(value-other, axis=-1)))
        scale = float(np.max(np.linalg.norm(value, axis=-1)))
        primary[label] = dict(maximum_absolute_difference=error,
            relative_maximum_difference=None if scale == 0 else error/scale,
            passed=error == 0 if scale == 0 else error/scale <= 1e-6)
    corners = left['conn']['connect1'][:, :4]-1
    value = left['nodal']['pw'][:, corners].mean(axis=-1)+left['cell']['pressure_cell@eb1']
    aligned_pressure = right['nodal']['pw'][:, nodes]
    other = aligned_pressure[:, corners].mean(axis=-1)+right['cell']['pressure_cell@eb1'][:, elements['1']]
    error = float(np.max(abs(value-other)))
    scale = float(np.max(abs(value)))
    primary['total_pressure_at_reference_element_centers'] = dict(
        maximum_absolute_difference=error,
        relative_maximum_difference=None if scale == 0 else error/scale,
        passed=error == 0 if scale == 0 else error/scale <= 1e-6)
    placement = Path('.agent-runtime/reference-model/wilson-landis')/a.parallel/'rank-placements.json'
    assert checked(placement)['all_requested_cores_observed']
    paths.append(placement)
    output = evidence/(a.name+'.json')
    assert not output.exists()
    result = dict(scope=__doc__, passed=all(row['passed'] for row in [*metrics.values(), *primary.values()]),
        metrics=metrics, primary_relative_field_checks=primary,
        input_dispositions=input_dispositions,only_allowed_input_difference='absolute stopping tolerance; exact accepted times required',
        primary_field_absolute_floor=0., original_physical_audits_passed_on_both=True,
        node_and_element_mapping_exact=True, solution_values_interpolated=False,
        numerical_relative_target=1e-6, absolute_floor=1e-13,
        propagation_or_opening_resolution_verified=False,
        bindings={str(path):sha(path) for path in paths})
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(output, result['passed'], flush=True)
    assert result['passed']


if __name__ == '__main__':
    main()
