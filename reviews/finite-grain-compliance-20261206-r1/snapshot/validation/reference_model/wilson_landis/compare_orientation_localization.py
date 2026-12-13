"""Compare six bound EG localization cases after physical/work audits."""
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
    receipt = root/'figure-11-localization-comparison-labeled.json'
    pdf = Path('build/reference-model/wilson-landis/figure-11-localization-comparison-labeled.pdf')
    assert not receipt.exists() and not pdf.exists()
    source = Path('references/data/wilson-landis-published-curves/fig11-orientation-errors.csv')
    markers = np.genfromtxt(source, delimiter=',', names=True)
    records, bindings = [], {str(source):digest(source)}
    for p, q in [(1, 0), (2, 1), (1, 1)]:
        for centered in [False, True]:
            name = f'orientation-localization-v2-p{p}q{q}-'+('node-centered' if centered else 'between-nodes')
            path = root/(name+'.json')
            audit_path = root/(name+'-mass-work.json')
            geometry_path = root/(name+'-geometry.json')
            loader_path = Path('.agent-runtime')/(name+'-actual-loader.json')
            run, audit = [json.loads(f.read_text()) for f in [path, audit_path]]
            geometry = json.loads(geometry_path.read_text())['cases'][0]
            loaders = json.loads(loader_path.read_text())
            assert run['exit_code'] == 0 and run['library_unchanged_during_run']
            assert audit['receipt_sha256'] == digest(path)
            assert audit['maximum_cell_mass_rate_defect'] < 3e-11 and audit['relative_energy_balance_defect'] < 1e-5
            assert run['parameters']['printed_trace'] and run['parameters'].get('node_centered', False) == centered
            assert len(loaders) == 1 and all(h == run['library_sha256'] for m in loaders.values() for h in m.values())
            assert abs(geometry['volume_equivalent_band_opening']-.01024) < 1e-11
            for f, h in geometry['bindings'].items():
                assert digest(f) == h
                bindings[f] = h
            for f in [path, audit_path, geometry_path, loader_path]:
                bindings[str(f)] = digest(f)
            records.append(dict(case=name, node_centered=centered, angle=run['parameters']['angle_degrees'],
                flow=run['mean_reference_flow'], opening=run['parameters']['opening'],
                band_opening=geometry['volume_equivalent_band_opening'],
                fully_damaged_band=run['parameters']['fully_damaged_band'],
                library_sha256=run['library_sha256'],
                maximum_cell_mass_rate_defect=audit['maximum_cell_mass_rate_defect'],
                relative_energy_balance_defect=audit['relative_energy_balance_defect']))
    assert len({r['library_sha256'] for r in records}) == 1
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.8), layout='constrained')
    for centered, label in [(False, 'Between node levels'), (True, 'Node-centered symmetric opening')]:
        rows = sorted([r for r in records if r['node_centered'] == centered], key=lambda r:r['angle'])
        for r in rows:
            r['orientation_change_percent'] = 100*(r['flow']/rows[0]['flow']-1)
            r['conductance_over_Poiseuille'] = r['flow']/(r['opening']**3/12)
            if r['angle']:
                selected = markers[np.isclose(markers['angle'], r['angle'], atol=.01, rtol=0)&
                                   np.isclose(markers['aperture'], r['opening'], atol=1e-12, rtol=0)]
                assert len(selected) == 1
                r['published_orientation_change_percent'] = float(selected[0]['error_percent'])
                r['difference_from_published_percentage_points'] = r['orientation_change_percent']-r['published_orientation_change_percent']
        axes[0].plot([r['angle'] for r in rows], [r['conductance_over_Poiseuille'] for r in rows], 'o-', label=label)
        axes[1].plot([r['angle'] for r in rows], [r['orientation_change_percent'] for r in rows], 'o-', label=label)
    published = [r for r in records if not r['node_centered'] and r['angle']]
    axes[1].plot([r['angle'] for r in published], [r['published_orientation_change_percent'] for r in published], 'kx', ms=9, label='Published Figure11 markers')
    axes[0].axhline(1, color='0.5', ls='--')
    axes[1].axhline(0, color='0.5', ls='--')
    axes[0].set(title='(a) Conductance at equal opening volume', ylabel=r'Flow / $(a^3|\nabla p|/12\mu)$')
    axes[1].set(title='(b) Relative to each aligned case', ylabel='Orientation change (%)')
    for ax in axes:
        ax.set(xlabel='Mesh angle (degrees)', xticks=[0, 26.565, 45])
        ax.grid(alpha=.2)
        ax.legend(fontsize=8)
    fig.suptitle('Figure11 diagnostic: prescribed localization at opening / ell0 = 0.01024')
    fig.supxlabel('Same finite law, printed benchmark flow, centered EG pressure and Q2 displacement; all six cases pass mass/work and opening-volume audits.\n'
        'Localization, prescribed damage support and discrete outer truncation change together. Source geometry and full aperture sweep remain unresolved.', fontsize=8)
    fig.savefig(pdf)
    plt.close(fig)
    for name in ['orientation-localization-volume-verification', 'orientation-localization-domain-audit']:
        path = root/(name+'.json')
        bindings[str(path)] = digest(path)
    receipt.write_text(json.dumps(dict(scope='Audited prescribed-geometry sensitivity at one aperture; no source-geometry identification, isolated node-placement estimate or full Figure11 reproduction',
        records=records, source_sha256=bindings, artifact=str(pdf), artifact_sha256=digest(pdf),
        driver_sha256=digest(__file__)), indent=2)+'\n')
    print(pdf)


if __name__ == '__main__':
    main()
