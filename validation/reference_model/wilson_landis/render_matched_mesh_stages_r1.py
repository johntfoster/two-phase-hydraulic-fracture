"""Render the two qualified early stages, with no fitted convergence curve."""
from pathlib import Path
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from verify_kgd_bracket_prefix import checked, sha

source = Path('validation/evidence/reference-model/KGD-matched-mesh-two-stage-summary-r1.json')
result = checked(source)
assert result['passed'] and len(result['records']) == 2
out = Path('build/reference-model/wilson-landis/KGD-matched-mesh-two-stage-r1')
assert not out.with_suffix('.pdf').exists()
fig, axes = plt.subplots(1, 2, figsize=(10, 4.4), layout='constrained')
volumes = [r['normalized_volume'] for r in result['records']]
for key, label, marker, color in [('coarse', r'$h/\ell_0=0.5$', 's', '#b34d21'),
                                  ('fine', r'$h/\ell_0=0.2$', 'o', '#155c91')]:
    for ax, quantity in zip(axes, ['pressure', 'damage_energy_per_contour_length']):
        ax.scatter(volumes, [r[key + '_' + quantity] for r in result['records']],
                   label=label, marker=marker, color=color, s=50)
for ax in axes:
    ax.set_xlabel(r'Normalized injected volume $V/V_0$')
    ax.set_xticks(volumes, ['0.09002', '0.15002'])
    ax.set_xlim(0.075, 0.165)
    ax.grid(alpha=0.25)
    ax.legend()
axes[0].set_ylabel(r'Inlet pressure $p/\sigma_0$')
axes[0].set_title('(a) Matched loading histories')
axes[1].set_ylabel(r'Damage energy / ($G_c$ contour length)')
axes[1].set_title('(b) Stored damage energy')
fig.suptitle('Early KGD mesh sensitivity: two stages, two meshes')
for extension in ['pdf', 'png']:
    fig.savefig(out.with_suffix('.' + extension), dpi=180)
plt.close(fig)
receipt = Path('validation/evidence/reference-model/KGD-matched-mesh-two-stage-render-r1.json')
assert not receipt.exists()
receipt.write_text(json.dumps(dict(scope=__doc__, passed=True,
    full_KGD_validation=False, physical_opening_resolution=False,
    convergence_rate=False, manuscript_changed=False,
    bindings={str(p): sha(p) for p in [Path(__file__), source,
        out.with_suffix('.pdf'), out.with_suffix('.png')]}), indent=2) + '\n')
print(receipt)
