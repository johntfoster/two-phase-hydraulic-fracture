"""Plot material tip advance separately from current solid advection.

These straight-ridge diagnostics retain their damage-threshold sensitivity.
They do not establish physical wall identification or opening resolution.
"""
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
    parser.add_argument('--tips', required=True)
    parser.add_argument('--control', required=True)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    tip_path, control_path = [E/(v+'.json') for v in [args.tips, args.control]]
    tips, control = [json.loads(p.read_text()) for p in [tip_path, control_path]]
    assert control['completed_reference_history_exactly_reproduced']
    assert tips['accepted_history_snapshot'] and not tips['full_physics_acceptance_verified']
    assert control['bindings'][next(k for k in control['bindings'] if k.endswith('measure_accepted_history_straight_tips_r3.py'))] == tips['bindings'][next(k for k in tips['bindings'] if k.endswith('measure_accepted_history_straight_tips_r3.py'))]
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    for record in [tips, control]:
        for path, digest in record['bindings'].items():
            assert sha(path) == digest, path
    run_path = E/(tips['case']+'.json')
    run = json.loads(run_path.read_text())
    units = run['parameters']['unit_scales_SI']
    L, T = units['length'], units['time']
    times = np.array([row['time'] for row in tips['history']])*T*1000
    pdf = Path('build/reference-model')/(args.name+'.pdf')
    png = pdf.with_suffix('.png')
    output = E/(args.name+'.json')
    assert not pdf.exists() and not png.exists() and not output.exists()
    fig, axes = plt.subplots(1, 2, figsize=(10.4, 4.4))
    final = []
    for threshold, color, style in [(.25, '#377eb8', '--'), (.5, '#111111', '-'), (.75, '#d95f02', ':')]:
        rows = [next(r for r in h['thresholds'] if r['threshold'] == threshold) for h in tips['history']]
        advance = np.array([r['reference_tip_growth'][1] for r in rows])*L*1000
        advection = np.array([r['tip_advection'][1] for r in rows])*L*1e6
        label = f'Damage threshold {threshold:g}'
        axes[0].plot(times, advance, color=color, linestyle=style, label=label)
        axes[1].plot(times, advection, color=color, linestyle=style, label=label)
        final.append(dict(threshold=threshold, right_reference_advance_m=float(advance[-1]/1000),
                          right_tip_advection_m=float(advection[-1]/1e6)))
    axes[0].set(title='(a) Material crack-tip advance', ylabel='Right-tip reference advance (mm)')
    axes[1].set(title='(b) Solid displacement at the tip', ylabel='Current position − reference position (µm)')
    for axis in axes:
        axis.set_xlabel('Time (ms)')
        axis.grid(alpha=.25)
    axes[0].legend(loc='upper left', fontsize=8)
    fig.suptitle('Physical-compliance water crack: accepted snapshot diagnostics', fontsize=12)
    fig.text(.5, .025, 'Opening resolution and closed-work acceptance remain outstanding.', ha='center', fontsize=9)
    fig.tight_layout(rect=(0, .055, 1, .94))
    fig.savefig(pdf)
    fig.savefig(png, dpi=160)
    plt.close(fig)
    paths = [Path(__file__), tip_path, control_path, run_path, pdf, png]
    result = dict(scope=__doc__, case=tips['case'], plotted_states=len(times),
                  final_time_s=float(times[-1]/1000), final_threshold_measurements=final,
                  full_physics_acceptance_verified=False, physical_opening_resolution_verified=False,
                  pdf=str(pdf), png=str(png), bindings={str(p): sha(p) for p in paths})
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(output, pdf, flush=True)


if __name__ == '__main__':
    main()
