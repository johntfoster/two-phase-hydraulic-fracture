"""Current one-solid diffuse-surface curves in Figure4(c,d), without fitting.

The same-mesh reservoir boundary assumptions and zero damaged compliance
remain explicit. Geometry schematics(a,b) are not numerical result panels.
"""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from consolidation import parameters, reference


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('cases', nargs='+')
    parser.add_argument('--name', default='explicit-grain-WL-figure04-diffuse-labeled-r1')
    args = parser.parse_args()
    root = Path('validation/evidence/reference-model')
    source = Path('references/data/wilson-landis-published-curves')
    fig, axes = plt.subplots(1, 2, figsize=(11, 5), layout='constrained')
    hashes, comparisons, runs = {}, [], []
    for name in args.cases:
        file, check = root/(name+'.json'), root/(name+'-mass-reservoir.json')
        run, audit = json.loads(file.read_text()), json.loads(check.read_text())
        assert run['exit_code'] == 0 and run['library_unchanged'] and run['all_ranks_library_verified'] and audit['passed']
        assert run['parameters']['beta_s'] == 0 and run['parameters']['material_interface'] == 'one_solid_s_g_w'
        for record in [run, audit]:
            for path, digest in record.get('bindings', record.get('sha256', {})).items():
                assert hashlib.sha256(Path(path).read_bytes()).hexdigest() == digest, path
        assert audit['sha256'][str(file)] == hashlib.sha256(file.read_bytes()).hexdigest()
        runs.append(run)
        hashes.update({str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in (file, check)})
        p = run['parameters']; records = []
        for row in run['history']:
            t = float(row['time'])
            if not t: continue
            tau0 = p['diffusivity']*t/(4*p['L']**2)
            uref, pref = reference(tau0, p)
            records.append(dict(tau=tau0,
                settlement=float(row['surface_displacement'])/(p['pressure_load']*p['L']/(p['Ku']+4/3)),
                pressure=float(row['pressure_right'])/p['pressure_load'],
                reference_settlement=uref, reference_pressure=pref))
        run = dict(run, records=records); runs[-1] = run
        label = ('Printed' if p['printed_trace'] else 'Deviatoric')+f" {p['cells']} cells / {p['steps']} steps"
        tau = np.array([r['tau'] for r in records])
        result = dict(case=name, comparisons={})
        for ax, key in zip(axes, ('settlement', 'pressure')):
            values = np.array([r[key] for r in records])
            ax.semilogx(tau, values, label=label)
            file = source/f'fig4-diffuse-{key}.csv'
            points = np.genfromtxt(file, delimiter=',', names=True)
            selected = (points['dimensionless_time'] >= tau.min()) & (points['dimensionless_time'] <= tau.max())
            delta = np.interp(np.log10(points['dimensionless_time'][selected]), np.log10(tau), values)-points['value'][selected]
            result['comparisons'][key] = dict(maximum_absolute_published_difference=float(np.max(abs(delta))),
                rms_published_difference=float(np.sqrt(np.mean(delta**2))),
                maximum_published_half_stroke=float(np.max(points['half_stroke_width'][selected])),
                maximum_uniform_Biot_series_difference=max(abs(r[key]-r['reference_'+key]) for r in records))
            hashes[str(file)] = hashlib.sha256(file.read_bytes()).hexdigest()
        comparisons.append(result)
    tau = np.geomspace(1e-5, 1, 501)
    exact = np.array([reference(t, parameters()) for t in tau])
    for i, (ax, key, panel) in enumerate(zip(axes, ('settlement', 'pressure'), 'cd')):
        file = source/f'fig4-diffuse-{key}.csv'
        points = np.genfromtxt(file, delimiter=',', names=True)
        ax.semilogx(points['dimensionless_time'], points['value'], color='.4', ls='-.', lw=1, label='Published diffuse surface')
        ax.semilogx(tau, exact[:, i], 'k--', lw=1, label='Intact Biot series')
        ax.set(xlabel='$\\tau=ct/(4L^2)$', ylabel='$u(0)/u_*$' if key == 'settlement' else '$p(L)/p_0$',
               title=f'Figure 4({panel}): '+('surface settlement' if key == 'settlement' else 'far-boundary pressure'), xlim=(1e-4, 1))
        ax.grid(alpha=.2)
        ax.legend(fontsize=7)
    fig.suptitle('One solid, explicit zero grain compliance: diffuse-surface curves in Figure4(c,d)')
    fig.supxlabel('Pressure and full damage prescribed in negative X; damage evolves in positive X. Reservoir motion has a tested constant extension.\nConstituent Gc=1e-8, p0/G=1e-4; source-unspecified width/material data are explicit assumptions.\nListed Biot storage uses compressible water; the source caption says incompressible. These comparisons do not resolve that inconsistency.', fontsize=8)
    artifact = Path('build/reference-model/wilson-landis')/(args.name+'.pdf')
    assert not artifact.exists()
    assert not (root/(args.name+'.json')).exists()
    fig.savefig(artifact)
    plt.close(fig)
    differences = []
    for first, second in zip(runs[:-1], runs[1:]):
        a, b = first['records'], second['records']
        ta = np.array([r['tau'] for r in a])
        tb = np.array([r['tau'] for r in b])
        differences.append(dict(first=first['parameters']['cells'], second=second['parameters']['cells'],
            first_steps=first['parameters']['steps'], second_steps=second['parameters']['steps'],
            first_printed=first['parameters']['printed_trace'], second_printed=second['parameters']['printed_trace'],
            maximum_interpolated_change={key:float(np.max(abs(np.array([r[key] for r in a])-np.interp(np.log(ta),np.log(tb),[r[key] for r in b]))))
                                         for key in ('settlement','pressure')}))
    matched = []
    for i, first in enumerate(runs):
        for second in runs[i+1:]:
            pa, pb = first['parameters'], second['parameters']
            changed = [key for key in ('cells', 'steps', 'printed_trace') if pa[key] != pb[key]]
            if len(changed) != 1:
                continue
            a, b = first['records'], second['records']
            ta, tb = [r['tau'] for r in a], [r['tau'] for r in b]
            matched.append(dict(varied=changed[0], first={key:pa[key] for key in ('cells','steps','printed_trace')},
                second={key:pb[key] for key in ('cells','steps','printed_trace')},
                maximum_interpolated_change={key:float(np.max(abs(np.array([r[key] for r in a])-np.interp(np.log(ta),np.log(tb),[r[key] for r in b]))))
                                             for key in ('settlement','pressure')}))
    result = dict(scope=__doc__, boundary_scope='Same-mesh prescribed pressure/damage reservoir with recorded additional motion assumption; no fitted ordinates',
        cases=comparisons, consecutive_case_differences=differences, matched_pair_differences=matched, source_sha256=hashes,
        artifact=str(artifact), artifact_sha256=hashlib.sha256(artifact.read_bytes()).hexdigest(),
        driver_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (root/(args.name+'.json')).write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(comparisons, indent=2))


if __name__ == '__main__':
    main()
