"""Labeled finite-material onset diagnostics; distinguish peaks from lower bounds."""
from pathlib import Path
import argparse, hashlib, json
import numpy as np
from netCDF4 import Dataset, chartostring
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def trajectory(name):
    path=Path('validation/evidence/reference-model')/(name+'.json')
    run=json.loads(path.read_text());rows=run['history'];chain={str(path):hashlib.sha256(path.read_bytes()).hexdigest()};continuity=0.
    parent=run['parameters'].get('restart_from')
    if parent:
        previous,previous_chain,previous_continuity=trajectory(parent)
        assert abs(float(previous[-1]['time'])-float(rows[0]['time']))<1e-12
        with Dataset(Path('build/reference-model/wilson-landis')/(parent+'.e')) as old, Dataset(Path('build/reference-model/wilson-landis')/(name+'.e')) as new:
            assert np.array_equal(old['connect1'][:],new['connect1'][:])
            for coordinate in ('coordx','coordy'):assert np.array_equal(old[coordinate][:],new[coordinate][:])
            on=list(chartostring(old['name_nod_var'][:]));nn=list(chartostring(new['name_nod_var'][:]))
            for field in ('ux','uy','d','p'):
                delta=np.max(abs(np.asarray(old[f'vals_nod_var{on.index(field)+1}'][-1])-np.asarray(new[f'vals_nod_var{nn.index(field)+1}'][0])))
                continuity=max(continuity,float(delta))
            assert continuity<1e-10,continuity
        rows=previous+rows[1:];chain.update(previous_chain);continuity=max(continuity,previous_continuity)
    return rows,chain,continuity


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('names', nargs='+')
    parser.add_argument('--name', default='figure-05-caption-corrected-diagnostics')
    args = parser.parse_args()
    evidence = Path('validation/evidence/reference-model')
    output = Path('build/reference-model/wilson-landis')
    source = Path('references/data/wilson-landis-published-curves/fig5-onset.csv')
    published = np.genfromtxt(source, delimiter=',', names=True)
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.6), layout='constrained')
    a = np.geomspace(3, 220, 300)
    axes[1].loglog(a, 1/np.sqrt(np.pi*a), 'k--', label='Infinite-domain LEFM')
    axes[1].errorbar(published['half_length'], published['pressure_over_sigma0'],
                     yerr=published['half_marker_height'], fmt='.', ms=3,
                     label='Published phase-field markers',color='.45')
    records = []
    for name in args.names:
        path = evidence/(name+'.json')
        run = json.loads(path.read_text())
        p = run['parameters']
        G, K = p['G'], p['K']
        nu = (3*K-2*G)/(2*(3*K+G))
        Eprime = (9*K*G/(3*K+G))/(1-nu*nu)
        sigma0 = np.sqrt(Eprime*p['Gc_reference']/p['ell0'])
        rows,chain,continuity = trajectory(name)
        pressure = np.array([float(r['pressure']) for r in rows])
        opening = np.array([float(r['opening_at_length']) for r in rows])
        damage_field='propagation_damage' if all('propagation_damage' in r for r in rows) else 'tip_damage'
        damage = np.array([float(r[damage_field]) for r in rows])
        peak = int(np.argmax(pressure))
        admissibility_files = {}
        negative_times = []
        sampled_minimum = None
        complete_domain_check = True
        for source_receipt in chain:
            check_path = evidence/(Path(source_receipt).stem+'-mechanical-admissibility-all-states.json')
            if not check_path.exists():
                complete_domain_check = False
                continue
            check = json.loads(check_path.read_text())
            assert check['sha256'][source_receipt] == chain[source_receipt]
            assert check['all_saved_accepted_states_included']
            admissibility_files[str(check_path)] = hashlib.sha256(check_path.read_bytes()).hexdigest()
            value = check['minimum_sampled_pore_fraction']
            sampled_minimum = value if sampled_minimum is None else min(sampled_minimum, value)
            negative_times += [h['time'] for h in check['history']
                               if min(v['pore_fraction'] for v in h['minimum_pore_by_entity'].values()) <= 0]
        pore_failed = bool(negative_times)
        reversal = (peak > 0 and peak < len(rows)-1 and
                    np.min(pressure[peak+1:]) < pressure[peak]*(1-1e-4) and
                    damage[-1] > damage[0]+.02)
        label = f'$a/\\ell_0={p["half_length"]:g}$, $h/\\ell_0={p["spacing"]:g}$'
        accepted=np.array([float(r['time'])>0 for r in rows])
        line,=axes[0].plot(opening[accepted]/p['ell0'], pressure[accepted]/sigma0, '.-', label=label)
        if reversal:
            axes[1].plot(p['half_length']/p['ell0'], pressure[peak]/sigma0, 'x', ms=7,color=line.get_color(),
                         label=('Peak (pore check failed): ' if pore_failed else 'Diagnostic peak: ')+label)
        else:
            axes[1].plot(p['half_length']/p['ell0'], pressure[peak]/sigma0, '^', ms=5,color=line.get_color(),
                         label='Maximum reached; peak unverified: '+label)
        record = dict(case=name, execution_exit_code=run['exit_code'],
                      growth_probe_field=damage_field,
                      initial_probe_damage=float(damage[0]),final_probe_damage=float(damage[-1]),
                      last_accepted_time=float(rows[-1]['time']),
                      observed_pressure_reversal=bool(reversal),
                      pressure_max_over_sigma0=float(pressure[peak]/sigma0),
                      lefm_pressure_over_sigma0=float(np.sqrt(p['ell0']/(np.pi*p['half_length']))),
                      restart_field_continuity_defect=continuity,trajectory_receipt_sha256=chain,
                      nonconverged_initial_guess_excluded_from_loading_plot=True,
                      parameters=p, run_receipt_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
        record['sampled_pore_admissibility'] = dict(
            status='failed' if pore_failed else ('positive at samples' if complete_domain_check else 'not completely checked'),
            all_trajectory_segments_checked=complete_domain_check,
            minimum_sampled_pore_fraction=sampled_minimum,
            first_negative_sample_time=min(negative_times) if negative_times else None,
            negative_sample_before_or_at_peak=any(t <= float(rows[peak]['time'])+1e-12 for t in negative_times),
            receipt_sha256=admissibility_files,
            limitation='Sampled domain check only; positivity does not establish integration accuracy or equilibrium.')
        stop=Path('.agent-runtime/reference-model/wilson-landis')/(name+'-stop.json')
        if stop.exists():
            record['termination_record']=json.loads(stop.read_text())
            record['termination_record_sha256']=hashlib.sha256(stop.read_bytes()).hexdigest()
        record['peak_sample_time']=float(rows[peak]['time'])
        record['peak_neighbor_times']=[float(rows[max(0,peak-1)]['time']),float(rows[min(len(rows)-1,peak+1)]['time'])]
        if reversal:
            record['relative_peak_difference_from_lefm'] = float(pressure[peak]/sigma0/record['lefm_pressure_over_sigma0']-1)
            nearest = int(np.argmin(abs(published['half_length']-p['half_length'])))
            if abs(published['half_length'][nearest]/p['half_length']-1) < .01:
                point = published[nearest]
                record['nearest_published_marker_comparison'] = dict(
                    digitized_half_length=float(point['half_length']),
                    pressure_over_sigma0=float(point['pressure_over_sigma0']),
                    half_marker_height=float(point['half_marker_height']),
                    absolute_pressure_difference=float(pressure[peak]/sigma0-point['pressure_over_sigma0']),
                    relative_pressure_difference=float(pressure[peak]/sigma0/point['pressure_over_sigma0']-1),
                    method='Nearest digitized marker within one percent in crack length; no fitting or extrapolation; marker height is raster uncertainty, not a confidence interval')
        records.append(record)
    axes[0].set(xlabel='Controlled normal displacement / $\\ell_0$',
                ylabel='$p/\\sigma_0$', title='Finite-model loading and crack growth')
    axes[1].set(xlabel='Initial crack half-length / $\\ell_0$', ylabel='$p_c/\\sigma_0$',
                title='Figure 5: published markers and new diagnostics')
    for ax in axes:
        ax.legend(fontsize=7)
    fig.suptitle('Wilson–Landis Figure 5: caption-corrected finite-model diagnostics')
    domain_note = ('Negative sampled pore volume occurs in plotted histories; these peaks do not establish physically admissible source agreement.\n'
                   if any(r['sampled_pore_admissibility']['status']=='failed' for r in records) else '')
    fig.supxlabel(domain_note+'New runs use a finite clamped square and recorded seed/mesh. Published runs use a circular infinite-domain DtN map; full convergence comparison remains open.', fontsize=8)
    target = output/(args.name+'.pdf')
    fig.savefig(target)
    plt.close(fig)
    result = dict(scope='Run-bound prescribed-pressure onset diagnostics; observed pressure maximum requires a subsequent decline with damage growth; no all-length or infinite-domain agreement claim',
                  cases=records, published_curve_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                  artifact=str(target), artifact_sha256=hashlib.sha256(target.read_bytes()).hexdigest(),
                  driver_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (evidence/(args.name+'.json')).write_text(json.dumps(result, indent=2)+'\n')


if __name__ == '__main__':
    main()
