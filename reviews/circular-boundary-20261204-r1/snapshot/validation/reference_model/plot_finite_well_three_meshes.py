"""Report adjacent-mesh changes in the audited fixed-support water fixture."""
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
    source = root/'finite-well-water-three-mesh-sensitivity.json'
    data = json.loads(source.read_text())
    bindings = {str(source): digest(source)}
    for entry in data['audit_bindings']:
        assert digest(entry['path']) == entry['sha256']
        bindings[entry['path']] = entry['sha256']
    quantities = ['inlet_water_pressure', 'mean_water_pressure',
                  'normal_displacement_probe', 'maximum_damage_growth']
    titles = ['(a) Source-weighted water pressure', '(b) Mean water pressure',
              '(c) Normal displacement at (3, 3.5)', '(d) Maximum damage increase']
    fig, axes = plt.subplots(2, 2, figsize=(10, 7.2), layout='constrained')
    previous, changes = None, []
    audit_summary = []
    for record, expected_cells in zip(data['cases'], [8, 16, 32]):
        assert record['parameters']['cells'] == expected_cells
        receipt = root/(record['case']+'.json')
        fields = Path('build/reference-model')/(record['case']+'.e')
        assert digest(receipt) == record['execution_receipt_sha256']
        assert digest(fields) == record['exodus_sha256']
        bindings[str(receipt)] = digest(receipt)
        bindings[str(fields)] = digest(fields)
        audit = json.loads((root/(record['case']+'-mass.json')).read_text())['cases'][0]
        assert audit['execution_exit_code'] == 0
        assert audit['steps'] == 320 and abs(audit['final_time']-3.2) < 1e-12
        assert audit['library_sha256'] == data['common_library_sha256']
        rows = record['history']
        time = np.array([r['time'] for r in rows])
        values = {key: np.array([r[key] for r in rows]) for key in quantities}
        for ax, key in zip(axes.flat, quantities):
            ax.plot(time, values[key], label=f'{expected_cells} cells per side')
        if previous is not None:
            metrics = {}
            for key in quantities:
                coarse = np.interp(time, previous['time'], previous['values'][key])
                delta = values[key]-coarse
                metrics[key] = dict(final_value=float(values[key][-1]), coarse_final=float(coarse[-1]),
                    final_relative_change=float(delta[-1]/coarse[-1]),
                    maximum_absolute_change=float(abs(delta).max()),
                    maximum_change_over_coarse_peak=float(abs(delta).max()/abs(coarse).max()))
            changes.append(dict(coarse_cells=previous['cells'], fine_cells=expected_cells, metrics=metrics))
        previous = dict(cells=expected_cells, time=time, values=values)
        audit_summary.append(dict(case=record['case'],
            maximum_global_phase_mass_defect=max(audit['global_phase_mass_defects'].values()),
            maximum_cell_phase_mass_rate_defect=max(audit['maximum_element_phase_mass_rate_defects'].values())))
    assert len(audit_summary) == 3
    for ax, title in zip(axes.flat, titles):
        ax.set(title=title, xlabel='Time')
        ax.legend(fontsize=8)
        ax.grid(alpha=.2)
    fine = changes[-1]['metrics']
    fig.suptitle('Intrinsic-flow water fracture: three meshes with the same finite-size source')
    fig.supxlabel('All 320-step trajectories pass independent phase and cell mass ledgers; fixed support and time step.\n'
        f'16 to 32: final source pressure {100*fine["inlet_water_pressure"]["final_relative_change"]:+.2f}%, '
        f'damage increase {100*fine["maximum_damage_growth"]["final_relative_change"]:+.2f}%. '
        'Displacement is nonmonotonic; asymptotic convergence is unproved.', fontsize=8)
    artifact = Path('build/reference-model/finite-well-water-three-mesh-adjacent-changes.pdf')
    assert not artifact.exists(), 'Preserve the previous artifact before rerunning.'
    fig.savefig(artifact)
    plt.close(fig)
    result = dict(scope='Audited water-only fixed-support spatial sensitivity, not a Wilson-Landis comparison or proof of physical/mesh convergence',
        adjacent_mesh_changes=changes, mass_audits=audit_summary,
        common_library_sha256=data['common_library_sha256'],
        source_sha256=dict(bindings, **{str(Path(__file__)): digest(__file__)}),
        artifact=str(artifact), artifact_sha256=digest(artifact))
    output = root/'finite-well-water-three-mesh-adjacent-changes.json'
    assert not output.exists()
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(changes, indent=2))


if __name__ == '__main__':
    main()
