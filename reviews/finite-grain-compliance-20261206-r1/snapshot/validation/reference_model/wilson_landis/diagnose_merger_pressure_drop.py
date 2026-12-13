"""Locate damage changes across the first resolved pressure drop in an audited prefix."""
from pathlib import Path
import hashlib
import json

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from netCDF4 import Dataset, chartostring
import numpy as np


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    root = Path('validation/evidence/reference-model')
    output = Path('build/reference-model/wilson-landis')
    case = 'merger-printed-spectralfix-h2-sigma0-mpi4-t0p85'
    comparison = root/'merger-printed-spectralfix-h2-sigma0-failed-prefix-comparison.json'
    verified = json.loads(comparison.read_text())
    assert all(digest(p) == h for p, h in verified['source_sha256'].items())
    receipt = root/(case+'.json')
    run = json.loads(receipt.read_text())
    assert run['exit_code'] == 1 and run['parameters']['printed_trace']
    rows = run['history']
    times = np.array([float(r['time']) for r in rows])
    pressure = np.array([float(r['pressure_continuous'])+float(r['pressure_enrichment'])
        for r in rows])/run['parameters']['sigma0']
    # A one-percent fall identifies a resolved event rather than a tiny fluctuation.
    candidates = np.flatnonzero(np.diff(pressure) < -.01*np.abs(pressure[:-1]))
    assert len(candidates)
    before = int(candidates[0])
    after = before+1
    while after+1 < len(times) and pressure[after+1] < pressure[after]:
        after += 1
    exodus = output/(case+'.e')
    with Dataset(exodus) as mesh:
        np.testing.assert_allclose(mesh['time_whole'][:], times, rtol=0, atol=1e-12)
        names = list(chartostring(mesh['name_nod_var'][:]))
        conn = np.asarray(mesh['connect1'][:])[:, :4]-1
        coordinates = np.column_stack([mesh['coordx'][:], mesh['coordy'][:]])
        raw = mesh[f'vals_nod_var{names.index("d")+1}'][[before, after]]
        assert not np.any(np.ma.getmaskarray(raw)) and np.all(np.isfinite(raw))
        damage = np.asarray(raw)
    polygons = coordinates[conn]
    widths = polygons.max(axis=1)-polygons.min(axis=1)
    areas = widths.prod(axis=1)
    d = damage[:, conn]
    means = d.mean(axis=-1)
    delta = damage[1]-damage[0]
    vertices = np.unique(conn)
    maximum_node = int(vertices[np.argmax(delta[vertices])])
    mass = np.array([[4, 2, 1, 2], [2, 4, 2, 1], [1, 2, 4, 2], [2, 1, 2, 4]])/36
    squared = np.einsum('fei,ij,fej,e->f', d, mass, d, areas)
    changes = (means[1]-means[0])*areas
    centers = polygons.mean(axis=1)
    band = run['parameters']['spacing']/2
    horizontal_distance = np.hypot(np.maximum(centers[:, 0]-10, 0),
        np.maximum(centers[:, 1]-band, 0))
    vertical_distance = np.hypot(np.maximum(abs(centers[:, 0]-40)-band, 0),
        np.maximum(centers[:, 1]-10, 0))
    nearer_horizontal = horizontal_distance <= vertical_distance
    source = Path('references/data/wilson-landis-published-curves/fig9-merger.csv')
    published = np.genfromtxt(source, names=True, delimiter=',')
    slopes = np.diff(published['pressure_over_sigma0'])
    first_source_peak = int(np.flatnonzero((slopes[:-1] > 0)&(slopes[1:] < 0))[0]+1)
    source_volume = float(published['volume'][first_source_peak])
    source_pressure = float(published['pressure_over_sigma0'][first_source_peak])

    fig, axes = plt.subplots(1, 3, figsize=(12, 4.8), layout='constrained')
    fields = [means[0], means[1], means[1]-means[0]]
    delta_limit = float(np.max(abs(fields[2])))
    for i, (ax, field) in enumerate(zip(axes, fields)):
        collection = PolyCollection(polygons, array=field,
            cmap='magma' if i < 2 else 'coolwarm', edgecolors='none')
        collection.set_clim((0, 1) if i < 2 else (-delta_limit, delta_limit))
        ax.add_collection(collection)
        ax.set(xlim=(0, 50), ylim=(0, 20), xlabel=r'$X_1/\ell_0$', ylabel=r'$X_2/\ell_0$')
        ax.set_aspect('equal')
        fig.colorbar(collection, ax=ax, shrink=.65,
            label='Cell-mean damage' if i < 2 else 'Change in cell-mean damage')
    axes[0].set_title(f'(a) Before drop: V={times[before]:.6f}')
    axes[1].set_title(f'(b) After drop: V={times[after]:.6f}')
    axes[2].set_title('(c) Damage change across drop')
    fig.suptitle('Figure 8 diagnostic: damage across the coarse Figure 9 pressure drop')
    fig.supxlabel('Exact saved states, reference-coordinate cell means, h=2; source h=0.5. Sole finite solid law and printed-stress flow benchmark.\n'
        'The event is the first step with a pressure fall exceeding 1%, followed through consecutive falling steps.\n'
        'These fields belong to an audited prefix of a failed continuation. Damage measures below are diagnostics, not fracture energy or proof of merger.', fontsize=7)
    artifact = output/'figure-08-pressure-drop-damage-labeled.pdf'
    evidence = root/'figure-08-pressure-drop-damage-labeled.json'
    assert not artifact.exists() and not evidence.exists()
    fig.savefig(artifact)
    plt.close(fig)
    paths = [comparison, receipt, exodus, source, Path(__file__)]
    result = dict(scope='Spatial damage diagnostic across an accepted pressure-drop event; '
        'not a completed merger or identification of the source event mechanism', case=case,
        event_rule='First accepted step with pressure fall >1% of preceding pressure; '
            'extend to end of consecutive falling steps',
        before=dict(frame=before, volume=float(times[before]), pressure_over_sigma0=float(pressure[before])),
        after=dict(frame=after, volume=float(times[after]), pressure_over_sigma0=float(pressure[after])),
        relative_pressure_drop=float(pressure[after]/pressure[before]-1),
        maximum_vertex_damage_change=float(delta[maximum_node]),
        maximum_change_position=coordinates[maximum_node].tolist(),
        minimum_vertex_damage_change=float(delta[vertices].min()),
        reference_integral_damage_change=float(changes.sum()),
        reference_integral_damage_squared_change=float(np.diff(squared)[0]),
        damage_change_nearer_injected_seed=float(changes[nearer_horizontal].sum()),
        damage_change_nearer_natural_seed=float(changes[~nearer_horizontal].sum()),
        mask_definition='Reference-cell centroid distance to the two prescribed initial seed rectangles; '
            'not a moving crack or phase-volume partition',
        connection_damage=[float(rows[i]['connection_damage']) for i in [before, after]],
        first_digitized_source_pressure_maximum=dict(volume=source_volume, pressure_over_sigma0=source_pressure),
        pressure_turning_point_relative_volume_difference=float(times[before]/source_volume-1),
        pressure_turning_point_relative_pressure_difference=float(pressure[before]/source_pressure-1),
        event_correspondence_to_source='unproved; turning-point differences are descriptive only',
        artifact=str(artifact), artifact_sha256=digest(artifact),
        source_sha256={str(p): digest(p) for p in paths})
    evidence.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps({k: v for k, v in result.items() if k not in ['source_sha256']}, indent=2))


if __name__ == '__main__':
    main()
