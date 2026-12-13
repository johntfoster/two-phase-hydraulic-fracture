"""Labeled finite-grain capillary comparisons after all independent core gates."""
from pathlib import Path
import argparse
import hashlib
import json
import os
os.environ['OPENBLAS_NUM_THREADS'] = '1'
os.environ['OMP_NUM_THREADS'] = '1'
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from verify_core_flood import read


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name', required=True); args = parser.parse_args()
    E = Path('validation/evidence/reference-model'); output = E/(args.name+'.json')
    artifact = Path('build/reference-model')/(args.name+'.pdf')
    assert not output.exists() and not artifact.exists()
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    paths = [Path(__file__), Path(__file__).with_name('verify_core_flood.py')]
    cases = []; libraries = set()
    for n in [16, 32, 64]:
        case = f'finite-grain-capillary-matrix-n{n}-r1'
        run_path = E/(case+'.json'); audit_path = E/f'finite-grain-capillary-matrix-n{n}-audit-r1.json'
        material_path = E/f'finite-grain-capillary-matrix-n{n}-material-r1.json'
        run, audit, material = [json.loads(p.read_text()) for p in [run_path, audit_path, material_path]]
        assert run['exit_code'] == 0 and run['all_ranks_library_verified'] and audit['passed'] and material['passed']
        for record in [run, audit, material]:
            for p, h in record['bindings'].items(): assert sha(p) == h, p
        libraries.add(run['library_sha256']); assert run['parameters']['K_s'] == 25
        base = Path('build/reference-model')/case
        cases.append((n, read(base), audit, material))
        paths.extend([run_path, audit_path, material_path, base.with_suffix('.e'), base.with_suffix('.csv')])
    assert len(libraries) == 1
    reference_path = E/'finite-grain-capillary-reference-r1.json'
    time_path = E/'finite-grain-capillary-reference-time-r1.json'
    for path in [reference_path, time_path]:
        record = json.loads(path.read_text()); assert record['passed']
        for p, h in record['bindings'].items(): assert sha(p) == h, p
        paths.append(path)
    reference = json.loads(reference_path.read_text()); reference_artifact = Path(reference['artifact'])
    assert sha(reference_artifact) == reference['artifact_sha256']; paths.append(reference_artifact)
    with np.load(reference_artifact) as f:
        cells = int(f['cells']); xref = (np.arange(cells)+.5)/cells
        reference_arrays = {k: f[k].copy() for k in ['S', 'pw', 'qg', 'qw', 'times']}
    for key in cases[0][2]['errors_at_final_time']:
        errors = [c[2]['errors_at_final_time'][key] for c in cases]
        assert errors[2] < errors[1] < errors[0], key
    fig, axes = plt.subplots(2, 2, figsize=(10, 7), constrained_layout=True)
    a, b, c, d = axes.ravel()
    for n, (times, edges, state, rows), audit, material in cases:
        h = np.diff(edges, axis=1).ravel()
        xx = np.column_stack([edges, np.full(n, np.nan)]).ravel()
        color = None
        for ax, key in [(a, 'S'), (b, 'P')]:
            values = np.column_stack([state[key][-1, :, [0, -1]].T, np.full(n, np.nan)]).ravel()
            line, = ax.plot(xx, values, label=f'EG N={n}')
            color = line.get_color()
        means = np.sum(h[None, :]*(state['P'][:, :, 0]+state['P'][:, :, -1])/2, axis=1)
        d.plot(times, means, label=f'EG N={n}')
        if n == 64:
            xq = np.column_stack([edges[:, 0], edges.mean(axis=1), edges[:, 1]]).ravel()
            c.plot(xq, state['qg'][-1].ravel(), label='Gas, EG N=64')
            c.plot(xq, state['qw'][-1].ravel(), label='Water, EG N=64')
    a.plot(xref, reference_arrays['S'][:, -1], 'k--', label='Independent reference')
    b.plot(xref, reference_arrays['pw'][:, -1], 'k--', label='Independent reference')
    faces = np.linspace(0, 1, cells+1)
    c.plot(faces, reference_arrays['qg'][:, -1], 'k--', label='Independent reference')
    c.plot(faces, reference_arrays['qw'][:, -1], 'k--')
    d.plot(reference_arrays['times'], reference_arrays['pw'].mean(axis=0), 'k--', label='Independent reference')
    a.set(title='(a) Final gas saturation', xlabel='Position x', ylabel=r'$S_g$')
    b.set(title='(b) Final absolute water pressure', xlabel='Position x', ylabel=r'$\bar p_w$')
    c.set(title='(c) Final phase volume fluxes', xlabel='Position x', ylabel=r'$q_f$')
    d.set(title='(d) Inventory-determined pressure mean', xlabel='Time t', ylabel=r'$\langle\bar p_w\rangle$')
    for ax in axes.ravel(): ax.grid(alpha=.3); ax.legend(fontsize=8)
    fig.suptitle('Closed rigid core with finite mineral compliance; verification units')
    fig.savefig(artifact); plt.close(fig)
    result = dict(passed=True, scope=__doc__, cells=[16, 32, 64],
                  beta_s=.04, K_s=25, library_sha256=libraries.pop(),
                  joint_mesh_time_errors_decrease=True, isolated_spatial_order_verified=False,
                  records=[dict(cells=n, errors=audit['errors_at_final_time'],
                                phase_mass_defects=audit['phase_mass_defects'],
                                relative_work_defect=audit['maximum_relative_full_work_defect'],
                                relative_grain_remainder_correction=audit['maximum_relative_grain_remainder_correction'],
                                pore_bounds=material['current_pore_fraction_bounds_from_cell_load_extrema'])
                           for n, data, audit, material in cases],
                  compressible_fluid_EOS_verified=False, deforming_fracture_or_opening_verified=False,
                  artifact=str(artifact), artifact_sha256=sha(artifact),
                  bindings={str(p): sha(p) for p in paths})
    output.write_text(json.dumps(result, indent=2)+'\n'); print(output, flush=True)


if __name__ == '__main__':
    main()
