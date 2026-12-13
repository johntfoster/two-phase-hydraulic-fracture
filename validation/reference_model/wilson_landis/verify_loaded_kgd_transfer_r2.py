"""Check a zero-advance, same-mesh transfer of a loaded KGD solution.

Check physical degrees of freedom, phase inventory and exterior modes against
the audited source. A SolutionIC transfer is evaluated at field locations;
it is not a native checkpoint replay. This check establishes no new trajectory. Failure-initial-only mode retains
the unsuccessful execution status and checks only its one saved initial frame.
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
    result = json.loads(path.read_text())
    for source, digest in result.get('bindings', {}).items():
        assert sha(source) == digest, source
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case')
    parser.add_argument('--name', required=True)
    parser.add_argument('--allow-advanced-history', action='store_true')
    parser.add_argument('--failed-initial-only', action='store_true')
    args = parser.parse_args()
    evidence = Path('validation/evidence/reference-model')
    output = evidence/(args.name+'.json')
    assert not output.exists()
    receipt_path = evidence/(args.case+'.json')
    run = checked(receipt_path)
    assert run['all_ranks_library_verified'] and run['library_unchanged']
    if args.failed_initial_only:
        assert run['exit_code'] != 0 and not args.allow_advanced_history
    else:
        assert run['exit_code'] == 0
    assert run['parameters']['loaded_solution_transfer']
    source = run['parameters']['restart_from']
    source_receipt = evidence/(source+'.json')
    old = checked(source_receipt)
    left, lf = read(source)
    right, rf = read(args.case)
    assert right['time'][0] == left['time'][-1]
    assert len(right['time']) == 1 or args.allow_advanced_history
    log = Path(run['command'][run['command'].index('-i')+1]).parent/(args.case+'.log')
    if args.failed_initial_only:
        assert len(right['time']) == 1
        assert 'System mechanics: Solve Did NOT Converge!' in log.read_text()
    if not args.allow_advanced_history and not args.failed_initial_only:
        assert not re.search(r'^Time Step [1-9]\d*', log.read_text(), re.M)
    lookup = {tuple(point): i for i, point in enumerate(right['points'])}
    nodes = np.array([lookup[tuple(point)] for point in left['points']])
    assert len(lookup) == len(nodes) == len(right['points'])
    np.testing.assert_array_equal(left['points'], right['points'][nodes])
    vertex = np.unique(left['conn']['connect1'][:, :4]-1)
    eta = old['parameters']['opening_scale']
    metrics = {}

    def measure(name, a, b, scale):
        error = float(np.max(abs(a-b)))
        metrics[name] = dict(maximum_absolute_difference=error,
            normalization=scale, normalized_maximum_difference=error/scale,
            gate=2e-11, passed=error/scale < 2e-11)

    for name in ['ux', 'uy', 'qx', 'qy', 'd', 'pw']:
        select = vertex if name in ['d', 'pw'] else np.arange(len(nodes))
        scale = eta**4 if name in ['qx', 'qy'] else 1. if name == 'd' else eta
        measure(name, left['nodal'][name][-1, select],
            right['nodal'][name][0, nodes[select]], scale)
    for block in [1, 2]:
        lc, rc = left['conn']['connect'+str(block)], right['conn']['connect'+str(block)]
        keys = {tuple(sorted(row)): i for i, row in enumerate(rc-1)}
        cells = np.array([keys[tuple(sorted(nodes[row-1]))] for row in lc])
        assert len(keys) == len(lc) == len(rc)
        names = ['pressure_cell', 'water_mass_cell', 'cell_h'] if block == 1 else ['normal_reaction_w']
        for name in names:
            key = name+'@eb'+str(block)
            measure(key, left['cell'][key][-1], right['cell'][key][0, cells],
                1. if name == 'cell_h' else eta)
    scalars = ['pressure_gauge', *['amplitudes_'+str(i)
        for i in range(2*old['parameters']['modes']+1)]]
    for name in scalars:
        measure(name, left['glob'][name][-1], right['glob'][name][0], eta)
    paths = [Path(__file__), Path(__file__).with_name('verify_loaded_kgd_transfer.py'),
        Path(__file__).with_name('verify_unused_gradient_coupled_parity.py'),
        receipt_path, source_receipt, lf, rf, log]
    result = dict(scope=__doc__, case=args.case, source=source,
        execution_exit_code=run['exit_code'], failed_execution_initial_frame_only=args.failed_initial_only,
        passed=all(row['passed'] for row in metrics.values()), metrics=metrics,
        same_reference_mesh_verified=True, physical_degrees_of_freedom_checked=True,
        auxiliary_phase_inventory_checked=True, all_exterior_modes_checked=True,
        zero_new_advances=len(right['time']) == 1, native_checkpoint_replay=False,
        initial_loaded_fields_verified=all(row['passed'] for row in metrics.values()),
        new_physical_trajectory_verified=False, production_promoted=False,
        bindings={str(p): sha(p) for p in paths})
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(output, result['passed'])
    assert result['passed']


if __name__ == '__main__':
    main()
