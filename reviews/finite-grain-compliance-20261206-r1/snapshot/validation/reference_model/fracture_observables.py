"""Source-weighted pressure, saturation and volume for the sealed fracture recipe.

The existing CSV pressure is a reference-volume mean. Injection pressure uses
the CG pressure plus P0 traces, averaged on the actual source support. Gas source
fraction is a phase mass fraction; actual injected volume uses each phase EOS.
"""
from pathlib import Path
import argparse, hashlib, json
import numpy as np
from netCDF4 import Dataset, chartostring


def source_samples(p,xy,ids,order=7):
    """Return reference source-measure weights and Q1 sampling shapes."""
    low,high=xy[:,:4].min(axis=1),xy[:,:4].max(axis=1)
    radius=p.get('well_half_width',0.)
    elements=[];shapes=[];weights=[]
    if radius:
        nodes,quad=np.polynomial.legendre.leggauss(order)
        for e in range(len(xy)):
            if np.any(high[e]<=3-radius) or np.any(low[e]>=3+radius):continue
            for x,wx in zip(nodes,quad):
                for y,wy in zip(nodes,quad):
                    N=np.array([(1-x)*(1-y),(1+x)*(1-y),(1+x)*(1+y),(1-x)*(1+y)])/4
                    z=(N@xy[e,:4]-3)/radius
                    if np.any(abs(z)>=1):continue
                    density=225/(256*radius**2)*np.prod((1-z*z)**2)
                    elements.append(e);shapes.append(N)
                    weights.append(np.prod(high[e]-low[e])*wx*wy/4*density)
        rule='normalized biquartic reference source, fixed physical support'
    else:
        point=np.array([3.,3.])
        candidates=np.flatnonzero(np.all((point>=low-1e-11)&(point<=high+1e-11),axis=1))
        assert len(candidates)
        if p.get('point_trace','legacy_single_owner')=='legacy_single_owner':candidates=candidates[[np.argmin(ids[candidates])]]
        for e in candidates:
            s,t=(point-low[e])/(high[e]-low[e])
            elements.append(e);shapes.append(np.array([(1-s)*(1-t),s*(1-t),s*t,(1-s)*t]))
            weights.append(1/len(candidates))
        rule='arithmetic containing-cell point trace' if len(candidates)>1 else 'single containing/selected element point trace'
    weights=np.array(weights);np.testing.assert_allclose(weights.sum(),1,rtol=0,atol=3e-14)
    return np.array(elements),np.array(shapes),weights,rule


def read(name, allow_failed=False):
    path = Path('validation/evidence/reference-model')/(name+'.json')
    execution = json.loads(path.read_text())
    p = execution['parameters']
    assert execution['exit_code'] == 0 or allow_failed
    base = Path('build/reference-model')/name
    with Dataset(base.with_suffix('.e')) as mesh:
        nn, en, gn = [list(chartostring(mesh[n][:])) for n in ('name_nod_var', 'name_elem_var', 'name_glo_var')]
        conn = np.asarray(mesh['connect1'][:])-1
        xy = np.array([mesh['coordx'][:], mesh['coordy'][:]]).T[conn]
        times = np.asarray(mesh['time_whole'][:])
        ids = np.asarray(mesh['elem_num_map'][:])-1
        nod = {v: np.asarray(mesh[f'vals_nod_var{nn.index(v)+1}'][:])[:, conn] for v in ('pw', 'sg', 'd')}
        elem = {v: np.asarray(mesh[f'vals_elem_var{en.index(v)+1}eb1'][:]) for v in en}
        glob = dict(zip(gn, np.asarray(mesh['vals_glo_var'][:]).T))
    elements,shapes,weights,rule=source_samples(p,xy,ids)
    pressure_samples=np.stack([nod['pw'][:,e,:4]@N+elem['pressure_cell'][:,e] for e,N in zip(elements,shapes)],axis=1)
    pressure=pressure_samples@weights
    saturation = nod['sg']+(elem['saturation_cell'][:, :, None] if 'saturation_cell' in elem else 0)
    saturation_samples=np.stack([saturation[:,e,:4]@N for e,N in zip(elements,shapes)],axis=1)
    source_saturation=saturation_samples@weights
    gas_pressure_samples=pressure_samples+p['capillary_curvature']*saturation_samples
    gas_pressure=gas_pressure_samples@weights
    water_density=1+pressure_samples/p['water_bulk'] if p['water_bulk'] else np.ones_like(pressure_samples)
    gas_density=1+gas_pressure_samples
    assert np.min(water_density)>0 and (not p['gas'] or np.min(gas_density)>0)
    switch=p.get('source_start_time',p['dt'])
    if switch is None:switch=p['dt']
    step_mass = p['rate']*np.diff(times)*(times[1:]>switch+1e-10)
    fraction = p['gas_source_fraction']
    reference_volume = np.r_[0., np.cumsum(step_mass)]
    water_specific_volume=(1/water_density)@weights
    gas_specific_volume=(1/gas_density)@weights if p['gas'] else np.zeros_like(pressure)
    current_volume=np.r_[0.,np.cumsum(step_mass*((1-fraction)*water_specific_volume[1:]+fraction*gas_specific_volume[1:]))]
    growth = np.max(nod['d']-nod['d'][0], axis=(1, 2))
    irreversibility = float(np.min(np.diff(nod['d'], axis=0)))
    assert irreversibility > -1e-10
    history = [dict(time=float(time), reference_injected_volume=float(rv), actual_injected_volume=float(cv),
                    inlet_water_pressure=float(pw), inlet_gas_pressure=float(pg) if p['gas'] else None,
                    mean_water_pressure=float(glob['pressure'][i]),
                    source_gas_saturation=float(source_saturation[i]),
                    minimum_gas_saturation=float(saturation[i].min()), maximum_gas_saturation=float(saturation[i].max()),
                    mean_gas_phase_volume_fraction=float(glob['gas_fraction'][i]),
                    normal_displacement_probe=float(glob['opening_lip'][i]), maximum_damage_growth=float(growth[i]))
               for i, (time, rv, cv, pw, pg) in enumerate(zip(times, reference_volume, current_volume, pressure, gas_pressure))]
    return dict(case=name, scope='Observables from accepted fields; separate mass-ledger verification is required',
                execution_exit_code=execution['exit_code'], requested_end_time=p['end'], final_time=float(times[-1]),
                parameters=p,source_element_global_id=int(ids[elements[0]]) if len(np.unique(elements))==1 else None,
                source_element_global_ids=[int(v) for v in np.unique(ids[elements])],
                source_sampling_rule=rule,source_quadrature_order=7 if p.get('well_half_width',0.) else None,
                source_pressure_definition='Source-measure average of intrinsic pressure reconstructed from CG and P0 traces',
                CSV_pressure_definition='Reference-volume mean intrinsic water pressure',
                actual_volume_definition='Backward Euler integral of phase mass injection times the source-measure average of inverse intrinsic density; inversion occurs before averaging',
                minimum_nodal_damage_increment=irreversibility, history=history,
                execution_receipt_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                exodus_sha256=hashlib.sha256(base.with_suffix('.e').read_bytes()).hexdigest())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('cases', nargs='+')
    parser.add_argument('--allow-failed-prefix', action='store_true')
    parser.add_argument('--name', default='gas-water-fracture-observables')
    args = parser.parse_args()
    records = [read(name, args.allow_failed_prefix) for name in args.cases]
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(2, 2, figsize=(10, 7), layout='constrained')
    for record in records:
        rows, p = record['history'], record['parameters']
        x = np.array([r['reference_injected_volume'] for r in rows])
        label = f'Sg0={p["gas"]:g}; gas mass share={p["gas_source_fraction"]:g}; n={p["cells"]}; dt={p["dt"]:g}'
        if record['execution_exit_code'] != 0:
            label += ' (failed-run prefix)'
        line, = axes[0, 0].plot(x, [r['inlet_water_pressure'] for r in rows], label=label)
        axes[0, 0].plot(x, [r['mean_water_pressure'] for r in rows], ':', color=line.get_color())
        axes[0, 1].plot(x, [r['normal_displacement_probe'] for r in rows], color=line.get_color())
        if p['gas']:
            axes[1, 0].fill_between(x, [r['minimum_gas_saturation'] for r in rows], [r['maximum_gas_saturation'] for r in rows], alpha=.2, color=line.get_color())
            axes[1, 0].plot(x, [r['source_gas_saturation'] for r in rows], color=line.get_color())
        axes[1, 1].plot(x, [r['maximum_damage_growth'] for r in rows], color=line.get_color())
    for ax, title, ylabel in zip(axes.flat,
                                ('(a) Source-weighted pressure; dotted: domain mean', '(b) Normal displacement at (3, 3.5)',
                                 '(c) Gas saturation: source trace and domain range', '(d) Maximum damage increase from the initial field'),
                                ('Water pressure', 'Normal displacement', 'Gas saturation', 'Damage increase')):
        ax.set(title=title, xlabel='Injected reference volume', ylabel=ylabel)
        ax.grid(alpha=.2)
    if not any(record['parameters']['gas'] for record in records):
        axes[1, 0].set_ylim(0, 1)
        axes[1, 0].text(.5, .5, 'Gas absent', transform=axes[1, 0].transAxes, ha='center')
    axes[0, 0].legend(fontsize=7)
    fig.suptitle('Sealed fracture: active intrinsic shear, EG pressure/saturation and Q2 displacement')
    fig.supxlabel('Separate from Wilson–Landis benchmark flow. Injected reference volume uses reference density; actual EOS-based volume is recorded in the data.', fontsize=8)
    target = Path('build/reference-model')/(args.name+'.pdf')
    fig.savefig(target)
    plt.close(fig)
    receipt = dict(cases=records, artifact=str(target), artifact_sha256=hashlib.sha256(target.read_bytes()).hexdigest(), driver_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    Path('validation/evidence/reference-model', args.name+'.json').write_text(json.dumps(receipt, indent=2)+'\n')


if __name__ == '__main__':
    main()
