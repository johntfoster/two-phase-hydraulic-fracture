"""Receipt-bound Figure5 peak controls, with actual boundaries and source markers."""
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
    artifact = Path('build/reference-model/wilson-landis')/(args.name+'.pdf')
    assert not output.exists() and not artifact.exists()
    source = Path('references/data/wilson-landis-published-curves/fig5-onset.csv')
    pdf = Path('references/pdfs/wilson-landis-2016-phase-field-modeling-hydraulic-fracture-journal.pdf')
    published = np.genfromtxt(source, names=True, delimiter=',')
    bindings = {str(source): sha(source), str(pdf): sha(pdf)}
    groups = [('a5 L7', ['figure5-a5-h0p2-lobatto7-prefix-t0p25', 'figure5-a5-h0p2-lobatto7-through-peak']),
              ('a5 L9', ['figure5-a5-h0p2-lobatto9-prefix-t0p25', 'figure5-a5-h0p2-lobatto9-through-peak']),
              ('a10 L7', ['figure5-a10-h0p2-lobatto7-stable-storage-through-peak'])]
    records = []; histories = {}
    for label, names in groups:
        history = []; margins = []; libraries = []
        for name in names:
            rp, ap = E/(name+'.json'), E/(name+'-mechanical-admissibility-all-states.json')
            run, audit = json.loads(rp.read_text()), json.loads(ap.read_text())
            assert run['exit_code'] == 0 and run['library_unchanged_during_run'] and run['driver_unchanged_during_run']
            assert audit['all_saved_accepted_states_included'] and audit['sampled_pore_admissibility_passed']
            assert all(sha(p) == h for p, h in audit['sha256'].items())
            assert audit['sha256'][str(rp)] == sha(rp)
            bindings.update({str(rp): sha(rp), str(ap): sha(ap)})
            p = run['parameters']; assert p['outer_boundary'] == 'clamped finite square quarter domain'
            if history:
                assert abs(float(history[-1]['time'])-float(run['history'][0]['time'])) < 1e-12
                assert p['restart_from'] == names[0] and p['restart_receipt_sha256'] == sha(E/(names[0]+'.json'))
            start = 1 if history else 0
            history.extend(run['history'][start:]); margins.extend(audit['history'][start:]); libraries.append(run['library_sha256'])
        state_path = Path('.agent-runtime')/(names[-1]+'-state.json'); state = json.loads(state_path.read_text())
        assert state['status'] == 'completed_sampled_admissible_control' and state['numerical_pressure_reversal_with_damage_growth']
        if len(names) > 1: assert state['restart_field_continuity_defect'] < 1e-10
        bindings[str(state_path)] = sha(state_path)
        time = np.array([float(r['time']) for r in history]); pressure = np.array([float(r['pressure']) for r in history])
        damage = np.array([float(r['propagation_damage']) for r in history])
        pore = np.array([min(v['pore_fraction'] for v in row['minimum_pore_by_entity'].values()) for row in margins])
        assert len(time) == len(margins) and np.all(np.diff(time) > 0) and pore.min() > 0
        Eyoung = 9*p['K']*p['G']/(3*p['K']+p['G']); nu = (3*p['K']-2*p['G'])/(2*(3*p['K']+p['G']))
        Eprime = Eyoung/(1-nu*nu); sigma0 = np.sqrt(Eprime*p['Gc_reference']/p['ell0'])
        lefm = sigma0*np.sqrt(p['ell0']/(np.pi*p['half_length']))
        peak = int(pressure.argmax()); assert 0 < peak < len(time)-1 and damage[-1] > damage[0]+.02
        record = dict(label=label, parameters=p, libraries=libraries, peak_pressure=float(pressure[peak]),
            peak_load=float(time[peak]), neighboring_saved_loads=[float(time[peak-1]), float(time[peak+1])],
            peak_pressure_over_sigma0=float(pressure[peak]/sigma0), peak_relative_to_lefm=float(pressure[peak]/lefm-1),
            minimum_sampled_pore_fraction=float(pore.min()), final_probe_damage=float(damage[-1]))
        select = published[abs(published['half_length']-p['half_length']) < .1]
        assert len(select) <= 1
        if len(select):
            marker = select[0]
            record.update(source_marker_half_length=float(marker['half_length']),
                source_marker_pressure_over_sigma0=float(marker['pressure_over_sigma0']),
                source_marker_half_height=float(marker['half_marker_height']),
                relative_peak_difference_from_marker=float((pressure[peak]/sigma0)/marker['pressure_over_sigma0']-1),
                marker_difference_in_half_heights=float((pressure[peak]/sigma0-marker['pressure_over_sigma0'])/marker['half_marker_height']))
        records.append(record); histories[label] = dict(time=time, pressure=pressure, damage=damage, pore=pore, sigma0=sigma0, lefm=lefm)
    a, b = histories['a5 L7'], histories['a5 L9']
    common = np.unique(np.r_[a['time'], b['time']]); common = common[(common >= max(a['time'][0], b['time'][0])) & (common <= min(a['time'][-1], b['time'][-1]))]
    delta = (np.interp(common, b['time'], b['pressure'])-np.interp(common, a['time'], a['pressure']))/max(a['pressure'])
    peak_change = records[1]['peak_pressure']/records[0]['peak_pressure']-1
    fig, axes = plt.subplots(2, 2, figsize=(11, 8), layout='constrained')
    for r in records:
        h = histories[r['label']]
        axes[0, 0].plot(h['time'], h['pressure']/h['lefm'], label=r['label'])
        axes[1, 1].plot(h['time'], h['pore']*1000, label=r['label'])
    axes[0, 0].axhline(1, color='k', ls='--', label='LEFM')
    axes[0, 0].set(xlabel='Opening-control parameter', ylabel='Pressure / LEFM critical pressure', title='(a) Completed numerical pressure reversals')
    x = np.geomspace(4.5, 210, 300)
    axes[0, 1].plot(x, 1/np.sqrt(np.pi*x), 'k--', label='Published LEFM Eq. (4.10)')
    axes[0, 1].errorbar(published['half_length'], published['pressure_over_sigma0'], yerr=published['half_marker_height'],
        fmt='^', ms=3, color='C0', label='Digitized published markers; stroke half-height')
    for k, r in enumerate(records):
        axes[0, 1].plot(r['parameters']['half_length'], r['peak_pressure_over_sigma0'], 'x' if k == 1 else 'o', ms=7, label=r['label'])
    axes[0, 1].set(xscale='log', xlabel='Crack half-length / ell0', ylabel='Peak pressure / sigma0', title='(b) Source curve and completed controls')
    axes[1, 0].plot(common, 100*delta)
    axes[1, 0].set(xlabel='Opening-control parameter', ylabel='(L9 pressure - L7 pressure) / L7 peak (%)', title='(c) a5 paired numerical controls')
    axes[1, 1].set(xlabel='Opening-control parameter', ylabel='Minimum sampled pore fraction x1000', title='(d) All saved volume/face/corner samples')
    for ax in axes.ravel(): ax.grid(alpha=.2)
    for ax in [axes[0, 0], axes[0, 1], axes[1, 1]]: ax.legend(fontsize=7)
    fig.suptitle('Figure 5: completed finite-material peak controls')
    fig.supxlabel('Q2 displacement, uniform pressure, no fluid transport solve; clamped square outer boundary at extent/ell0=120.\n'
        'Opening continuation and the published circular DtN pressure-instability test have different boundary/control assumptions.\n'
        'The a5 L7/L9 libraries differ; this pair alone does not establish quadrature, mesh, load-step or boundary convergence.', fontsize=8)
    fig.savefig(artifact); plt.close(fig)
    bindings[str(Path(__file__))] = sha(__file__)
    output.write_text(json.dumps(dict(scope=__doc__, records=records,
        a5_L9_vs_L7_peak_relative_change=float(peak_change),
        a5_maximum_pressure_difference_over_L7_peak=float(np.max(abs(delta))),
        original_peak_page_caption_corrected='The former positive-peak page described an analytic displacement outer boundary; its receipt/input says clamped finite square. The previous artifact and generator are archived.',
        source_equation_verified='Journal PDF page19, printed page282: sigma0=sqrt(Eprime*Gc/ell0), pc/sigma0=sqrt(ell0/(pi*a)).',
        limitation='Only a5 and a10 controls; the full source length curve, matched exterior/load/control assumptions and convergence remain incomplete.',
        bindings=bindings, artifact=str(artifact), artifact_sha256=sha(artifact)), indent=2)+'\n')
    print(output, peak_change, flush=True)


if __name__ == '__main__':
    main()
