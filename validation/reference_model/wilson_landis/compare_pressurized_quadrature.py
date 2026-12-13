"""Compare three independently started Figure 5 integration controls."""
from pathlib import Path
import hashlib
import json

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    root = Path('validation/evidence/reference-model')
    names = ['figure5-caption-corrected-a5-h0p2-line-basic',
             'figure5-a5-h0p2-lobatto7-prefix-t0p25',
             'figure5-a5-h0p2-lobatto9-prefix-t0p25']
    ignored = {'quadrature_order', 'quadrature_type', 'quadrature_points_per_axis', 'end_time'}
    bindings, records, runs = {}, [], []
    parameters = None
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.8), layout='constrained')
    for name, label in zip(names, ['Gauss 3', 'Lobatto 7', 'Lobatto 9']):
        receipt = root/(name+'.json')
        diagnostic = root/(name+'-mechanical-admissibility-all-states.json')
        run, check = [json.loads(p.read_text()) for p in [receipt, diagnostic]]
        assert run['exit_code'] == 0 and run['library_unchanged_during_run']
        assert run['driver_unchanged_during_run'] and check['all_saved_accepted_states_included']
        assert check['sha256'][str(receipt)] == digest(receipt)
        for source, expected in check['sha256'].items():
            path = Path(source)
            if digest(path) != expected:
                assert path.name == 'diagnose_pressurized_admissibility.py'
                path = Path('.archive/20261203-previous-work/figure5-quadrature-source-versions')/(
                    path.stem+'-'+expected[:16]+'.py')
                assert digest(path) == expected
            bindings[str(path)] = expected
        for path in [receipt, diagnostic]:
            bindings[str(path)] = digest(path)
        selected = {k: v for k, v in run['parameters'].items() if k not in ignored}
        if parameters is None:
            parameters = selected
        assert parameters == selected
        rows = [r for r in run['history'] if float(r['time']) <= .25+1e-12]
        frames = [r for r in check['history'] if r['time'] <= .25+1e-12]
        t = np.array([float(r['time']) for r in rows])
        pressure = np.array([float(r['pressure']) for r in rows])
        assert abs(t[-1]-.25) < 1e-12
        line, = axes[0].plot(t, pressure*1e4, label=label)
        axes[1].plot([r['time'] for r in frames],
            [r['minimum_pore_by_entity']['corner']['pore_fraction'] for r in frames],
            color=line.get_color(), label=label)
        minimum = min(r['minimum_pore_by_entity'][entity]['pore_fraction']
            for r in frames for entity in ['volume', 'facet', 'corner'])
        records.append(dict(case=name, final_pressure=float(pressure[-1]),
            minimum_sampled_pore_fraction=minimum, sampled_domain_passed=minimum > 0,
            final_propagation_damage=float(rows[-1]['propagation_damage'])))
        runs.append((t, pressure))
    changes = []
    for index in [1, 2]:
        t, pressure = runs[index]
        coarse = np.interp(t, *runs[index-1])
        changes.append(dict(coarser_case=names[index-1], finer_case=names[index],
            final_pressure_relative_change=float((pressure[-1]-coarse[-1])/coarse[-1]),
            maximum_pressure_change_over_coarser_peak=float(np.max(abs(pressure-coarse))/max(abs(coarse)))))
    axes[0].set(xlabel='Opening-control load', ylabel=r'Pressure $\times 10^4$ (model units)',
        title='(a) Injection pressure before propagation')
    axes[1].set(xlabel='Opening-control load', ylabel='Minimum corner water volume fraction',
        title='(b) Sampled physical domain')
    axes[1].axhline(0, color='k', lw=.8)
    for ax in axes:
        ax.grid(alpha=.2)
        ax.legend(fontsize=8)
    fig.suptitle('Figure 5 integration sensitivity: a/ell0 = 5, h/ell0 = 0.2')
    fig.supxlabel('Same finite material, mesh and loading ramp; each integration rule starts from zero.\n'
        'This prefix does not establish the pressure peak, asymptotic quadrature convergence or source-figure agreement.', fontsize=8)
    artifact = Path('build/reference-model/wilson-landis/figure-05-three-rule-prefix-labeled.pdf')
    target = root/'figure-05-three-rule-prefix-labeled.json'
    assert not artifact.exists() and not target.exists()
    fig.savefig(artifact)
    plt.close(fig)
    bindings[str(Path(__file__))] = digest(__file__)
    target.write_text(json.dumps(dict(scope='Three-rule short mechanical integration sensitivity; '
        'not a converged peak or published-figure reproduction', cases=records,
        adjacent_changes=changes, matched_parameters_excluding=sorted(ignored),
        source_sha256=bindings, artifact=str(artifact), artifact_sha256=digest(artifact)), indent=2)+'\n')
    print(json.dumps(dict(cases=records, adjacent_changes=changes), indent=2))


if __name__ == '__main__':
    main()
