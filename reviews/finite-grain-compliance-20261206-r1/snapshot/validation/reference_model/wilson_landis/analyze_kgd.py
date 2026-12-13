"""Run-bound Figure 6 transient and spatial pressure diagnostics.

Damage thresholds define reported contour extents, not a fitted crack tip.
The displacement at the upper seed face defines the reported opening probe.
"""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
from netCDF4 import Dataset, chartostring
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

EVIDENCE = Path('validation/evidence/reference-model')
OUTPUT = Path('build/reference-model/wilson-landis')


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fields(name):
    path = OUTPUT/(name+'.e')
    with Dataset(path) as f:
        nodes = list(chartostring(f['name_nod_var'][:]))
        elements = list(chartostring(f['name_elem_var'][:]))
        nodal = {n: np.asarray(f[f'vals_nod_var{i+1}'][:]) for i, n in enumerate(nodes)}
        elemental = {n: np.asarray(f[f'vals_elem_var{i+1}eb1'][:]) for i, n in enumerate(elements)}
        return dict(times=np.asarray(f['time_whole'][:]),
                    xy=np.array([f['coordx'][:], f['coordy'][:]]).T,
                    conn=np.asarray(f['connect1'][:])-1,
                    nodal=nodal, elemental=elemental, exodus_sha256=digest(path))


def trajectory(name):
    path = EVIDENCE/(name+'.json')
    run = json.loads(path.read_text())
    assert run['exit_code'] == 0, 'Use completed trajectories for this comparison'
    state = fields(name)
    continuity = 0.
    hashes = {str(path): digest(path), str(OUTPUT/(name+'.e')): state['exodus_sha256']}
    rows = run['history']
    parent = run['parameters'].get('restart_from')
    if parent:
        oldrows, oldstate, oldhashes, previous = trajectory(parent)
        assert abs(float(oldrows[-1]['time'])-state['times'][0]) < 1e-12
        assert np.array_equal(oldstate['conn'], state['conn'])
        assert np.array_equal(oldstate['xy'], state['xy'])
        for group in ('nodal', 'elemental'):
            assert set(oldstate[group]) == set(state[group])
            for n, values in state[group].items():
                continuity = max(continuity, float(np.max(abs(oldstate[group][n][-1]-values[0]))))
        assert continuity < 1e-10, continuity
        assert run['source_checkpoint_unchanged']
        rows = oldrows+rows[1:]
        hashes.update(oldhashes)
        continuity = max(previous, continuity)
    return rows, state, hashes, continuity


def axis_profile(state, p):
    xy, conn = state['xy'], state['conn']
    nod, elem = state['nodal'], state['elemental']
    cells = np.flatnonzero(np.all(abs(xy[conn[:, :2], 1]) < 1e-10, axis=1))
    cells = cells[np.argsort(xy[conn[cells, 0], 0])]
    records = []
    for e in cells:
        vertices = conn[e, :4]
        x = float(np.mean(xy[vertices[:2], 0]))
        records.append(dict(x=x,
            axis_pressure=float(np.mean(nod['pw'][-1, vertices[:2]])+elem['pressure_cell'][-1, e]),
            cell_mean_pressure=float(np.mean(nod['pw'][-1, vertices])+elem['pressure_cell'][-1, e]),
            axis_damage=float(np.mean(nod['d'][-1, vertices[:2]]))))
    return records


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('name')
    parser.add_argument('--output-name', default='figure-06-viscosity-initial-transient-labeled')
    args = parser.parse_args()
    run = json.loads((EVIDENCE/(args.name+'.json')).read_text())
    p = run['parameters']
    rows, state, hashes, continuity = trajectory(args.name)
    V = np.array([float(r['time'])*p['Q_full_per_unit_height'] for r in rows])
    values = dict(pressure=np.array([float(r['pressure_continuous'])+float(r['pressure_enrichment']) for r in rows])/p['sigma0'],
                  opening=2*np.array([float(r['half_opening']) for r in rows])/p['ell0'])
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.5), layout='constrained')
    comparisons = {}
    for ax, key, label, panel in zip(axes[:2], ('pressure', 'opening'),
                                    ('$p_{in}/\\sigma_0$', '$2u_y(0,b)/\\ell_0$'), 'de'):
        source = Path('references/data/wilson-landis-published-curves')/f'fig6-viscosity-{key}-{p["darcy_exponent"]}.csv'
        points = np.genfromtxt(source, delimiter=',', names=True)
        chosen = (points['volume'] >= V.min()) & (points['volume'] <= V.max())
        delta = np.interp(points['volume'][chosen], V, values[key])-points['value'][chosen]
        comparisons[key] = dict(overlap_samples=int(chosen.sum()),
            maximum_absolute_difference=float(np.max(abs(delta))) if len(delta) else None,
            rms_difference=float(np.sqrt(np.mean(delta**2))) if len(delta) else None,
            maximum_published_half_stroke=float(np.max(points['half_stroke_width'][chosen])) if len(delta) else None)
        hashes[str(source)] = digest(source)
        ax.plot(points['volume'][chosen], points['value'][chosen], color='.4', label='Published phase-field curve')
        ax.plot(V[V > 0], values[key][V > 0], '.-', ms=3, label='Finite model, Q2/EG')
        ax.set(xlabel='$V/\\ell_0^2$', ylabel=label, xlim=(0, V.max()),
               title=f'Figure 6({panel}): initial transient')
    # The source does not specify the same damage threshold: report three
    # explicit contour extents, leaving tip-definition uncertainty visible.
    xy, nod = state['xy'], state['nodal']
    bottom = np.flatnonzero(abs(xy[:, 1]) < 1e-10)
    bottom = bottom[np.argsort(xy[bottom, 0])]
    x, damage = xy[bottom, 0], nod['d'][:, bottom]
    length_history = {}
    for threshold in (.9, .95, .99):
        length = []
        for d in damage:
            hits = np.flatnonzero(d < threshold)
            i = int(hits[0]) if len(hits) else len(x)-1
            length.append(float(x[0] if i == 0 else np.interp(threshold, d[i-1:i+1][::-1], x[i-1:i+1][::-1])))
        length_history[str(threshold)] = length
        axes[2].plot(state['times']*p['Q_full_per_unit_height'], np.array(length)/p['ell0'],
                     label=f'Axis damage contour d={threshold}')
    source = Path('references/data/wilson-landis-published-curves')/f'fig6-viscosity-length-{p["darcy_exponent"]}.csv'
    points = np.genfromtxt(source, delimiter=',', names=True)
    chosen = (points['volume'] >= V.min()) & (points['volume'] <= V.max())
    axes[2].plot(points['volume'][chosen], points['value'][chosen], color='.4', label='Published crack length')
    hashes[str(source)] = digest(source)
    axes[2].set(xlabel='$V/\\ell_0^2$', ylabel='Axis contour extent / $\\ell_0$',
                title='Figure 6(f): recorded contour definitions', xlim=(0, V.max()))
    for ax in axes:
        ax.grid(alpha=.2)
        ax.legend(fontsize=7)
    fig.suptitle('Wilson–Landis Figure 6(d–f): finite-model transient diagnostic')
    fig.supxlabel('Finite clamped square; positive mineral storage; source point pressure includes EG enrichment.\nOpening is a seed-face probe. Axis damage contours are not a calibrated source crack-tip definition. Full figure range remains pending.', fontsize=8)
    artifact = OUTPUT/(args.output_name+'.pdf')
    fig.savefig(artifact)
    plt.close(fig)
    profile = axis_profile(state, p)
    fig, axes = plt.subplots(1, 2, figsize=(10, 4), layout='constrained')
    for ax, limit in zip(axes, (2., 12.)):
        ax.plot([q['x'] for q in profile], [q['axis_pressure']/p['sigma0'] for q in profile], '.-', label='Axis midpoint EG pressure')
        ax.plot([q['x'] for q in profile], [q['cell_mean_pressure']/p['sigma0'] for q in profile], '.-', label='Reference cell-mean EG pressure')
        ax.plot(0, values['pressure'][-1], 'rx', label='Actual inlet EG pressure')
        ax.set(xlim=(0, limit), xlabel='$X/\\ell_0$', ylabel='$p/\\sigma_0$')
        ax.legend(fontsize=7)
        ax.grid(alpha=.2)
    fig.suptitle(f'Pressure variation at V/ell0²={V[-1]:g}; no interior substitution for inlet')
    spatial = OUTPUT/(args.output_name+'-pressure-profile.pdf')
    fig.savefig(spatial)
    plt.close(fig)
    result = dict(scope='Partial initial-transient counterpart and spatial pressure diagnostic; no full Figure 6 agreement claim',
        case=args.name, parameters=p, restart_field_continuity_defect=continuity,
        final_volume=float(V[-1]), comparisons=comparisons,
        final_axis_contour_extents={k:v[-1] for k,v in length_history.items()},
        contour_times=state['times'].tolist(), contour_histories=length_history,
        final_axis_pressure_profile=profile, source_sha256=hashes,
        artifacts={str(q):digest(q) for q in (artifact, spatial)}, driver_sha256=digest(Path(__file__)))
    (EVIDENCE/(args.output_name+'.json')).write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(dict(comparisons=comparisons, restart_field_continuity_defect=continuity,
                          final_axis_contour_extents=result['final_axis_contour_extents']), indent=2))


if __name__ == '__main__':
    main()
