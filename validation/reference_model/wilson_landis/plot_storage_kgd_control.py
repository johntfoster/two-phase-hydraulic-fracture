"""Label the completed audited R400 storage control and its limited Figure 6 comparison."""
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
    case = 'kgd-printed-viscosity-R400-h0p5-stable-storage-control-t0p01'
    receipt, summary = [root/(case+s+'.json') for s in ['', '-fast-audit-summary']]
    run, check = [json.loads(p.read_text()) for p in [receipt, summary]]
    assert run['exit_code'] == 0 and check['passed']
    assert all(digest(p) == h for p, h in check['source_sha256'].items())
    massfile, porefile = [root/(case+s+'.json') for s in
        ['-fast-mass-power', '-fast-admissibility-all-states']]
    mass, pore = [json.loads(p.read_text()) for p in [massfile, porefile]]
    fields = output/(case+'.e')
    assert mass['execution_receipt_sha256'] == digest(receipt)
    assert mass['exodus_sha256'] == digest(fields) == pore['sha256'][str(fields)]
    assert pore['all_accepted_states_included'] and check['minimum_sampled_pore_fraction'] > 0
    p, rows = run['parameters'], run['history']
    volume = np.array([float(r['time']) for r in rows])*p['Q_full_per_unit_height']
    pressure = np.array([float(r['pressure_continuous'])+float(r['pressure_enrichment'])
        for r in rows])/p['sigma0']
    opening = 2*np.array([float(r['half_opening']) for r in rows])/p['ell0']
    assert abs(volume[-1]-.01) < 1e-12
    bindings = {str(f): digest(f) for f in [receipt, summary, massfile, porefile, fields]}
    fig, axes = plt.subplots(1, 3, figsize=(12.8, 4.9), layout='constrained')
    comparisons = {}
    for ax, quantity, values, ylabel in zip(axes[:2], ['pressure', 'opening'],
        [pressure, opening], [r'$p_{in}/\sigma_0$', r'$2u_y(0,h/2)/\ell_0$']):
        source = Path('references/data/wilson-landis-published-curves')/f'fig6-viscosity-{quantity}-8.csv'
        data = np.genfromtxt(source, delimiter=',', names=True)
        selected = data['volume'] <= .1+1e-12
        if quantity == 'pressure':
            # Rendered Figure6(d) ends at p/sigma0=0.6; near-origin
            # stroke intersections at that ceiling are censored.
            selected &= data['value']+data['half_stroke_width'] < .599
        ax.plot(data['volume'][selected], data['value'][selected], 'k--', label='Published n=8, digitized')
        ax.fill_between(data['volume'][selected], data['value'][selected]-data['half_stroke_width'][selected],
            data['value'][selected]+data['half_stroke_width'][selected], color='k', alpha=.12,
            label='Digitized stroke bounds')
        ax.plot(volume, values, '.-', ms=2, color='tab:blue', label='Audited finite-model prefix, R=400')
        assert data['volume'].min() <= volume[-1] <= data['volume'].max()
        target = float(np.interp(volume[-1], data['volume'], data['value']))
        stroke = float(np.interp(volume[-1], data['volume'], data['half_stroke_width']))
        comparisons[quantity] = dict(final_value=float(values[-1]), raw_digitized_stroke_center=target,
            raw_digitized_half_stroke_width=stroke,
            comparison_status='Startup plot footprint unresolved; no quantitative error score assigned',
            source_pressure_ceiling=.6 if quantity == 'pressure' else None)
        ax.set(xlabel='Normalized injected volume', ylabel=ylabel, xlim=(0, .1))
        ax.legend(fontsize=6.5)
        bindings[str(source)] = digest(source)
    axes[0].set_title('(a) Figure 6: inlet pressure')
    axes[0].text(.04, .94, 'Published startup pressure is clipped;\nno resolved source overlap at V=0.01',
        transform=axes[0].transAxes, va='top', fontsize=7)
    axes[1].set_title('(b) Figure 6: full seed-face opening')
    times = [h['time'] for h in pore['history']]
    minimum = [min(v['pore_fraction'] for v in h['minimum_pore_by_entity'].values()) for h in pore['history']]
    axes[2].plot(times, minimum, '.-', color='tab:green', ms=3)
    axes[2].set(xlabel='Normalized injected volume', ylabel='Minimum sampled pore fraction',
        title='(c) All saved volume/face/corner checks')
    for ax in axes:
        ax.grid(alpha=.2)
    fig.suptitle('Wilson–Landis Figure 6: audited printed-stress R400 prefix through volume 0.01')
    fig.supxlabel('Sole finite solid law; printed flux-gradient benchmark; centered EG pressure and Q2 displacement. h=0.5, R=400, n=8.\n'
        'Starts from audited fields at volume0.001 with fresh numerical history; no independent zero-start trajectory or full-range agreement claim.\n'
        'The published startup footprint is unresolved/clipped. No endpoint error score is assigned. Finite exterior and seed-face proxy remain explicit.', fontsize=7)
    artifact = output/'figure-06-storage-control-labeled.pdf'
    evidence = root/'figure-06-storage-control-labeled.json'
    fig.savefig(artifact)
    plt.close(fig)
    bindings[str(Path(__file__))] = digest(__file__)
    evidence.write_text(json.dumps(dict(scope='Completed and independently audited prefix to volume0.01; '
        'published startup unresolved/clipped, not a quantitative source comparison, full reproduction or convergence',
        case=case, final_volume=float(volume[-1]), comparisons=comparisons,
        minimum_sampled_pore_fraction=min(minimum), global_mass_defect=mass['maximum_global_mass_defect'],
        cell_mass_rate_defect=mass['maximum_element_mass_rate_defect'], artifact=str(artifact),
        artifact_sha256=digest(artifact), source_sha256=bindings), indent=2)+'\n')
    print(json.dumps(comparisons, indent=2))


if __name__ == '__main__':
    main()
