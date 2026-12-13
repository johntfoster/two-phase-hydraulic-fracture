"""Compare audited fixed-seed meshes and enriched pressure traces at common positions."""
from pathlib import Path
import argparse
import hashlib
import json

from netCDF4 import Dataset, chartostring
import numpy as np


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--cases', nargs='+', default=[
        'merger-printed-fixedband1-h2-Eprime-storagewide-serial-preflight',
        'merger-printed-fixedband1-h1-Eprime-storagewide-serial-preflight'])
    parser.add_argument('--evidence-name', default='merger-fixed-seed-two-mesh-startup')
    args = parser.parse_args()
    root = Path('validation/evidence/reference-model')
    positions = [0., .5, 1., 2., 4., 8., 10., 12., 16., 20., 25., 30., 40., 60., 79.]
    bindings, records, original, library, end = {}, [], None, None, None
    for case in args.cases:
        receipt = root/(case+'.json')
        massfile = root/(case+'-mass-power.json')
        porefile = root/(case+'-admissibility-all-states.json')
        run, mass, pore = [json.loads(p.read_text()) for p in [receipt, massfile, porefile]]
        assert run['exit_code'] == 0 and run['all_rank_library_bindings_validated']
        assert run['library_unchanged_during_run'] and run['driver_unchanged_during_run']
        assert mass['execution_receipt_sha256'] == digest(receipt)
        fields = Path('build/reference-model/wilson-landis')/(case+'.e')
        assert mass['exodus_sha256'] == digest(fields) == pore['sha256'][str(fields)]
        assert pore['all_accepted_states_included'] and mass['maximum_element_mass_rate_defect'] < 3e-8
        minimum = min(v['pore_fraction'] for h in pore['history'] for v in h['minimum_pore_by_entity'].values())
        assert minimum > 0
        p = run['parameters']
        physical = {k: v for k, v in p.items() if k not in
            ['spacing', 'actual_x_widths', 'actual_y_widths', 'mpi_ranks']}
        if original is None:
            original, library, end = physical, run['library_sha256'], mass['final_time']
        assert physical == original and library == run['library_sha256'] and end == mass['final_time']
        assert p['starter_band_half_width'] == 1.
        with Dataset(fields) as mesh:
            names = list(chartostring(mesh['name_nod_var'][:]))
            enames = list(chartostring(mesh['name_elem_var'][:]))
            conn = np.asarray(mesh['connect1'][:])[:, :4]-1
            xy = np.column_stack([mesh['coordx'][:], mesh['coordy'][:]])[conn]
            pw = np.asarray(mesh[f'vals_nod_var{names.index("pw")+1}'][-1])[conn]
            cell = np.asarray(mesh[f'vals_elem_var{enames.index("pressure_cell")+1}eb1'][-1])
            assert abs(float(mesh['time_whole'][-1])-end) < 1e-12
        low, high = xy.min(axis=1), xy.max(axis=1)
        traces = []
        for x in positions:
            point = np.array([x, 0.])
            selected = np.flatnonzero(np.all((point >= low-1e-10)&(point <= high+1e-10), axis=1))
            assert len(selected)
            coordinate = 2*(point-low[selected])/(high[selected]-low[selected])-1
            xi, eta = coordinate.T
            shape = np.column_stack([(1-xi)*(1-eta), (1+xi)*(1-eta),
                (1+xi)*(1+eta), (1-xi)*(1+eta)])/4
            cg = np.einsum('ei,ei->e', pw[selected], shape)
            assert np.ptp(cg) < 1e-12
            total = (cg+cell[selected])/p['sigma0']
            traces.append(dict(position=[x, 0.], incident_cells=len(selected),
                arithmetic_pressure_trace=float(total.mean()),
                one_sided_pressure_range=[float(total.min()), float(total.max())]))
        row = run['history'][-1]
        inlet = (float(row['pressure_continuous'])+float(row['pressure_enrichment']))/p['sigma0']
        assert abs(traces[0]['arithmetic_pressure_trace']-inlet) < 1e-12
        records.append(dict(case=case, spacing=p['spacing'], cells=len(conn),
            ranks=p.get('mpi_ranks', 1), seed_half_width=p['starter_band_half_width'], final_time=end,
            inlet_pressure_over_sigma0=inlet, half_opening=float(row['half_opening']),
            half_opening_position=[0., 1.], connection_damage=float(row['connection_damage']),
            pressure_traces=traces, minimum_sampled_pore_fraction=minimum,
            maximum_global_mass_defect=mass['maximum_global_mass_defect'],
            maximum_cell_mass_rate_defect=mass['maximum_element_mass_rate_defect']))
        for file in [receipt, massfile, porefile, fields]:
            bindings[str(file)] = digest(file)
    changes = []
    for a, b in zip(records, records[1:]):
        changes.append(dict(coarse_spacing=a['spacing'], fine_spacing=b['spacing'],
            relative_inlet_pressure_change=b['inlet_pressure_over_sigma0']/a['inlet_pressure_over_sigma0']-1,
            relative_half_opening_change=b['half_opening']/a['half_opening']-1,
            common_position_pressure_changes=[dict(position=x['position'],
                absolute_change=y['arithmetic_pressure_trace']-x['arithmetic_pressure_trace'],
                relative_change=(y['arithmetic_pressure_trace']/x['arithmetic_pressure_trace']-1
                    if abs(x['arithmetic_pressure_trace']) > 1e-20 else None))
                for x, y in zip(a['pressure_traces'], b['pressure_traces'])]))
    target = root/(args.evidence_name+'.json')
    assert not target.exists()
    bindings[str(Path(__file__))] = digest(__file__)
    target.write_text(json.dumps(dict(scope='Common early-time comparison with identical finite seed '
        'geometry, physical inputs and library; not asymptotic convergence or published-curve agreement',
        library_sha256=library, cases=records, adjacent_changes=changes,
        pressure_trace_convention='CG1 pressure plus DG0 enrichment; arithmetic average of '
            'incident cell traces at interfaces. One-sided ranges retained. The source corner '
            'has one incident cell and matches the reported inlet value.',
        limitations=['Point-injection pressure may depend on source regularization; this study '
            'does not establish a finite continuum limit for that point observable',
            'Tip diagnostic locations change with spacing and are excluded',
            'A finite seed half-width1 remains an explicit initial/boundary assumption'],
        source_sha256=bindings), indent=2)+'\n')
    print(json.dumps(changes, indent=2))


if __name__ == '__main__':
    main()
