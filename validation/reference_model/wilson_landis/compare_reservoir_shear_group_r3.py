"""Measure paired flow-coefficient sensitivity without fitting source curves."""
from pathlib import Path
import hashlib
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from consolidation import reference


def main():
    root = Path('validation/evidence/reference-model')
    names = ['explicit-grain-WL-reservoir-n400-t80-r1',
             'explicit-grain-WL-reservoir-shear-kappa1em4-r2']
    parity = root / 'explicit-grain-WL-reservoir-shear-group-parity-r2.json'
    check = json.loads(parity.read_text()); assert check['passed']
    sha = lambda path: hashlib.sha256(Path(path).read_bytes()).hexdigest()
    for path, expected in check['bindings'].items():
        assert sha(path) == expected, path
    bindings = {str(parity): sha(parity)}
    runs = []
    for name in names:
        paths = [root / (name + '.json'), root / (name + '-mass-reservoir.json')]
        run, audit = [json.loads(path.read_text()) for path in paths]
        assert run['exit_code'] == 0 and run['library_unchanged']
        assert run['all_ranks_library_verified'] and audit['passed']
        for record in [run, audit]:
            for path, expected in record.get('bindings', record.get('sha256', {})).items():
                assert sha(path) == expected, path
        bindings.update({str(path): sha(path) for path in paths})
        runs.append(run)
    a, b = [run['parameters'] for run in runs]
    changed = {key for key in a.keys() | b.keys() if a.get(key) != b.get(key)}
    assert changed == {'fixed_Darcy_ratio', 'flow_group_scope', 'name',
                       'preceding_permeability_entrypoint', 'mpi_entrypoint_sha256',
                       'permeability_over_ell0_squared', 'permeability', 'viscosity',
                       'mpi_entrypoint_source'}, changed
    assert a['viscosity'] / a['permeability'] == b['viscosity'] / b['permeability'] == 1
    assert a['initial_profile'] == b['initial_profile']
    times = [[float(row['time']) for row in run['history']] for run in runs]
    assert times[0] == times[1]
    tau = a['diffusivity'] * np.array(times[0][1:]) / (4 * a['L']**2)
    unit = a['pressure_load'] * a['L'] / (a['Ku'] + 4 / 3)
    curves = [{key: np.array([float(row[column]) for row in run['history'][1:]]) / scale
               for key, column, scale in [('settlement', 'surface_displacement', unit),
                                           ('pressure', 'pressure_right', a['pressure_load'])]}
              for run in runs]
    differences = {key: curves[1][key] - curves[0][key] for key in curves[0]}
    maxima = {key: float(np.max(abs(value))) for key, value in differences.items()}
    fig, axes = plt.subplots(2, 2, figsize=(11, 7), layout='constrained')
    source_scores = []
    for j, key in enumerate(['settlement', 'pressure']):
        for index, label in enumerate(['Unit coefficients', 'Both coefficients $10^{-4}$']):
            axes[0, j].semilogx(tau, curves[index][key], label=label)
        source = Path('references/data/wilson-landis-published-curves') / f'fig4-diffuse-{key}.csv'
        points = np.genfromtxt(source, delimiter=',', names=True)
        axes[0, j].semilogx(points['dimensionless_time'], points['value'], 'k-.', lw=1,
                           label='Published diffuse curve')
        axes[0, j].fill_between(points['dimensionless_time'],
            points['value'] - points['half_stroke_width'],
            points['value'] + points['half_stroke_width'], color='.5', alpha=.2,
            label='Digitized half-stroke interval')
        exact = np.array([reference(t, a)[j] for t in tau])
        axes[0, j].semilogx(tau, exact, 'k--', lw=1, label='Intact Biot series')
        scores = []
        selected = ((points['dimensionless_time'] >= tau.min()) &
                    (points['dimensionless_time'] <= tau.max()))
        for index in range(2):
            error = np.interp(np.log(points['dimensionless_time'][selected]),
                              np.log(tau), curves[index][key]) - points['value'][selected]
            half = points['half_stroke_width'][selected]
            scores.append(dict(maximum_absolute_source_difference=float(np.max(abs(error))),
                points=int(len(error)), points_inside_half_stroke=int(np.count_nonzero(abs(error) <= half)),
                maximum_difference_over_local_half_stroke=float(np.max(abs(error) / half))))
        source_scores.append(dict(quantity=key, runs=scores))
        bindings[str(source)] = sha(source)
        axes[0, j].set_title('Figure4(c): surface settlement' if j == 0 else 'Figure4(d): far-boundary pressure')
        axes[0, j].set_ylabel('$u(0)/u_*$' if j == 0 else '$p(L)/p_0$')
        axes[0, j].legend(fontsize=7)
        axes[1, j].semilogx(tau, differences[key])
        axes[1, j].axhline(0, color='.5', lw=.7)
        axes[1, j].set_ylabel('Reduced minus unit coefficients')
        axes[1, j].ticklabel_format(axis='y', style='sci', scilimits=(-2, 2))
        for ax in axes[:, j]:
            ax.set_xlabel('$\\tau=ct/(4L^2)$'); ax.set_xlim(1e-4, 1); ax.grid(alpha=.2)
        axes[1, j].set_xlim(float(tau.min()), 1)
    fig.suptitle('Diffuse-surface flow sensitivity at fixed dimensionless $\\kappa/\\mu=1$')
    fig.supxlabel('400 solid cells / 80 steps; same initial equilibrium, storage, loads and reservoir motion.\n'
                  'Top: published time window. Bottom: full computed history, including the earliest coefficient effect.\n'
                  'One solid, explicit zero grain compliance, unscaled named legacy printed shear.\n'
                  'This is a coefficient sensitivity, not identification of the source input or propagation verification.', fontsize=8)
    name = 'explicit-grain-WL-reservoir-shear-group-comparison-r3'
    artifact = Path('build/reference-model/wilson-landis') / (name + '.pdf')
    output = root / (name + '.json'); assert not output.exists() and not artifact.exists()
    fig.savefig(artifact); plt.close(fig)
    result = dict(scope=__doc__, cases=names, matched_times=True,
        identical_initial_profile=True, changed_parameter_keys=sorted(changed),
        maximum_normalized_coefficient_effect=maxima, source_scores=source_scores,
        display_time_ranges=dict(top=[1e-4,1], bottom=[float(tau.min()),1]),
        interval_scope='Digitized stroke bookkeeping, not statistical confidence or convergence bounds.',
        bindings=bindings, driver_sha256=sha(__file__), artifact=str(artifact),
        artifact_sha256=sha(artifact), source_input_identified=False,
        exact_published_recovery_established=False, propagation_verified=False)
    output.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(dict(maxima=maxima, source_scores=source_scores), indent=2))


if __name__ == '__main__':
    main()
