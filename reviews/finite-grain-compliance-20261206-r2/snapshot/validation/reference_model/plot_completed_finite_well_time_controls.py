"""Completed fixed-source gas/water time controls with all-state pore checks."""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(); parser.add_argument('--name', required=True); args = parser.parse_args()
    E = Path('validation/evidence/reference-model'); output = E/(args.name+'.json')
    artifact = Path('build/reference-model')/(args.name+'.pdf')
    assert not output.exists() and not artifact.exists()
    margin_paths = [E/'finite-well-six-cases-all-state-admissibility.json', E/'finite-well-halfstep-all-state-admissibility-r1.json']
    margins = {}; bindings = {}
    for path in margin_paths:
        d = json.loads(path.read_text()); bindings[str(path)] = sha(path)
        assert all(sha(p) == h for p, h in d['implementation_sha256'].items())
        for c in d['cases']:
            assert c['sampled_admissibility_passed'] and all(sha(p) == h for p, h in c['source_sha256'].items())
            margins[c['case']] = c
    data = {}; records = []
    fig, axes = plt.subplots(3, 2, figsize=(11, 9), layout='constrained')
    for kind, color in [('water', 'C0'), ('gas-water', 'C1')]:
        path = E/f'finite-well-{kind}-n16-time-refinement-fixed-start.json'
        c = json.loads(path.read_text()); assert c['source_start_time'] == .01
        assert all(sha(v['path']) == v['sha256'] for v in c['audit_bindings'])
        assert sha(c['artifact']) == c['artifact_sha256']; bindings[str(path)] = sha(path)
        assert len(c['cases']) == 2
        histories = []; evidence = []
        for result, style in zip(c['cases'], ['--', '-']):
            name = result['case']; run_path = E/(name+'.json'); run = json.loads(run_path.read_text())
            assert run['exit_code'] == 0 and run['all_rank_library_bindings_validated'] and run['library_unchanged_during_run']
            assert run['library_sha256'] == c['common_library_sha256']
            bindings[str(run_path)] = sha(run_path)
            history = result['history']; t = np.array([r['time'] for r in history])
            values = {q: np.array([r[q] for r in history]) for q in ['inlet_water_pressure', 'maximum_damage_growth']}
            m = margins[name]; assert m['states'] == len(t) and abs(m['final_time']-3.2) < 1e-12
            label = f'{kind}, dt={result["parameters"]["dt"]:g}'
            axes[0, 0].plot(t, values['inlet_water_pressure'], style, color=color, label=label)
            axes[0, 1].plot(t, values['maximum_damage_growth'], style, color=color, label=label)
            pore = np.array([min(v['pore_fraction'] for v in r['minimum_pore_by_entity'].values()) for r in m['history']])
            assert pore.min() > 0
            mt = np.array([r['time'] for r in m['history']]); assert np.max(abs(t-mt)) < 1e-12
            axes[2, 0].plot(mt, pore, style, color=color, label=label)
            histories.append((t, values)); evidence.append(dict(case=name, MPI_ranks=run['parameters']['mpi_ranks'],
                saved_states=m['states'], minimum_sampled_pore_fraction=float(pore.min()),
                final_inlet_water_pressure=float(values['inlet_water_pressure'][-1]),
                final_damage_growth=float(values['maximum_damage_growth'][-1])))
        common = np.unique(np.r_[histories[0][0], histories[1][0]])
        common = common[common <= c['common_end_time']+1e-12]
        differences = {}
        for key, ax in [('inlet_water_pressure', axes[1, 0]), ('maximum_damage_growth', axes[1, 1])]:
            coarse = np.interp(common, histories[0][0], histories[0][1][key]); fine = np.interp(common, histories[1][0], histories[1][1][key])
            error = (fine-coarse)/max(abs(coarse))
            ax.plot(common, 100*error, color=color, label=kind)
            differences[key] = dict(relative_endpoint_difference=float(fine[-1]/coarse[-1]-1),
                maximum_difference_over_coarse_peak=float(np.max(abs(error))))
        data[kind] = evidence; records.append(dict(kind=kind, trajectories=evidence, differences=differences))
    gas_effects = []
    x = np.arange(2); width = .32
    for i, (dt, color) in enumerate([(.01, 'C2'), (.005, 'C3')]):
        values = [100*(data['gas-water'][i][q]/data['water'][i][q]-1) for q in ['final_inlet_water_pressure', 'final_damage_growth']]
        axes[2, 1].bar(x+(i-.5)*width, values, width, label=f'dt={dt:g}', color=color)
        gas_effects.append(dict(dt=dt, source_pressure_change_percent=values[0], maximum_damage_growth_change_percent=values[1]))
    axes[2, 1].set_xticks(x, ['Source pressure', 'Damage growth']); axes[2, 1].axhline(0, color='k', lw=.7)
    settings = [('(a) Source-weighted water pressure', 'Pressure (code units)'), ('(b) Maximum damage increase', 'Damage increase'),
        ('(c) Pressure time-step sensitivity', '(fine - coarse) / coarse peak (%)'), ('(d) Damage time-step sensitivity', '(fine - coarse) / coarse peak (%)'),
        ('(e) Every saved sampled pore margin', 'Minimum sampled pore fraction'), ('(f) Resident-gas effect at final time', 'Gas case relative to water (%)')]
    for ax, (title, ylabel) in zip(axes.flat, settings):
        ax.set(title=title, ylabel=ylabel); ax.grid(alpha=.2)
    for ax in axes.flat[:-1]: ax.set_xlabel('Time')
    axes[0, 0].legend(fontsize=7); axes[1, 0].legend(fontsize=8); axes[2, 1].legend(fontsize=8)
    fig.suptitle('Completed n16 water/gas–water time controls')
    fig.supxlabel('Same finite law, intrinsic shear, parent EG/EV, fixed source support and source start 0.01; 0.0319 reference mass supplied.\n'
        'Time steps 0.01/0.005 use 4/2 MPI ranks and the same library. All 321/641 saved states pass sampled pore checks.\n'
        'Two temporal levels and changing rank counts do not establish asymptotic convergence; spatial gas effects remain unresolved.', fontsize=8)
    fig.savefig(artifact); plt.close(fig)
    bindings[str(Path(__file__))] = sha(__file__)
    output.write_text(json.dumps(dict(scope=__doc__, records=records, resident_gas_effects=gas_effects,
        common_library_sha256=c['common_library_sha256'], reference_mass_supply=.0319, source_start_time=.01,
        limitation='Same-source two-time-step sensitivity with 4/2 MPI ranks, not an isolated rank study or asymptotic time/mesh convergence; no Wilson-Landis figure-match claim.',
        bindings=bindings, artifact=str(artifact), artifact_sha256=sha(artifact)), indent=2)+'\n')
    print(output, gas_effects, flush=True)


if __name__ == '__main__':
    main()
