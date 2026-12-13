"""Plot the audited accepted prefix of a terminal failed Figure 9 continuation."""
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
    case = 'merger-printed-spectralfix-h2-sigma0-mpi4-t0p85'
    comparison = root/'merger-printed-spectralfix-h2-sigma0-failed-prefix-comparison.json'
    summary = json.loads(comparison.read_text())
    assert summary['execution_exit_code'] == 1
    assert all(digest(p) == h for p, h in summary['source_sha256'].items())
    bindings = {str(comparison): digest(comparison)}

    def history(name, failed=False):
        receipt = root/(name+'.json')
        run = json.loads(receipt.read_text())
        assert run['exit_code'] == (1 if failed else 0)
        assert run['all_rank_library_bindings_validated']
        assert run['library_unchanged_during_run'] and run['driver_unchanged_during_run']
        massfile = root/(name+'-mass-power.json')
        porefile = root/(name+'-admissibility-all-states.json')
        mass, pore = [json.loads(p.read_text()) for p in [massfile, porefile]]
        exodus = output/(name+'.e')
        assert mass['execution_receipt_sha256'] == digest(receipt)
        assert mass['exodus_sha256'] == digest(exodus) == pore['sha256'][str(exodus)]
        assert pore['all_accepted_states_included']
        assert mass['maximum_element_mass_rate_defect'] < 3e-8
        samples = [(h['time'], min(v['pore_fraction'] for v in
            h['minimum_pore_by_entity'].values())) for h in pore['history']]
        assert min(v for _, v in samples) > 0
        for path in [receipt, massfile, porefile, exodus]:
            bindings[str(path)] = digest(path)
        rows = run['history']
        parent = run['parameters'].get('restart_from')
        if parent:
            old_rows, old_samples, _ = history(parent)
            assert abs(float(old_rows[-1]['time'])-float(rows[0]['time'])) < 1e-12
            rows = old_rows+rows[1:]
            samples = old_samples+samples[1:]
        times = np.array([float(r['time']) for r in rows])
        assert np.all(np.diff(times) > 0)
        np.testing.assert_allclose(times, [t for t, _ in samples], atol=1e-12, rtol=0)
        return rows, samples, run

    rows, samples, run = history(case, failed=True)
    times = np.array([float(r['time']) for r in rows])
    pressure = np.array([float(r['pressure_continuous'])+float(r['pressure_enrichment'])
        for r in rows])/run['parameters']['sigma0']
    assert abs(times[-1]-summary['final_time']) < 1e-12
    assert abs(pressure[-1]-summary['endpoint_pressure_over_sigma0']) < 1e-12
    log = Path('.agent-runtime/reference-model/wilson-landis')/(case+'.log')
    assert 'Solve failed and timestep already at or below dtmin' in log.read_text()
    bindings[str(log)] = digest(log)
    source = Path('references/data/wilson-landis-published-curves/fig9-merger.csv')
    published = np.genfromtxt(source, delimiter=',', names=True)
    bindings[str(source)] = digest(source)

    fig, axes = plt.subplots(1, 3, figsize=(12.8, 4.9), layout='constrained')
    for ax in axes[:2]:
        ax.plot(published['volume'], published['pressure_over_sigma0'], 'k--',
            label='Published Figure 9, digitized')
        ax.plot(times[1:], pressure[1:], '.-', ms=2, color='tab:blue',
            label='Finite-model accepted prefix, h=2')
        ax.plot(times[-1], pressure[-1], 'x', color='tab:red', ms=8,
            label='Last accepted state; solve then fails')
        ax.set(xlabel='Normalized prescribed injected volume', ylabel=r'$p_{in}/\sigma_0$')
        ax.legend(fontsize=6.5)
    axes[0].set(xlim=(0, 3.5), title='(a) Published Figure 9 volume range')
    axes[1].set(xlim=(0, .36), title='(b) Accepted pressure history')
    axes[1].annotate(f'Endpoint difference: {100*summary["relative_endpoint_difference"]:+.2f}%',
        xy=(times[-1], pressure[-1]), xytext=(.12, .07), textcoords='axes fraction',
        arrowprops=dict(arrowstyle='->', color='tab:red'), fontsize=8)
    axes[2].plot(*np.array(samples).T, '.-', ms=2, color='tab:green')
    axes[2].set(xlabel='Normalized prescribed injected volume', ylabel='Minimum sampled pore fraction',
        xlim=(0, .36), title='(c) Saved-state pore-volume check')
    axes[2].ticklabel_format(axis='y', style='plain', useOffset=False)
    for ax in axes:
        ax.grid(alpha=.2)
    fig.suptitle('Wilson–Landis Figure 9: accepted prefix of a failed coarse-mesh continuation')
    fig.supxlabel('Sole finite solid law; printed flux-gradient benchmark; centered EG pressure and Q2 displacement. Fluid-modulus unit: sigma0.\n'
        'Minimum time step reached at volume 0.32977 of requested 0.85. Saved states pass mass/work and sampled pore checks.\n'
        'Source mesh h=0.5; current h=2. Sampling does not certify points between samples. Full merger and convergence remain unverified.', fontsize=7)
    artifact = output/'figure-09-failed-printed-continuation-labeled.pdf'
    receipt = root/'figure-09-failed-printed-continuation-labeled.json'
    assert not artifact.exists() and not receipt.exists()
    fig.savefig(artifact)
    plt.close(fig)
    bindings[str(Path(__file__))] = digest(__file__)
    receipt.write_text(json.dumps(dict(scope='Labeled Figure9 comparison of an audited accepted '
        'prefix of a failed continuation; not a completed benchmark', case=case,
        execution_exit_code=1, final_volume=float(times[-1]),
        requested_end=run['parameters']['end'],
        relative_endpoint_pressure_difference=summary['relative_endpoint_difference'],
        source_sha256=bindings, artifact=str(artifact), artifact_sha256=digest(artifact)), indent=2)+'\n')
    print(artifact)


if __name__ == '__main__':
    main()
