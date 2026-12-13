"""Static opening candidates versus actual current spacing; no propagation claim."""
from pathlib import Path
import argparse
import hashlib
import json

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np


def main():
    parser = argparse.ArgumentParser(description=__doc__); parser.add_argument('--name', required=True); args = parser.parse_args()
    E = Path('validation/evidence/reference-model'); output = E/(args.name+'.json'); assert not output.exists()
    paths = [Path(__file__)]; rows = []
    for n, suffix in [(8, ''), (16, ''), (32, ''), (48, ''), (64, '-via48'), (84, '-via64'), (126, '-via84'), (168, '-via126')]:
        prefix = f'static-preparation-normal{n}{suffix}'
        opening_path = E/(prefix+'-opening-r1.json')
        eq_path = E/(prefix+'-equilibrium-r1.json')
        audit_path = E/(prefix+f'-admissibility-r{2 if n == 8 else 1}.json')
        opening = json.loads(opening_path.read_text()); eq = json.loads(eq_path.read_text()); audit = json.loads(audit_path.read_text())
        assert eq['passed'] and eq['case'] == audit['case'] == opening['case']
        assert opening['static_preparation_measurement'] and len(opening['records']) == 1
        record = opening['records'][0]; state = audit['history'][-1]
        assert record['time'] == state['time'] == 1. and record['reference_station'] == 3.5
        if not audit['sampled_admissibility_passed']:
            endpoint_path = E/(prefix+'-endpoint-r1.json'); endpoint = json.loads(endpoint_path.read_text())
            assert endpoint['passed'] and endpoint['case'] == opening['case']; paths.append(endpoint_path)
        assert state['minimum_J'] > 0 and min(state['minimum_pore_by_entity'].values()) > 0
        geometry = record['candidate_opening_current_geometry']
        rows.append(dict(normal_cells_per_half=n, reference_core_spacing=.75/n,
            opening_candidate=record['primary_candidate']['opening'], candidate_range=record['candidate_opening_range'],
            current_spacing_maximum=geometry['current_spacing_maximum'], effective_current_elements=geometry['effective_current_elements'],
            intersecting_current_cells=geometry['intersecting_cells'], all_saved_preparation_states_admissible=audit['sampled_admissibility_passed'],
            terminal_equilibrium_sampled_admissibility_passed=True, physical_side_identification_accepted=False))
        paths += [opening_path, eq_path, audit_path]
    pdf = Path('build/reference-model')/(args.name+'.pdf'); png = pdf.with_suffix('.png')
    assert not pdf.exists() and not png.exists()
    n = np.array([r['normal_cells_per_half'] for r in rows]); reference = np.array([r['reference_core_spacing'] for r in rows])
    opening = np.array([r['opening_candidate'] for r in rows]); ranges = np.array([r['candidate_range'] for r in rows])
    current = np.array([r['current_spacing_maximum'] for r in rows]); count = np.array([r['effective_current_elements'] for r in rows])
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.8), constrained_layout=True)
    axes[0].semilogx(n, opening, 'o-'); axes[0].fill_between(n, ranges[:, 0], ranges[:, 1], alpha=.2)
    axes[0].set_ylabel('Fitted opening candidate'); axes[0].set_xlabel('Reference core cells per half-strip')
    axes[1].loglog(reference, current, 'o-', label='Measured current chord')
    axes[1].loglog(reference, reference, '--', label='Reference spacing')
    axes[1].set_xlabel('Reference normal spacing'); axes[1].set_ylabel('Maximum current normal chord'); axes[1].legend(fontsize=8)
    axes[2].semilogx(n, count, 'o-'); axes[2].axhline(8., ls='--', color='black', label='Required comparison target')
    axes[2].set_xlabel('Reference core cells per half-strip'); axes[2].set_ylabel('Effective current elements in candidate'); axes[2].legend(fontsize=8)
    for ax, title in zip(axes, ['(a)', '(b)', '(c)']): ax.set_title(title, loc='left'); ax.grid(alpha=.2)
    fig.suptitle('Zero-pressure static preparations: fitted sides unaccepted; propagation unresolved', fontsize=10)
    fig.savefig(pdf); fig.savefig(png, dpi=160); plt.close(fig); paths += [pdf, png]
    output.write_text(json.dumps(dict(scope=__doc__, records=rows, figure=str(pdf),
        reference_refinement_is_not_current_opening_resolution=True, physical_viscosity_opening_range_established=False,
        item9='outstanding', bindings={str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}), indent=2)+'\n'); print(output)


if __name__ == '__main__':
    main()
