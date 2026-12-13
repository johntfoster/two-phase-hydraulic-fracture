"""Plot audited finite-channel orientation and length sensitivity."""
from pathlib import Path
import argparse
import hashlib
import json

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('cases', nargs='+')
    parser.add_argument('--name', default='figure-11-orientation-length-diagnostic-labeled')
    args = parser.parse_args()
    evidence = Path('validation/evidence/reference-model')
    records = []
    for name in args.cases:
        receipt = evidence/(name+'.json')
        audit_path = evidence/(name+'-mass-work.json')
        run, audit = json.loads(receipt.read_text()), json.loads(audit_path.read_text())
        assert run['exit_code'] == 0 and run['library_unchanged_during_run']
        assert audit['receipt_sha256'] == hashlib.sha256(receipt.read_bytes()).hexdigest()
        p = run['parameters']
        records.append(dict(case=name, angle=p['angle_degrees'], length=p['length'],
                            opening=p['opening'], spacing=p['spacing'], half_width=p['half_width'],
                            normalized_flow=run['mean_reference_flow']/(p['opening']**3/12),
                            maximum_cell_mass_rate_defect=audit['maximum_cell_mass_rate_defect'],
                            relative_energy_balance_defect=audit['relative_energy_balance_defect'],
                            receipt_sha256=hashlib.sha256(receipt.read_bytes()).hexdigest(),
                            audit_sha256=hashlib.sha256(audit_path.read_bytes()).hexdigest()))
    assert len({(r['opening'], r['spacing'], r['half_width']) for r in records}) == 1
    fig, axes = plt.subplots(1, 2, figsize=(10, 4), layout='constrained')
    changes = []
    for angle in sorted({r['angle'] for r in records}):
        rows = sorted((r for r in records if r['angle']==angle), key=lambda r:r['length'])
        assert len(rows) >= 2
        axes[0].plot([r['length'] for r in rows], [r['normalized_flow'] for r in rows], 'o-', label=f'{angle:.2f}°')
        axes[1].plot([angle,angle], [100*(r['normalized_flow']-1) for r in (rows[0],rows[-1])], '-k', alpha=.4)
        axes[1].plot(angle, 100*(rows[0]['normalized_flow']-1), 's', color='tab:orange')
        axes[1].plot(angle, 100*(rows[-1]['normalized_flow']-1), 'o', color='tab:blue')
        changes.append(dict(angle=angle, short_length=rows[0]['length'], long_length=rows[-1]['length'],
                            relative_flow_change=rows[-1]['normalized_flow']/rows[0]['normalized_flow']-1,
                            long_channel_difference_from_Poiseuille=rows[-1]['normalized_flow']-1))
    axes[1].plot([], [], 's', color='tab:orange', label='Shorter channel')
    axes[1].plot([], [], 'o', color='tab:blue', label='Longer channel')
    axes[0].axhline(1, color='k', ls='--', label='Poiseuille reference')
    axes[1].axhline(0, color='k', ls='--')
    axes[0].set(title='Figure 11 diagnostic: channel length', xlabel='Reference channel length / ℓ₀', ylabel='Flow / (a³ |∂p| / 12μ)')
    axes[1].set(title='Orientation error at the two lengths', xlabel='Lattice angle (degrees)', ylabel='Signed difference from Poiseuille (%)')
    for ax in axes:
        ax.grid(alpha=.2);ax.legend(fontsize=8)
    first=records[0]
    fig.suptitle(f'Active finite material, EG pressure, Q2 displacement; a/ℓ₀={first["opening"]:g}, h/ℓ₀={first["spacing"]:g}')
    fig.supxlabel('Named legacy flow and corner-aperture estimate. Finite reservoirs; wall distance and mesh convergence remain open. This is not the full published sweep.',fontsize=8)
    target=Path('build/reference-model/wilson-landis')/(args.name+'.pdf')
    fig.savefig(target);plt.close(fig)
    result=dict(scope='Audited orientation/finite-channel sensitivity at one opening; no complete source-figure agreement claim',
                records=records, length_changes=changes, artifact=str(target),
                artifact_sha256=hashlib.sha256(target.read_bytes()).hexdigest(),
                driver_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (evidence/(args.name+'.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(changes,indent=2))


if __name__=='__main__':main()
