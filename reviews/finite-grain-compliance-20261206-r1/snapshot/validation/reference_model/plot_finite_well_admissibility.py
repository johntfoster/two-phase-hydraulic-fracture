"""Plot all-saved-state volume/face/corner margins for the six mesh cases."""
from pathlib import Path
import hashlib
import json

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    source = Path('validation/evidence/reference-model/finite-well-six-cases-all-state-admissibility.json')
    data = json.loads(source.read_text())
    for path, sha in data['implementation_sha256'].items():
        assert digest(path) == sha
    fig, axes = plt.subplots(2, 2, figsize=(10, 7), layout='constrained')
    minima = {}
    assert len(data['cases']) == 6
    for case in data['cases']:
        assert case['sampled_admissibility_passed'] and case['states'] == 321
        for path, sha in case['source_sha256'].items():
            assert digest(path) == sha
        p = json.loads(Path('validation/evidence/reference-model', case['case']+'.json').read_text())['parameters']
        row = 1 if p['gas'] else 0
        times = [h['time'] for h in case['history']]
        pore = [min(v['pore_fraction'] for v in h['minimum_pore_by_entity'].values()) for h in case['history']]
        J = [min(h['minimum_J_by_entity'].values()) for h in case['history']]
        axes[row, 0].plot(times, pore, label=f"n={p['cells']}")
        axes[row, 1].plot(times, J, label=f"n={p['cells']}")
        minima[case['case']] = dict(minimum_pore_fraction=min(pore), minimum_J=min(J))
    for row, kind in enumerate(['Water', 'Gas-water']):
        for column, quantity in enumerate(['Pore fraction', 'Deformation determinant J']):
            axes[row, column].set(title=f'({"abcd"[2*row+column]}) '+kind,
                xlabel='Time', ylabel='Minimum sampled '+quantity.lower())
            axes[row, column].grid(alpha=.2)
            axes[row, column].legend(fontsize=8)
    fig.suptitle('Finite-well fracture: sampled physical margins on three meshes')
    fig.supxlabel('Every saved state; 9 volume, 12 one-sided face and 4 corner samples per cell. Both constituent mineral laws retained.\n'
        'Positive values at these samples do not certify positivity between samples or establish fracture convergence.', fontsize=9)
    pdf = Path('build/reference-model/finite-well-six-case-admissibility.pdf')
    receipt = Path('validation/evidence/reference-model/finite-well-six-case-admissibility.json')
    assert not pdf.exists() and not receipt.exists()
    fig.savefig(pdf)
    plt.close(fig)
    receipt.write_text(json.dumps(dict(scope='All-saved-state sampled physical margins, separate from conservation and mesh/time convergence',
        minima=minima, artifact=str(pdf), artifact_sha256=digest(pdf),
        source_sha256={str(source):digest(source), str(Path(__file__)):digest(__file__)}), indent=2)+'\n')
    print(pdf)


if __name__ == '__main__':
    main()
