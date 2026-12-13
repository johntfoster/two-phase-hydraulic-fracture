"""Render the verified small-opening prefixes with labels sized for the manuscript."""
from pathlib import Path
import argparse
import json
import csv
import numpy as np
from netCDF4 import Dataset, chartostring
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from circular_fixed_crack import sha


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name', default='circular-small-opening-three-pressure-prefixes-paper-r3')
    args = parser.parse_args()
    root = Path('validation/evidence/reference-model')
    source = root/'circular-small-opening-three-pressure-prefixes-r1.json'
    verified = json.loads(source.read_text())
    assert all(sha(path) == value for path, value in verified['bindings'].items())
    assert sha(verified['artifact']) == verified['artifact_sha256']
    stem = args.name
    artifact = Path('build/reference-model/wilson-landis')/(stem+'.pdf'); out = root/(stem+'.json')
    assert not artifact.exists() and not out.exists()
    bound = {Path(path).resolve() for path in verified['bindings']}
    cases = {}; paths = [source, Path(__file__)]
    for eta, marker in [(1., ''), (.5, '-eta0p5'), (.25, '-eta0p25')]:
        case = f'circular-prepared-pressure-a5-h0p5-R30-m4{marker}-smoke-r1'
        base = Path('build/reference-model/wilson-landis')/case
        assert all(base.with_suffix(suffix).resolve() in bound for suffix in ['.e', '.csv'])
        with base.with_suffix('.csv').open() as stream:
            rows = list(csv.DictReader(stream))
        times = np.array([float(row['time']) for row in rows])
        opening = np.array([float(row['opening_probe']) for row in rows])/eta
        with Dataset(base.with_suffix('.e')) as field:
            names = list(chartostring(field['name_nod_var'][:]))
            damage = np.asarray(field[f'vals_nod_var{names.index("d")+1}'][-1])
            x, y = np.asarray(field['coordx'][:]), np.asarray(field['coordy'][:])
            vertices = np.unique(np.asarray(field['connect1'][:, :4])-1)
            selected = vertices[(abs(y[vertices]) < 1e-10) & (x[vertices] >= 5.) & (x[vertices] <= 9.)]
            selected = selected[np.argsort(x[selected])]
        cases[eta] = dict(pressure=.0004*(times-1), opening=opening, x=x[selected]-5., damage=damage[selected])
        paths += [base.with_suffix('.e'), base.with_suffix('.csv')]
    plt.rcParams.update({'font.size': 9, 'axes.labelsize': 9, 'axes.titlesize': 10, 'legend.fontsize': 8})
    fig = plt.figure(figsize=(6.5, 5.8)); grid = fig.add_gridspec(2, 2)
    axes = [fig.add_subplot(grid[0, 0]), fig.add_subplot(grid[0, 1]), fig.add_subplot(grid[1, :])]
    fig.subplots_adjust(left=.12, right=.98, bottom=.1, top=.95, wspace=.55, hspace=.6)
    reference = cases[.25]
    for eta, result in cases.items():
        assert np.array_equal(result['x'], reference['x'])
        label = r'$\eta='+{1.: '1', .5: '1/2', .25: '1/4'}[eta]+'$'
        axes[0].plot(result['pressure'], result['opening'], 'o-', ms=3, label=label)
        difference = result['opening']-result['opening'][0]-reference['opening']+reference['opening'][0]
        axes[1].plot(result['pressure'], difference, 'o-', ms=3, label=label)
        axes[2].plot(result['x'], result['damage']-reference['damage'], 'o-', ms=3, label=label)
    axes[0].set(title='(a) Normalized displacement', xlabel=r'$\widehat p=p/\eta$', ylabel=r'$u_y(0,2\ell_0)/\eta$')
    axes[1].set(title='(b) Increment difference', xlabel=r'$\widehat p=p/\eta$', ylabel=r'$\Delta\widehat u_y-\Delta\widehat u_{y,1/4}$')
    axes[2].set(title='(c) Damage-profile difference', xlabel=r'$(x-a)/\ell_0$', ylabel=r'$\alpha-\alpha_{1/4}$')
    for axis in axes:
        axis.grid(alpha=.25); axis.legend(); axis.ticklabel_format(axis='y', style='sci', scilimits=(0, 0))
    for axis in axes[:2]: axis.ticklabel_format(axis='x', style='sci', scilimits=(0, 0))
    fig.savefig(artifact, bbox_inches='tight', pad_inches=.04); plt.close(fig)
    out.write_text(json.dumps(dict(scope=__doc__, comparison=str(source), artifact=str(artifact),
        artifact_sha256=sha(artifact), data_changed=False, source_figure_adoption=False,
        bindings={str(path): sha(path) for path in paths}), indent=2)+'\n')
    print(out, flush=True)


if __name__ == '__main__':
    main()
