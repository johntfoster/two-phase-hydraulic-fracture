"""Compare fresh, audited printed-stress merger prefixes with Figure 9."""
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
    output = Path('build/reference-model/wilson-landis')
    source = Path('references/data/wilson-landis-published-curves/fig9-merger.csv')
    published = np.genfromtxt(source, delimiter=',', names=True)
    bindings = {str(source): digest(source)}

    def history(name):
        receipt = root/(name+'.json')
        run = json.loads(receipt.read_text())
        assert run['exit_code'] == 0 and run['library_unchanged_during_run']
        assert run['driver_unchanged_during_run'] and run['all_rank_library_bindings_validated']
        massfile = root/(name+'-mass-power.json')
        porefile = root/(name+'-admissibility-all-states.json')
        mass, pore = [json.loads(p.read_text()) for p in [massfile, porefile]]
        exodus = output/(name+'.e')
        assert mass['execution_receipt_sha256'] == digest(receipt)
        assert mass['exodus_sha256'] == digest(exodus)
        assert pore['all_accepted_states_included'] and pore['sha256'][str(exodus)] == digest(exodus)
        minimum = min(v['pore_fraction'] for h in pore['history'] for v in h['minimum_pore_by_entity'].values())
        assert minimum > 0
        assert mass['maximum_element_mass_rate_defect'] < 3e-8
        for path in [receipt, massfile, porefile, exodus]:
            bindings[str(path)] = digest(path)
        parent = run['parameters'].get('restart_from')
        rows = history(parent)[0]+run['history'][1:] if parent else run['history']
        times = np.array([float(r['time']) for r in rows])
        assert np.all(np.diff(times) > 0)
        return rows, run, dict(minimum_sampled_pore_fraction=minimum,
            maximum_global_mass_defect=mass['maximum_global_mass_defect'],
            maximum_cell_mass_rate_defect=mass['maximum_element_mass_rate_defect'])

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.8), layout='constrained')
    for ax in axes:
        ax.plot(published['volume'], published['pressure_over_sigma0'], 'k--',
            label='Published Figure 9, digitized')
    records = []
    for unit, name in [('sigma0', 'merger-printed-tight-h2-sigma0-mpi4-t0p1'),
                       ('Eprime', 'merger-printed-spectralfix-h2-Eprime-mpi4-t0p1')]:
        rows, run, audit = history(name)
        p = run['parameters']
        t = np.array([float(r['time']) for r in rows])
        pressure = np.array([float(r['pressure_continuous'])+float(r['pressure_enrichment'])
            for r in rows])/p['sigma0']
        assert abs(t[-1]-.1) < 1e-12
        assert p['printed_trace']
        accepted = t > 0
        for ax in axes:
            ax.plot(t[accepted], pressure[accepted], '.-', ms=2, label=f'Audited prefix: $K_w$ unit {unit}')
        target = float(np.interp(.1, published['volume'], published['pressure_over_sigma0']))
        records.append(dict(case=name, parameters=p, final_volume=float(t[-1]),
            final_pressure_over_sigma0=float(pressure[-1]),
            published_interpolated_pressure_over_sigma0=target,
            relative_endpoint_pressure_difference=float(pressure[-1]/target-1), **audit))
    axes[0].set(xlim=(0, 3.5), title='(a) Figure 9: published volume range')
    axes[1].set(xlim=(0, .105), title='(b) Audited early prefixes')
    for ax in axes:
        ax.set(xlabel='Normalized prescribed injected volume', ylabel=r'$p_{in}/\sigma_0$')
        ax.grid(alpha=.2)
        ax.legend(fontsize=7)
    fig.suptitle('Wilson–Landis Figure 9: fresh printed-stress finite-model prefixes')
    fig.supxlabel('Sole finite solid law; printed flux-gradient benchmark, centered EG pressure and Q2 displacement; h=2 versus source h=0.5.\n'
        'Tight nonlinear tolerances; each complete prefix passes mass/work and sampled pore checks. Merger and full-range agreement remain unverified.', fontsize=7)
    artifact = output/'figure-09-audited-printed-prefix-labeled.pdf'
    receipt = root/'figure-09-audited-printed-prefix-labeled.json'
    assert not artifact.exists() and not receipt.exists()
    fig.savefig(artifact)
    plt.close(fig)
    bindings[str(Path(__file__))] = digest(__file__)
    receipt.write_text(json.dumps(dict(scope='Fresh printed-stress prefixes through volume0.1; '
        'not completed merger reproduction or source-resolution convergence', cases=records,
        source_sha256=bindings, artifact=str(artifact), artifact_sha256=digest(artifact)), indent=2)+'\n')
    print(json.dumps([{k: v for k, v in r.items() if k != 'parameters'} for r in records], indent=2))


if __name__ == '__main__':
    main()
