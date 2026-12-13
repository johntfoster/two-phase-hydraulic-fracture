"""Label the evolving-damage reservoir prerequisite and toughness sensitivity."""
from pathlib import Path
import hashlib
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def main():
    root = Path('validation/evidence/reference-model')
    names = ['consolidation-eg-evolving-n400-t80-Gc0p0001',
             'consolidation-eg-evolving-n400-t80-Gc1em08']
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.8), layout='constrained')
    hashes, summary = {}, []
    for index, name in enumerate(names):
        file = root/(name+'.json')
        check = root/(name+'-damage-KKT.json')
        run, audit = json.loads(file.read_text()), json.loads(check.read_text())
        assert run['exit_code'] == 0 and run['files_unchanged'] and audit['passed']
        assert audit['sha256'][str(file)] == hashlib.sha256(file.read_bytes()).hexdigest()
        hashes.update({str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in (file, check)})
        records = run['records']
        tau = [r['tau'] for r in records]
        for ax, key in zip(axes, ('settlement', 'pressure')):
            ax.semilogx(tau, [r[key] for r in records], label=f"Evolving damage, constituent Gc={run['parameters']['toughness']:g}")
            if index == 0:
                ax.semilogx(tau, [r['reference_'+key] for r in records], 'k--', label='Intact Biot series')
        summary.append(dict(case=name,
            maximum_series_differences={key: max(abs(r[key]-r['reference_'+key]) for r in records) for key in ('settlement', 'pressure')},
            maximum_water_mass_defect=run['maximum_global_water_mass_defect'],
            maximum_damage_growth=run['maximum_damage_growth'],
            free_damage_vertices=audit['free_vertices']))
    for ax, label, panel in zip(axes, ('$u(0)/u_*$', '$p(L)/p_0$'), ('c', 'd')):
        ax.set(xlabel='$\\tau=ct/(4L^2)$', ylabel=label,
               title=f'Figure 4({panel}): evolving-damage diagnostic')
        ax.grid(alpha=.2)
        ax.legend(fontsize=7)
    fig.suptitle('Figure 4 prerequisite: damage equation solved with irreversibility')
    fig.supxlabel('400 cells, 80 time steps, p0/G=1e-4. Condensed reservoir; explicitly compressible water; legacy deviatoric flow.\nToughness is unreported source data: this is a sensitivity, not matched reproduction. No resolved damage growth in these compressive cases.', fontsize=8)
    artifact = Path('build/reference-model/wilson-landis/figure-04-evolving-damage-diagnostic-labeled.pdf')
    fig.savefig(artifact)
    plt.close(fig)
    result = dict(scope='Solid-side evolving damage and constituent toughness sensitivity; explicit negative-X reservoir remains open',
                  cases=summary, source_sha256=hashes,
                  artifacts={str(artifact): hashlib.sha256(artifact.read_bytes()).hexdigest()},
                  driver_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (root/'figure-04-evolving-damage-diagnostic-labeled.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
