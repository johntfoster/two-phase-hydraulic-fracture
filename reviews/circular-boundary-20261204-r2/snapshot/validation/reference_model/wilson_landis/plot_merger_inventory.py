"""Plot the measured compressible-water inventory of audited merger prefixes."""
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
    names = ['merger-printed-tight-h2-sigma0-mpi4-t0p1',
             'merger-printed-spectralfix-h2-Eprime-mpi4-t0p1']
    bindings, records = {}, []
    for name in names:
        path = root/(name+'-compressible-inventory.json')
        run = json.loads(path.read_text())
        assert all(digest(p) == h for p, h in run['source_sha256'].items())
        assert abs(run['final_time']-.1) < 1e-12
        bindings[str(path)] = digest(path)
        records.append(run)
    fluid = np.array([r['density_contribution_fraction'] for r in records])
    pore = np.array([r['totals']['pore_volume_change']/r['totals']['water_reference_mass_change'] for r in records])
    assert np.max(abs(pore+fluid-1)) < 1e-8
    estimate_ratios = [r['uniform_inlet_pressure_compression_estimate']/r['totals']['density_change_contribution'] for r in records]
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.8), layout='constrained')
    locations = np.arange(2)
    labels = [r'$\sigma_0$ convention', r"$E'$ convention"]
    axes[0].bar(locations, pore*100, label='Pore-volume contribution')
    axes[0].bar(locations, fluid*100, bottom=pore*100, label='Fluid-density contribution')
    for x, value in zip(locations, fluid):
        axes[0].text(x, 103, f'Density: {value*100:.3g}%', ha='center', fontsize=9)
    axes[0].set(xticks=locations, xticklabels=labels, ylim=(0, 115),
        ylabel='Percent of added reference water mass', title='(a) Exact reconstructed inventory split')
    axes[0].legend(fontsize=8, loc='lower left')
    axes[1].bar(locations, estimate_ratios, color='tab:green')
    for x, value in zip(locations, estimate_ratios):
        axes[1].text(x, value+.4, f'{value:.2f}', ha='center')
    axes[1].set(xticks=locations, xticklabels=labels, ylim=(0, 38),
        ylabel='Uniform-inlet estimate / actual density contribution',
        title='(b) Error from treating pressure as uniform')
    axes[1].axhline(1, color='k', lw=.8, ls='--')
    for ax in axes:
        ax.grid(axis='y', alpha=.2)
        ax.set_axisbelow(True)
    fig.suptitle('Figure 9 inventory diagnostic: audited prefixes at injected volume 0.1')
    fig.supxlabel('Unit reference densities; exact EOS split uses the saved nonuniform pressure and pore-volume fields.\n'
        'Total domain-volume change is negligible. This measures storage partition, not the cause of the published-pressure discrepancy.', fontsize=8)
    artifact = Path('build/reference-model/wilson-landis/figure-09-inventory-diagnostic-labeled.pdf')
    target = root/'figure-09-inventory-diagnostic-labeled.json'
    assert not artifact.exists() and not target.exists()
    fig.savefig(artifact)
    plt.close(fig)
    bindings[str(Path(__file__))] = digest(__file__)
    target.write_text(json.dumps(dict(scope='Measured finite EOS inventory diagnostic; no '
        'uniform-pressure approximation in the reconstruction and no convergence or error-cause claim',
        cases=names, density_fractions=list(fluid), uniform_estimate_over_measured=estimate_ratios,
        source_sha256=bindings, artifact=str(artifact), artifact_sha256=digest(artifact)), indent=2)+'\n')
    print(target)


if __name__ == '__main__':
    main()
