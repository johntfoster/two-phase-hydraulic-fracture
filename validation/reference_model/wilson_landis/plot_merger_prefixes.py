"""Label interrupted merger fields and their limited pressure comparison."""
from pathlib import Path
import hashlib
import json
import shutil

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from netCDF4 import Dataset, chartostring
import numpy as np


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def interpolate(times, fields, time):
    assert times[0] <= time <= times[-1]
    hi = int(np.searchsorted(times, time))
    if hi == 0:
        return fields[0], [float(times[0]), float(times[0])]
    lo = hi-1
    fraction = (time-times[lo])/(times[hi]-times[lo])
    return (1-fraction)*fields[lo]+fraction*fields[hi], [float(times[lo]), float(times[hi])]


def main():
    root = Path('validation/evidence/reference-model')
    output = Path('build/reference-model/wilson-landis')
    source = Path('references/data/wilson-landis-published-curves/fig9-merger.csv')
    published = np.genfromtxt(source, delimiter=',', names=True)
    field_fig, field_axes = plt.subplots(2, 2, figsize=(11, 6.2), layout='constrained')
    pressure_fig, pressure_axes = plt.subplots(1, 2, figsize=(11, 4.7), layout='constrained')
    bindings, records = {str(source): digest(source)}, []
    for ax in pressure_axes:
        ax.plot(published['volume'], published['pressure_over_sigma0'], 'k--', lw=1,
                label='Published Figure 9, digitized')
    for row, unit in enumerate(('sigma0', 'Eprime')):
        case = f'merger-volume-h2-{unit}-mpi4-t3p5'
        receipt = root/(case+'-interrupted-prefix.json')
        run = json.loads(receipt.read_text())
        assert run['exit_code'] is None
        p = run['parameters']
        checkfile = root/(case+'-admissibility-all-states.json')
        check = json.loads(checkfile.read_text())
        assert check['all_accepted_states_included'] and check['execution_exit_code'] is None
        minimum = min(v['pore_fraction'] for h in check['history'] for v in h['minimum_pore_by_entity'].values())
        assert minimum > 0
        exodus = output/(case+'.e')
        assert check['sha256'][str(exodus)] == digest(exodus)
        with Dataset(exodus) as mesh:
            names = list(chartostring(mesh['name_nod_var'][:]))
            elem_names = list(chartostring(mesh['name_elem_var'][:]))
            conn = np.asarray(mesh['connect1'][:])[:, :4]-1
            xy = np.stack([np.asarray(mesh['coordx'][:]), np.asarray(mesh['coordy'][:])], axis=-1)[conn]
            times = np.asarray(mesh['time_whole'][:])
            damage = np.asarray(mesh[f'vals_nod_var{names.index("d")+1}'][:])[:, conn].mean(axis=-1)
            pressure = np.asarray(mesh[f'vals_nod_var{names.index("pw")+1}'][:])[:, conn].mean(axis=-1)
            pressure += np.asarray(mesh[f'vals_elem_var{elem_names.index("pressure_cell")+1}eb1'][:])
        d, brackets = interpolate(times, damage, .1)
        pressure_field, _ = interpolate(times, pressure, .1)
        for column, (field, label, cmap, limits) in enumerate((
                (d, 'Damage $d$', 'magma', (0, 1)),
                (pressure_field/p['sigma0'], '$\\bar p_w/\\sigma_0$', 'viridis', (None, None)))):
            ax = field_axes[row, column]
            collection = PolyCollection(xy, array=field, cmap=cmap, edgecolors='none')
            collection.set_clim(*limits)
            ax.add_collection(collection)
            ax.set(xlim=(0, 80), ylim=(0, 40), xlabel='$X_1/\\ell_0$', ylabel='$X_2/\\ell_0$',
                   title=f'Figure 8(a) prefix: {label}, $K_w$ unit {unit}')
            ax.set_aspect('equal')
            field_fig.colorbar(collection, ax=ax, shrink=.75)
        parentfile = root/(p['restart_from']+'.json')
        parent = json.loads(parentfile.read_text())
        rows = parent['history']+run['history'][1:]
        t = np.array([float(r['time']) for r in rows])
        inlet = np.array([float(r['pressure_continuous'])+float(r['pressure_enrichment']) for r in rows])/p['sigma0']
        accepted = t > 0
        for ax in pressure_axes:
            ax.plot(t[accepted], inlet[accepted], '.-', ms=2, label=f'Interrupted prefix: $K_w$ unit {unit}')
        common = (published['volume'] >= t[0]) & (published['volume'] <= t[-1])
        error = np.interp(published['volume'][common], t, inlet)-published['pressure_over_sigma0'][common]
        at_stage = float(np.interp(.1, t, inlet))
        target = float(np.interp(.1, published['volume'], published['pressure_over_sigma0']))
        massfile = root/(case+'-interrupted-prefix-mass-power.json')
        audit = 'pending'
        if massfile.exists():
            m = json.loads(massfile.read_text())
            assert m['execution_receipt_sha256'] == digest(receipt) and m['exodus_sha256'] == digest(exodus)
            audit = dict(status='passed', global_mass_defect=m['maximum_global_mass_defect'], cell_mass_rate_defect=m['maximum_element_mass_rate_defect'])
            bindings[str(massfile)] = digest(massfile)
        failurefile = root/(case+'-interrupted-prefix-audit-failure.json')
        if failurefile.exists():
            failed = json.loads(failurefile.read_text())
            assert failed['passed'] is False
            assert all(digest(p)==h for p,h in failed['sha256'].items())
            audit = dict(status='failed', maximum_element_mass_rate_defect=failed['maximum_element_mass_rate_defect'],
                         required_upper_bound=failed['required_upper_bound'])
            bindings[str(failurefile)] = digest(failurefile)
        records.append(dict(case=case, exit_code=None, final_time=float(t[-1]), water_bulk=p['water_bulk'],
            initial_pressure_stage_volume=.1, numerical_pressure_over_sigma0_at_stage=at_stage,
            digitized_pressure_over_sigma0_at_stage=target, relative_stage_pressure_difference=at_stage/target-1,
            maximum_absolute_pressure_difference_on_common_digitized_samples=float(np.max(abs(error))),
            common_comparison_end=float(published['volume'][common][-1]),
            damage_map_time_bracket=brackets, minimum_all_time_sampled_pore_fraction=minimum,
            mass_work_audit=audit, original_execution_binding_available=False))
        for path in (receipt, checkfile, exodus, parentfile):
            bindings[str(path)] = digest(path)
    pressure_axes[0].set(xlim=(0, 3.5), title='Figure 9: full published range')
    pressure_axes[1].set(xlim=(0, .36), title='Figure 9: available-prefix comparison')
    for ax in pressure_axes:
        ax.set(xlabel='Normalized prescribed injected volume', ylabel='$p_{in}/\\sigma_0$')
        ax.legend(fontsize=7)
        ax.grid(alpha=.2)
    field_fig.suptitle('Wilson–Landis Figure 8: recovered quarter-domain cell means at volume 0.1')
    pressure_fig.suptitle('Wilson–Landis Figure 9: interrupted finite-model prefixes; merger not reached')
    footer = ('Legacy deviatoric flux-gradient comparison, Q2 displacement and centered EG pressure; h=2 versus published h=0.5.\n'
              'Natural-crack geometry, n=8 and compressibility units are explicit assumptions. No completed trajectory or source reproduction.\n'
              'Original execution binding is unavailable; independent all-time sampled admissibility passes, full cell/work audits '+
              ('pass.' if all(isinstance(r['mass_work_audit'], dict) and r['mass_work_audit']['status']=='passed' for r in records)
               else 'include a failed cell ledger.' if any(isinstance(r['mass_work_audit'], dict) and r['mass_work_audit']['status']=='failed' for r in records)
               else 'are pending.'))
    artifacts = {}
    for figure, filename in ((field_fig, 'figure-08-merger-prefix-fields-labeled.pdf'),
                             (pressure_fig, 'figure-09-merger-prefix-pressure-labeled.pdf')):
        figure.supxlabel(footer, fontsize=7)
        target = output/filename
        if target.exists():
            archive = Path('.archive/20261203-previous-work/merger-prefix-plot-versions')
            archive.mkdir(exist_ok=True)
            previous = archive/(target.stem+'-'+digest(target)[:16]+target.suffix)
            if not previous.exists():
                shutil.copy2(target, previous)
        figure.savefig(target)
        plt.close(figure)
        artifacts[str(target)] = digest(target)
    result = dict(scope='Recovered interrupted prefixes with exact frozen-input reconstruction and zero restart-field mismatch; no successful full execution or merger agreement claim',
                  cases=records, field_plot='Reference-coordinate quarter-domain cell means; linear temporal interpolation at0.1. Source later snapshots0.85/0.9/3.5 are unavailable.',
                  volume_normalization='Unit-height plane-strain calculation uses prescribed full volume rate1; source axis is V/ell0^3.',
                  source_sha256=bindings, artifacts=artifacts, driver_sha256=digest(__file__))
    receipt = root/'merger-interrupted-prefix-comparison-labeled.json'
    if receipt.exists():
        archive = Path('.archive/20261203-previous-work/merger-prefix-plot-versions')
        previous = archive/(receipt.stem+'-'+digest(receipt)[:16]+receipt.suffix)
        if not previous.exists():
            shutil.copy2(receipt, previous)
    receipt.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(records, indent=2))


if __name__ == '__main__':
    main()
