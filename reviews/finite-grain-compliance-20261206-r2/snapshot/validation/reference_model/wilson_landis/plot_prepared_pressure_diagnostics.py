"""Measure saved pressure-path openings and damage contours without defining onset."""
from pathlib import Path
import argparse
import csv
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from circular_fixed_crack import sha
from rectangular_circular_mesh import quarter_disk
from verify_prepared_pressure_history import fields


def contour(x, damage, level):
    """Locate the first outward crossing using the linear damage trace."""
    crossing = np.flatnonzero((damage[:-1] >= level) & (damage[1:] < level))
    assert len(crossing), (level, damage.tolist())
    i = crossing[0]
    return float(x[i] + (level-damage[i])*(x[i+1]-x[i])/(damage[i+1]-damage[i]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('qualification', type=Path)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    proof = json.loads(args.qualification.read_text())
    assert all(sha(path) == value for path, value in proof['bindings'].items())
    case = proof['case']
    source = Path('validation/evidence/reference-model')/(case+'.json')
    run = json.loads(source.read_text())
    assert run['exit_code'] == 0
    assert all(sha(path) == value for path, value in run['bindings'].items())
    runtime = Path('.agent-runtime/reference-model/wilson-landis')/args.name
    artifact = Path('build/reference-model/wilson-landis')/(args.name+'.pdf')
    receipt = Path('validation/evidence/reference-model')/(args.name+'.json')
    assert not runtime.exists() and not artifact.exists() and not receipt.exists()
    runtime.mkdir(parents=True)
    p = run['parameters']; a, h, radius = p['half_length'], p['spacing'], p['radius']
    mesh = runtime/'disk.msh'
    points, cells, _ = quarter_disk(mesh, a+4., 4., radius, round((a+4)/h), round(4/h), 24)
    assert sha(mesh) == next(value for path, value in run['bindings'].items() if path.endswith('/disk.msh'))
    base = Path('build/reference-model/wilson-landis')/case
    times, nod = fields(base.with_suffix('.e'), points)
    with base.with_suffix('.csv').open() as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == len(times)
    corners = np.unique(cells[:, :4])
    selected = corners[(abs(points[corners, 1]) < 1e-10) &
                       (points[corners, 0] >= a-1e-10) & (points[corners, 0] <= a+4+1e-10)]
    selected = selected[np.argsort(points[selected, 0])]
    x = points[selected, 0]
    levels = [.25, .5, .75]
    records = []
    for index, time in enumerate(times):
        assert abs(float(rows[index]['time'])-time) < 1e-12
        records.append(dict(time=float(time), pressure=float(p['pressure_rate']*max(time-1, 0.)),
            opening_probe=float(rows[index]['opening_probe']), tip_phase=float(rows[index]['tip_phase']),
            contours={str(level): contour(x, nod['d'][index, selected], level) for level in levels}))
    pressure = np.array([row['pressure'] for row in records])
    opening = np.array([row['opening_probe'] for row in records])
    fig, axes = plt.subplots(1, 2, figsize=(10, 5))
    fig.subplots_adjust(left=.09, right=.98, bottom=.28, wspace=.3)
    axes[0].plot(pressure, opening-opening[0], 'o-', ms=3)
    axes[0].set(title='(a) Increment from restart state', ylabel='Change in u_y(0, 2)')
    for level in levels:
        position = np.array([row['contours'][str(level)] for row in records])
        axes[1].plot(pressure, position-position[0], 'o-', ms=3, label=f'd = {level}')
    axes[1].set(title='(b) Damage-contour adjustment', ylabel='Axis contour position - restart position')
    axes[1].legend(fontsize=8)
    for ax in axes:
        ax.set_xlabel('Prescribed pressure'); ax.grid(alpha=.25); ax.ticklabel_format(axis='x', style='sci', scilimits=(0, 0))
    fig.suptitle('Finite-model accepted pressure path')
    fig.text(.5, .045, f'a = {a:g}, h = {h:g}, R = {radius:g}; {len(records)-1} accepted advances in this continuation.\n'
        'Contour positions use the linear damage trace; each level measures a different diffuse-profile location.\n'
        'Small contour changes do not define unstable propagation. No critical pressure or Figure 5 agreement is inferred.',
        ha='center', fontsize=8)
    fig.savefig(artifact); plt.close(fig)
    paths = [args.qualification, source, mesh, base.with_suffix('.e'), base.with_suffix('.csv'), Path(__file__)]
    paths += [Path(__file__).with_name(name) for name in ['circular_fixed_crack.py', 'rectangular_circular_mesh.py', 'verify_prepared_pressure_history.py']]
    receipt.write_text(json.dumps(dict(scope=__doc__, case=case, records=records,
        artifact=str(artifact), artifact_sha256=sha(artifact), source_figure_adoption=False,
        propagation_threshold_established=False, contour_levels=levels,
        bindings={str(path): sha(path) for path in paths}), indent=2)+'\n')
    print(receipt, records[-1], flush=True)


if __name__ == '__main__':
    main()
