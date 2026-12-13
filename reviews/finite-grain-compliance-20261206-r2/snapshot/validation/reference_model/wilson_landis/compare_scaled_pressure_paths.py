"""Compare three verified finite-model pressure prefixes at fixed mesh and normalized load."""
from pathlib import Path
import argparse
import csv
import json
import re
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from circular_fixed_crack import data, sha
from rectangular_circular_mesh import quarter_disk
from verify_prepared_pressure_history import fields


def main():
    parser = argparse.ArgumentParser(description=__doc__); parser.add_argument('--name', required=True)
    args = parser.parse_args(); root = Path('validation/evidence/reference-model')
    out = root/(args.name+'.json'); artifact = Path('build/reference-model/wilson-landis')/(args.name+'.pdf')
    runtime = Path('.agent-runtime/reference-model/wilson-landis')/args.name
    assert not out.exists() and not artifact.exists() and not runtime.exists(); runtime.mkdir(parents=True)
    mesh = runtime/'disk.msh'; points, cells, _ = quarter_disk(mesh, 9., 4., 30., 18, 8, 24)
    paths = [mesh]; cases = {}; library = None
    for eta, marker in [(1., ''), (.5, '-eta0p5'), (.25, '-eta0p25')]:
        case = f'circular-prepared-pressure-a5-h0p5-R30-m4{marker}-smoke-r1'
        source = root/(case+'.json'); run = json.loads(source.read_text())
        assert run['exit_code'] == 0 and all(sha(p) == h for p, h in run['bindings'].items())
        p = run['parameters']; assert p.get('opening_scale', 1.) == eta
        assert (p['half_length'], p['spacing'], p['radius'], p['modes'], p['end']) == (5., .5, 30., 4, 1.02)
        assert abs(p['pressure_rate']/eta-.0004) < 1e-18
        if library is None:
            library = run['library_sha256']
        assert run['library_sha256'] == library
        assert sha(mesh) == next(h for p, h in run['bindings'].items() if p.endswith('/disk.msh'))
        deck = Path('.agent-runtime/reference-model/wilson-landis')/case/'solid.i'
        assert sha(deck) == run['bindings'][str(deck)]
        values = np.array([float(v) for v in re.findall(r"(?m)^    toughness = '([^']*)'$", deck.read_text())[0].split()])
        np.testing.assert_allclose(values, data().Gc*eta**2, rtol=2e-16, atol=0)
        for kind in ['history', 'work', 'phase', 'power']:
            name = ('circular-completed-pressure-prefix-api-control' if eta == 1 else case.removesuffix('-r1'))+'-'+kind+'-r1'
            audit = root/(name+'.json'); result = json.loads(audit.read_text())
            assert result['passed'] and result['case'] == case
            assert all(sha(p) == h for p, h in result['bindings'].items())
            assert result['execution']['execution_exit_code'] == 0 and result['execution']['requested_time_reached']
            paths.append(audit)
        base = Path('build/reference-model/wilson-landis')/case
        times, nod = fields(base.with_suffix('.e'), points)
        with base.with_suffix('.csv').open() as stream:
            rows = list(csv.DictReader(stream))
        assert len(times) == len(rows) == 3
        u = np.stack([nod['ux'], nod['uy']], axis=-1)/eta
        opening = np.array([float(row['opening_probe']) for row in rows])/eta
        probe = int(np.argmin(np.linalg.norm(points-[0., 2.], axis=1)))
        assert np.linalg.norm(points[probe]-[0., 2.]) < 1e-12
        np.testing.assert_allclose(opening, u[:, probe, 1], rtol=0, atol=2e-14)
        cases[eta] = dict(case=case, times=times, pressure=nod['pw']/eta, u=u,
                          increment=u-u[0], damage=nod['d'], opening=opening)
        paths += [source, deck, base.with_suffix('.e'), base.with_suffix('.csv')]
    for eta, result in cases.items():
        np.testing.assert_allclose(result['times'], cases[1.]['times'], rtol=0, atol=1e-12)
        np.testing.assert_allclose(result['pressure'], cases[1.]['pressure'], rtol=0, atol=2e-14)
    records = []
    for coarse, fine in [(1., .5), (.5, .25)]:
        first, second = cases[coarse], cases[fine]
        records.append(dict(coarser_eta=coarse, finer_eta=fine,
            final_normalized_displacement_difference=float(np.max(np.linalg.norm(first['u'][-1]-second['u'][-1], axis=-1))),
            final_normalized_increment_difference=float(np.max(np.linalg.norm(first['increment'][-1]-second['increment'][-1], axis=-1))),
            final_damage_difference=float(np.max(abs(first['damage'][-1]-second['damage'][-1])))))
    ratios = {key: records[1][key]/records[0][key] if records[0][key] else None
              for key in records[0] if key.startswith('final_')}
    fig, axes = plt.subplots(1, 3, figsize=(12.5, 5.1)); fig.subplots_adjust(left=.07, right=.99, bottom=.29, wspace=.35)
    vertices = np.unique(cells[:, :4])
    selected = vertices[(abs(points[vertices, 1]) < 1e-10) & (points[vertices, 0] >= 5.) & (points[vertices, 0] <= 9.)]
    selected = selected[np.argsort(points[selected, 0])]
    for eta, result in cases.items():
        pressure = result['pressure'][:, 0]; label=f'eta = {eta:g}'
        axes[0].plot(pressure, result['opening'], 'o-', ms=4, label=label)
        difference = (result['opening']-result['opening'][0])-(cases[.25]['opening']-cases[.25]['opening'][0])
        axes[1].plot(pressure, difference, 'o-', ms=4, label=label)
        axes[2].plot(points[selected, 0]-5., result['damage'][-1, selected]-cases[.25]['damage'][-1, selected], 'o-', ms=3, label=label)
    axes[0].set(title='(a) Normalized opening', xlabel='Pressure / eta', ylabel='u_y(0, 2) / eta')
    axes[1].set(title='(b) Increment differences', xlabel='Pressure / eta', ylabel='Normalized opening increment - eta = 0.25 value')
    axes[2].set(title='(c) Damage-profile differences', xlabel='Distance from prescribed tip, x - a', ylabel='Damage - eta = 0.25 value')
    for ax in axes:
        ax.grid(alpha=.25); ax.legend(fontsize=8); ax.ticklabel_format(axis='y', style='sci', scilimits=(0, 0))
    for ax in axes[:2]: ax.ticklabel_format(axis='x', style='sci', scilimits=(0, 0))
    fig.suptitle('Controlled small-opening prefixes of the same finite material')
    fig.text(.5, .035, 'Same a = 5, h = 0.5, R = 30 and four exterior modes; each scale has independently equilibrated initial data.\n'
        'Pressure scales with eta and toughness with eta squared. All three prefixes pass history, phase and work audits.\n'
        'Differences use the finest finite scale as a reference; it is not an exact small-strain solution.\n'
        'These short prefixes establish neither spatial convergence nor a propagation pressure.', ha='center', fontsize=8)
    fig.savefig(artifact); plt.close(fig)
    paths += [Path(__file__), Path(__file__).with_name('verify_prepared_pressure_history.py'),
              Path(__file__).with_name('rectangular_circular_mesh.py'), Path(__file__).with_name('circular_fixed_crack.py')]
    out.write_text(json.dumps(dict(scope=__doc__, adjacent_scale_differences=records, finer_to_coarser_difference_ratios=ratios,
        library_sha256=library, artifact=str(artifact), artifact_sha256=sha(artifact),
        source_figure_adoption=False, propagation_limit_established=False,
        bindings={str(path): sha(path) for path in paths}), indent=2)+'\n')
    print(out, records, ratios, flush=True)


if __name__ == '__main__':
    main()
