"""Compare the matched Figure 5 quadrature controls through load 0.25."""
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
    cases = ['figure5-caption-corrected-a5-h0p2-line-basic',
             'figure5-a5-h0p2-lobatto7-prefix-t0p25']
    bindings, records, runs = {}, [], []
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.8), layout='constrained')
    for case, label in zip(cases, ['Gauss 3: original trajectory', 'Lobatto 7: fresh control']):
        receipt = root/(case+'.json')
        diagnostic = root/(case+'-mechanical-admissibility-all-states.json')
        run, check = json.loads(receipt.read_text()), json.loads(diagnostic.read_text())
        assert run['exit_code'] == 0 and run['library_unchanged_during_run']
        assert run['driver_unchanged_during_run'] and check['all_saved_accepted_states_included']
        assert check['sha256'][str(receipt)] == digest(receipt)
        for source, expected in check['sha256'].items():
            path = Path(source)
            if digest(path) != expected:
                # The rule-aware diagnostic superseded this preserved historical version.
                assert path.name == 'diagnose_pressurized_admissibility.py', source
                path = Path('.archive/20261203-previous-work/figure5-quadrature-source-versions')/(
                    path.stem+'-'+expected[:16]+'.py')
                assert digest(path) == expected, source
            bindings[str(path)] = expected
        frames = [v for v in check['history'] if v['time'] <= .25+1e-12]
        rows = [v for v in run['history'] if float(v['time']) <= .25+1e-12]
        t = np.array([float(v['time']) for v in rows])
        pressure = np.array([float(v['pressure']) for v in rows])
        assert abs(t[-1]-.25) < 1e-12
        line, = axes[0].plot(t, pressure*1e4, label=label)
        corner = np.array([v['minimum_pore_by_entity']['corner']['pore_fraction'] for v in frames])
        minimum = min(v['minimum_pore_by_entity'][entity]['pore_fraction']
                      for v in frames for entity in ['volume', 'facet', 'corner'])
        axes[1].plot([v['time'] for v in frames], corner, color=line.get_color(), label=label)
        records.append(dict(case=case, final_load=float(t[-1]), final_pressure=float(pressure[-1]),
                            minimum_sampled_pore_fraction=float(minimum),
                            sampled_domain_passed=bool(minimum > 0),
                            final_propagation_damage=float(rows[-1]['propagation_damage'])))
        runs.append((t, pressure, run))
        for path in [receipt, diagnostic]:
            bindings[str(path)] = digest(path)
    # These are integration controls of the same mechanical fixture, not a new material fit.
    ignored = {'quadrature_order', 'quadrature_type', 'quadrature_points_per_axis', 'end_time'}
    a, b = [v[2]['parameters'] for v in runs]
    assert {k: v for k, v in a.items() if k not in ignored} == {k: v for k, v in b.items() if k not in ignored}
    baseline = np.interp(runs[1][0], runs[0][0], runs[0][1])
    difference = runs[1][1]-baseline
    axes[0].set(xlabel='Opening-control load', ylabel=r'Pressure $\times 10^4$ (model units)',
                title='(a) Pressure before propagation')
    axes[1].set(xlabel='Opening-control load', ylabel='Minimum corner water volume fraction',
                title='(b) Physical domain at saved states')
    axes[1].axhline(0, color='k', lw=.8)
    axes[1].axvline(.1875, color='.4', ls=':', label='First negative Gauss sample')
    for ax in axes:
        ax.grid(alpha=.2)
        ax.legend(fontsize=8)
    fig.suptitle('Figure 5 integration control: a/ell0 = 5, h/ell0 = 0.2')
    fig.supxlabel('Same finite material, mesh, loading ramp and Newton controls. Lobatto includes cell boundaries.\n'
                  'Positive samples through load 0.25 do not establish peak pressure, equilibrium accuracy or quadrature convergence.', fontsize=8)
    artifact = Path('build/reference-model/wilson-landis/figure-05-integration-prefix-labeled.pdf')
    assert not artifact.exists(), 'Preserve prior artifact before rerunning this one-off comparison.'
    fig.savefig(artifact)
    plt.close(fig)
    bindings[str(Path(__file__))] = digest(__file__)
    result = dict(scope='Matched short mechanical integration controls; no peak or source reproduction claim',
                  cases=records, final_pressure_relative_change=float(difference[-1]/baseline[-1]),
                  maximum_absolute_pressure_change=float(abs(difference).max()),
                  matched_parameters_excluding=sorted(ignored), source_sha256=bindings,
                  artifact=str(artifact), artifact_sha256=digest(artifact))
    (root/'figure-05-integration-prefix-labeled.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
