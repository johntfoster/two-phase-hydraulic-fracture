"""Label the completed, sampled-admissible Lobatto7 mechanical peak control."""
from pathlib import Path
import argparse
import hashlib
import json

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--name', default='figure-05-positive-peak-boundary-corrected-labeled')
    args = parser.parse_args()
    root = Path('validation/evidence/reference-model')
    names = ['figure5-a5-h0p2-lobatto7-prefix-t0p25', 'figure5-a5-h0p2-lobatto7-through-peak']
    bindings, rows, frames = {}, [], []
    parameters = None
    for name in names:
        receipt, diagnostic = root/(name+'.json'), root/(name+'-mechanical-admissibility-all-states.json')
        run, check = [json.loads(p.read_text()) for p in [receipt, diagnostic]]
        assert run['exit_code'] == 0 and run['library_unchanged_during_run'] and run['driver_unchanged_during_run']
        assert check['all_saved_accepted_states_included'] and check['sampled_pore_admissibility_passed']
        assert check['sha256'][str(receipt)] == digest(receipt)
        assert all(digest(p) == h for p, h in check['sha256'].items())
        for path in [receipt, diagnostic]:
            bindings[str(path)] = digest(path)
        if rows:
            assert abs(float(rows[-1]['time'])-float(run['history'][0]['time'])) < 1e-12
        rows += run['history'][1:] if rows else run['history']
        frames += check['history'][1:] if frames else check['history']
        parameters = run['parameters']
    statefile = Path('.agent-runtime/figure5-a5-h0p2-lobatto7-through-peak-state.json')
    state = json.loads(statefile.read_text())
    assert state['status'] == 'completed_sampled_admissible_control'
    assert state['restart_field_continuity_defect'] < 1e-10
    assert state['numerical_pressure_reversal_with_damage_growth']
    bindings[str(statefile)] = digest(statefile)
    t = np.array([float(r['time']) for r in rows])
    pressure = np.array([float(r['pressure']) for r in rows])
    damage = np.array([float(r['propagation_damage']) for r in rows])
    assert len(t) == len(frames) and np.all(np.diff(t) > 0)
    peak = int(pressure.argmax())
    p = parameters
    E = 9*p['K']*p['G']/(3*p['K']+p['G'])
    nu = (3*p['K']-2*p['G'])/(2*(3*p['K']+p['G']))
    lefm = np.sqrt(E/(1-nu*nu)*p['Gc_reference']/(np.pi*p['half_length']))
    minimum = np.array([min(v['pore_fraction'] for v in frame['minimum_pore_by_entity'].values()) for frame in frames])
    assert minimum.min() > 0 and 0 < peak < len(t)-1 and damage[-1] > damage[0]+.02
    fig, axes = plt.subplots(1, 3, figsize=(13, 4.6), layout='constrained')
    axes[0].plot(t, pressure/lefm, label='Finite-law Lobatto7 control')
    axes[0].axhline(1, color='k', ls='--', label='Published LEFM reference, Eq. (4.10)')
    axes[0].plot(t[peak], pressure[peak]/lefm, 'rx', ms=8)
    axes[0].set(ylabel='Pressure / LEFM critical pressure', title='(a) Pressure reversal')
    axes[0].legend(fontsize=7)
    axes[1].plot(t, damage)
    axes[1].axvline(t[peak], color='r', ls=':', lw=1)
    axes[1].set(ylabel='Damage at fixed propagation probe', title='(b) Damage growth')
    axes[2].plot(t, minimum*1e3)
    axes[2].axhline(0, color='k', lw=.8)
    axes[2].set(ylabel=r'Minimum sampled pore fraction $\times10^3$', title='(c) Physical domain at saved states')
    for ax in axes:
        ax.set_xlabel('Opening-control load')
        ax.grid(alpha=.2)
    fig.suptitle('Figure 5 verification control: a/ell0 = 5, h/ell0 = 0.2, Lobatto7')
    fig.supxlabel('Uniform-pressure mechanical fixture; Q2 displacement; no fluid transport solve. All saved volume/face/corner samples are positive.\n'
        f'B0={p["intact_B"]}; {p["outer_boundary"]}, extent/ell0={p["radius"]}; published circular DtN remains unmatched.\n'
        'No retained digitized marker at a/ell0=5; this is an LEFM comparison. Quadrature, mesh, boundary and load-step convergence remain open.', fontsize=7)
    artifact = Path('build/reference-model/wilson-landis')/(args.name+'.pdf')
    target = root/(args.name+'.json')
    assert not artifact.exists() and not target.exists()
    fig.savefig(artifact)
    plt.close(fig)
    bindings[str(Path(__file__))] = digest(__file__)
    target.write_text(json.dumps(dict(scope='One completed sampled-admissible numerical pressure peak '
        'and damage-growth control; not a resolved critical-pressure curve or full Figure5 reproduction',
        parameters=parameters, peak_time=float(t[peak]), peak_pressure=float(pressure[peak]),
        peak_neighbor_times=[float(t[peak-1]), float(t[peak+1])], lefm_pressure=float(lefm),
        relative_peak_difference_from_lefm=float(pressure[peak]/lefm-1), final_time=float(t[-1]),
        final_probe_damage=float(damage[-1]), minimum_sampled_pore_fraction=float(minimum.min()),
        source_sha256=bindings, artifact=str(artifact), artifact_sha256=digest(artifact)), indent=2)+'\n')
    print(target)


if __name__ == '__main__':
    main()
