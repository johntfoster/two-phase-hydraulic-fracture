"""Plot the audited fixed-geometry merger startup mesh comparison."""
from pathlib import Path
import hashlib
import json

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import NullLocator


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    evidence = Path('validation/evidence/reference-model')
    source = evidence/'merger-fixed-seed-three-mesh-startup.json'
    data = json.loads(source.read_text())
    assert all(digest(Path(p)) == sha for p, sha in data['source_sha256'].items())
    cases = data['cases']
    assert len(cases) == 3 and all(c['final_time'] == .001 and c['seed_half_width'] == 1 for c in cases)
    path = Path('build/reference-model/wilson-landis/figure-09-fixed-seed-startup-refinement-labeled.pdf')
    receipt = evidence/(path.stem+'.json')
    assert not path.exists() and not receipt.exists()
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.6), layout='constrained')
    spacing = [c['spacing'] for c in cases]
    axes[0].plot(spacing, [c['inlet_pressure_over_sigma0'] for c in cases], 'o-')
    axes[0].set(xlabel=r'Mesh spacing $h/\ell_0$', ylabel=r'Inlet $p/\sigma_0$',
                title='(a) Point-source pressure', xscale='log')
    axes[0].invert_xaxis()
    axes[0].set_xticks(spacing, [str(h) for h in spacing])
    axes[0].xaxis.set_minor_locator(NullLocator())
    for c in cases:
        traces = [r for r in c['pressure_traces'] if r['position'][0] <= 20]
        axes[1].plot([r['position'][0] for r in traces],
                     [r['arithmetic_pressure_trace'] for r in traces], '.-', label=f"h={c['spacing']:g}")
    axes[1].set(xlabel=r'Position $x/\ell_0$ on $y=0$', ylabel=r'Pressure $p/\sigma_0$',
                title='(b) Common-position EG traces')
    axes[1].axhline(0, color='0.6', lw=.6)
    axes[1].legend()
    axes[2].plot(spacing, [2*c['half_opening'] for c in cases], 'o-')
    axes[2].set(xlabel=r'Mesh spacing $h/\ell_0$', ylabel=r'Full opening $2u_y(0,1)/\ell_0$',
                title='(c) Fixed-position opening', xscale='log')
    axes[2].invert_xaxis()
    axes[2].set_xticks(spacing, [str(h) for h in spacing])
    axes[2].xaxis.set_minor_locator(NullLocator())
    axes[2].ticklabel_format(axis='y', style='sci', scilimits=(0, 0))
    for ax in axes:
        ax.grid(alpha=.2)
    fig.suptitle('Figure 9 diagnostic: fixed-seed merger startup at injected volume 0.001', fontsize=13)
    fig.supxlabel('Same finite solid law, printed flux-gradient benchmark, centered EG pressure, Q2 displacement and seed half-width 1.\n'
                  'All three runs pass mass/work and sampled pore audits. Point pressure is unconverged; opening is nonmonotonic.\n'
                  'Startup comparison only; this page does not reproduce the published merger curve.', fontsize=9)
    fig.savefig(path)
    plt.close(fig)
    result = dict(scope='Audited same-time, fixed-seed startup mesh diagnostic; no asymptotic convergence or source agreement claim',
        artifact=str(path), artifact_sha256=digest(path), source_sha256={str(source):digest(source),
        str(Path(__file__)):digest(Path(__file__))}, adjacent_changes=data['adjacent_changes'])
    receipt.write_text(json.dumps(result, indent=2)+'\n')
    print(path)


if __name__ == '__main__':
    main()
