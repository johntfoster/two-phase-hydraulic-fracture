"""Labeled Figure 4 geometry and run-bound explicit/diffuse comparisons."""
from pathlib import Path
import argparse, hashlib, json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from consolidation import parameters, reference


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('cases', nargs='+')
    parser.add_argument('--name', default='figure-04-eg-explicit-diffuse-labeled')
    args = parser.parse_args()
    evidence = Path('validation/evidence/reference-model')
    source = Path('references/data/wilson-landis-published-curves')
    output = Path('build/reference-model/wilson-landis')
    fig, axes = plt.subplots(2, 2, figsize=(11, 8), layout='constrained',
                             gridspec_kw={'height_ratios': [.7, 1.]})
    for ax, panel, diffuse in zip(axes[0], 'ab', (False, True)):
        ax.add_patch(Rectangle((.18, .1), .64, .72, facecolor='#d7c89b', edgecolor='.3'))
        if diffuse:
            field = np.exp(-np.linspace(0, 6, 200))[:, None]
            ax.imshow(np.repeat(field, 10, axis=1), extent=(.18, .82, .1, .82),
                      origin='upper', cmap='Reds', alpha=.5, aspect='auto', vmin=0, vmax=1, zorder=2)
        for x in np.linspace(.25, .75, 6):
            if not diffuse:
                ax.annotate('', (x, .82), (x, .96), arrowprops={'arrowstyle': '->', 'lw': 1})
            ax.plot([x-.04, x+.02], [.1, .04], color='.3', lw=1)
        ax.annotate('', (.9, .2), (.9, .8), arrowprops={'arrowstyle': '<->'})
        ax.text(.93, .5, '$L$', va='center')
        ax.text(.5, .99, '$\\bar p=p_0$; prescribed diffuse surface' if diffuse else '$t_x=-p_0 n_x$, $\\bar p=p_0$', ha='center', va='bottom')
        ax.text(.5, .45, 'Finite constituent material\nSingle solid and water', ha='center', va='center', fontsize=10)
        ax.text(.5, -.03, '$u(L)=0$, $q(L)=0$', ha='center')
        ax.set(title=f'Figure 4({panel}): '+('diffuse permeable surface' if diffuse else 'explicit reservoir surface'),
               xlim=(0, 1.05), ylim=(-.12, 1.12))
        ax.axis('off')
    paths = [evidence/'consolidation-eg-explicit-n400-t160.json']+[evidence/(name+'.json') for name in args.cases]
    hashes = {}
    comparisons = []
    for path in paths:
        run = json.loads(path.read_text())
        diffuse = 'diffuse' in path.name
        if diffuse:
            assert run['exit_code'] == 0 and run['initial_field_check_passed']
        rows, p = run['records'], run['parameters']
        tau = np.array([r['tau'] for r in rows])
        label = ('Diffuse' if diffuse else 'Explicit')+f': {p["cells"]} cells / {p["steps"]} steps'
        if diffuse:label+=f', n={p["darcy_exponent"]}'
        hashes[str(path)] = hashlib.sha256(path.read_bytes()).hexdigest()
        item = dict(case=path.stem, comparisons={}, maximum_global_water_mass_defect=run['maximum_global_water_mass_defect'])
        for ax, key in zip(axes[1], ('settlement', 'pressure')):
            values = np.array([r[key] for r in rows])
            ax.semilogx(tau, values, label=label)
            published_path = source/f'fig4-{"diffuse" if diffuse else "explicit"}-{key}.csv'
            published = np.genfromtxt(published_path, delimiter=',', names=True)
            selected = (published['dimensionless_time'] >= tau.min()) & (published['dimensionless_time'] <= tau.max())
            delta = np.interp(np.log10(published['dimensionless_time'][selected]), np.log10(tau), values)-published['value'][selected]
            item['comparisons'][key] = dict(maximum_difference_from_published=float(np.max(abs(delta))),
                                           rms_difference_from_published=float(np.sqrt(np.mean(delta**2))),
                                           maximum_difference_from_uniform_Biot_series=max(r[key+'_error'] for r in rows))
            hashes[str(published_path)] = hashlib.sha256(published_path.read_bytes()).hexdigest()
        comparisons.append(item)
    tau = np.geomspace(1e-5, 1, 501)
    exact = np.array([reference(t, parameters()) for t in tau])
    for i, (ax, key, panel) in enumerate(zip(axes[1], ('settlement', 'pressure'), 'cd')):
        for kind, style in (('explicit', ':'), ('diffuse', '-.')):
            points = np.genfromtxt(source/f'fig4-{kind}-{key}.csv', delimiter=',', names=True)
            ax.semilogx(points['dimensionless_time'], points['value'], color='.35', ls=style,
                        lw=1, label='Published '+kind+' surface')
        ax.semilogx(tau, exact[:, i], 'k--', lw=1, label='Independent uniform Biot series')
        ax.set(title=f'Figure 4({panel}): '+('surface settlement' if i == 0 else 'far-boundary pressure'),
               xlabel='$\\tau=ct/(4L^2)$', ylabel='$u(0)/u^*$' if i == 0 else '$\\bar p(L)/p_0$', xlim=(1e-4, 1))
        ax.grid(alpha=.2)
        ax.legend(fontsize=7)
    fig.suptitle('Wilson–Landis Figure 4: finite constituent law and centered EG pressure')
    fig.supxlabel('Diffuse runs hold the prescribed damage profile and eliminate the reservoir region. Legacy shear is unscaled.\nListed effective storage is matched with compressible water; the caption’s incompressibility is incompatible with its listed Poisson ratios.', fontsize=8)
    target = output/(args.name+'.pdf')
    fig.savefig(target)
    plt.close(fig)
    result = dict(scope='Labeled geometry and fresh explicit/diffuse consolidation counterparts under recorded boundary, profile and storage assumptions; no all-figure completion claim',
                  comparison_method='Log-time interpolation without fitting; digitized published strokes retain source uncertainty',
                  cases=comparisons, input_sha256=hashes, artifact=str(target), artifact_sha256=hashlib.sha256(target.read_bytes()).hexdigest(),
                  driver_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (evidence/(args.name+'.json')).write_text(json.dumps(result, indent=2)+'\n')


if __name__ == '__main__':
    main()
