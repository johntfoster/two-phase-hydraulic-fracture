"""Labeled diagnostic phase profiles; shaded opening candidates are unaccepted."""
from pathlib import Path
import argparse
import hashlib
import json

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('profiles'); parser.add_argument('--name', required=True); args = parser.parse_args()
    source = Path('validation/evidence/reference-model')/(args.profiles+'.json'); data = json.loads(source.read_text())
    records = [r for r in data['records'] if r.get('interval_kind') == 'sampling_window']
    paths = [Path(__file__), source]; outputs = []
    for index, record in enumerate(records):
        pdf = Path('build/reference-model')/(args.name+f'-section{index+1}.pdf'); assert not pdf.exists()
        png = pdf.with_suffix('.png'); assert not png.exists()
        fig, axes = plt.subplots(1, 3, figsize=(12, 3.8), constrained_layout=True)
        profile = record['profile']
        matching = [r for r in data['records'] if r['time'] == record['time'] and r['reference_station'] == record['reference_station'] and r['interval_kind'] == 'candidate_opening']
        for i, phase in enumerate(data['phases']):
            color = 'tab:blue' if phase == 'w' else 'tab:orange'
            for j, traces in enumerate(profile['one_sided_traces']):
                cell = traces['cell']
                samples = [traces['lower']]+[s for s in profile['samples'] if s['cell'] == cell]+[traces['upper']]
                samples.sort(key=lambda s: s['coordinate'])
                for ax, key in zip(axes, ['intrinsic_velocity', 'relative_volume_flux', 'physical_shear_heating']):
                    ax.plot([s['coordinate'] for s in samples], [s[key][i] for s in samples], color=color, lw=1.3, label=phase if j == 0 else None)
        for ax, label, panel in zip(axes, ['Intrinsic along-crack velocity', 'Solid-relative phase volume flux', 'Intrinsic shear heating per current volume'], ['(a)', '(b)', '(c)']):
            if matching:
                low, high = matching[0]['profile']['geometry']['opening_interval']
                ax.axvspan(low, high, color='grey', alpha=.2, label='Fitted opening candidate')
            ax.set_xlabel('Current normal coordinate'); ax.set_ylabel(label)
            ax.set_title(panel, loc='left'); ax.grid(alpha=.2)
        axes[0].legend(fontsize=8)
        distance=record.get('own_tip_distance')
        tip_label=f"; current distance behind own tip={distance['measured_current_distance']:g}" if distance else ''
        unit_label='physical viscosity; fields nondimensional' if data.get('viscosity_units')=='nondimensional_from_explicit_physical_Pa_s' else 'viscosity in verification units'
        fig.suptitle(f"Diagnostic section at reference x={record['reference_station']:g}, t={record['time']:g}{tip_label}\nOpening sides unaccepted; {unit_label}", fontsize=10)
        fig.savefig(pdf); fig.savefig(png, dpi=160); plt.close(fig)
        paths += [pdf, png]; outputs.append(str(pdf))
    receipt = Path('validation/evidence/reference-model')/(args.name+'.json'); assert not receipt.exists()
    receipt.write_text(json.dumps(dict(scope=__doc__, figures=outputs, physical_viscosity_opening_range_established=False,
        bindings={str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}), indent=2)+'\n'); print(outputs)


if __name__ == '__main__':
    main()
