"""Paper figure: Wilson--Landis consolidation (their Fig. 4c,d), clean labels.

Usage: python3 validation/application/paper_fig_consolidation.py --name wl-consolidation --cases explicit-grain-WL-consolidation-n100-t40-r1 explicit-grain-WL-consolidation-n200-t80-r1 explicit-grain-WL-consolidation-n400-t160-r1

Require complete execution, independent field conservation and sampled domain
checks. Record discrepancies without fitting the published ordinates. Joint
space/time refinement is distinct from isolated spatial convergence.
The figure is typeset by the paper's LaTeX through matplotlib's PGF backend
(texfig): build/application/<name>.{pgf,pdf}.
"""
from pathlib import Path
import argparse, hashlib, json, sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / '.agent/shared/tools/figures'))
import texfig  # noqa: E402


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--name', required=True)
    p.add_argument('--cases', nargs='+', required=True); a = p.parse_args()
    E = Path('validation/evidence/reference-model')
    base = Path('build/application')/a.name
    pdf, pgf = base.with_suffix('.pdf'), base.with_suffix('.pgf')
    out = base.with_suffix('.json')
    published = Path('references/data/wilson-landis-published-curves')
    sha = lambda path: hashlib.sha256(Path(path).read_bytes()).hexdigest()
    paths = [Path(__file__)]; comparisons = []; curves = []
    texfig.setup()
    fig, axes = texfig.figure(width=1.0, aspect=0.40, ncols=2)
    for name in a.cases:
        run_path, series_path, fields_path = [E/(name+suffix+'.json') for suffix in ['', '-series', '-fields']]
        run, series, fields = [json.loads(path.read_text()) for path in [run_path, series_path, fields_path]]
        assert run['exit_code'] == 0 and run['all_ranks_library_verified'] and run['library_unchanged']
        assert series['passed'] and fields['passed'] and fields['case'] == series['case'] == name
        for record in [run, series, fields]:
            for path, digest in record['bindings'].items(): assert sha(path) == digest, path
        paths += [run_path, series_path, fields_path]
        rows = series['records']; tau = np.array([row['tau'] for row in rows]); parameters = series['parameters']
        item = dict(case=name, cells=parameters['cells'], steps=parameters['steps'],
                    beta_s=parameters['beta_s'], comparisons={})
        curve = dict(tau=tau)
        for ax, key in zip(axes, ['settlement', 'pressure']):
            values = np.array([row[key] for row in rows]); curve[key] = values
            ax.semilogx(tau, values, label=f"present, {parameters['cells']} cells, {parameters['steps']} steps")
            source_path = published/f'fig4-explicit-{key}.csv'; paths.append(source_path)
            source = np.genfromtxt(source_path, delimiter=',', names=True)
            mask = (source['dimensionless_time'] >= tau.min()) & (source['dimensionless_time'] <= tau.max())
            error = np.interp(np.log10(source['dimensionless_time'][mask]), np.log10(tau), values)-source['value'][mask]
            item['comparisons'][key] = dict(maximum_error_against_series=max(row[key+'_error'] for row in rows),
                maximum_difference_from_digitized_curve=float(np.max(abs(error))),
                RMS_difference_from_digitized_curve=float(np.sqrt(np.mean(error**2))), digitized_samples=int(mask.sum()))
        comparisons.append(item); curves.append(curve)
    for ax, key, panel in zip(axes, ['settlement', 'pressure'], ['c', 'd']):
        source = np.genfromtxt(published/f'fig4-explicit-{key}.csv', delimiter=',', names=True)
        ax.semilogx(source['dimensionless_time'], source['value'], 'k:', label='Wilson and Landis (2016)')
        ax.semilogx(tau, [row['reference_'+key] for row in rows], 'k--', label='Biot series solution')
        ax.set(title=('(a) surface settlement' if key == 'settlement' else '(b) pressure at the drained boundary'),
               xlabel=r'$\tau=ct/(4L^2)$', ylabel=r'$u(0)/u^*$' if key == 'settlement' else r'$\bar p(L)/p_0$', xlim=(1e-4, 1))
        ax.grid(alpha=.2); ax.legend()
    differences = []
    for before, after in zip(curves, curves[1:]):
        differences.append({key: float(np.max(abs(np.interp(np.log10(before['tau']), np.log10(after['tau']), after[key])-before[key]))) for key in ['settlement', 'pressure']})
    texfig.save(fig, base); paths += [pgf, pdf]
    out.write_text(json.dumps(dict(scope=__doc__, cases=comparisons,
        adjacent_joint_space_time_refinement_differences=differences, artifacts=[str(pgf), str(pdf)],
        published_curve_comparison='Log-time interpolation at digitized stroke samples; no fitted ordinates',
        figure4_all_panels_recovered=False, fracture_or_saturation_transport_verified=False,
        bindings={str(path): sha(path) for path in paths}), indent=2)+'\n')
    print(out, comparisons, flush=True)


if __name__ == '__main__':
    main()
