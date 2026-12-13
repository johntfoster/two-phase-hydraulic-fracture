"""Separate actual pore-volume change and fluid compression in merger runs."""
from pathlib import Path
import argparse
import hashlib
import json
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from model import Data
from integration_rule import rule
from verify_fracture_transport import shapes
from analyze_kgd import fields, EVIDENCE, OUTPUT
from diagnose_pressurized_admissibility import controls, reconstruct


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def diagnose(case):
    bindings, supplied, root_case = {}, 0., case
    while True:
        receipt = EVIDENCE/(root_case+'.json')
        run = json.loads(receipt.read_text())
        assert run['exit_code'] == 0 and run['library_unchanged_during_run']
        assert run['all_rank_library_bindings_validated']
        massfile = EVIDENCE/(root_case+'-mass-power.json')
        porefile = EVIDENCE/(root_case+'-admissibility-all-states.json')
        mass, pore = [json.loads(p.read_text()) for p in [massfile, porefile]]
        exodus = OUTPUT/(root_case+'.e')
        assert mass['execution_receipt_sha256'] == digest(receipt)
        assert mass['exodus_sha256'] == digest(exodus) == pore['sha256'][str(exodus)]
        assert mass['maximum_element_mass_rate_defect'] < 3e-8
        assert pore['all_accepted_states_included']
        assert min(v['pore_fraction'] for h in pore['history'] for v in h['minimum_pore_by_entity'].values()) > 0
        p = run['parameters']
        assert p['regime'] == 'merger' and p['source_rate_basis'] == 'current_volume'
        rows = run['history']
        times = np.array([float(r['time']) for r in rows])
        pressure = np.array([float(r['pressure_continuous'])+float(r['pressure_enrichment']) for r in rows])
        injected = np.sum(np.diff(times)*p['source_quarter_rate']*(1+pressure[1:]/p['water_bulk']))
        assert abs(injected-mass['supplied_reference_mass']) < 1e-12
        supplied += injected
        for path in [receipt, massfile, porefile, exodus]:
            bindings[str(path)] = digest(path)
        parent = p.get('restart_from')
        if not parent:
            break
        assert run['source_checkpoint_unchanged']
        root_case = parent
    final_run = json.loads((EVIDENCE/(case+'.json')).read_text())
    p = final_run['parameters']
    initial, final = fields(root_case), fields(case)
    assert np.array_equal(initial['xy'], final['xy']) and np.array_equal(initial['conn'], final['conn'])
    conn = final['conn']
    xy = final['xy'][conn]
    widths = np.ptp(xy[:, :4], axis=1)
    areas = widths.prod(axis=1)
    assert abs(areas.sum()-p['radius']*p['height']) < 1e-10
    data = Data(G=np.array([p['G'], 0.]), K=np.array([p['K'], 0.]),
        Ks=np.array([p['K_s'], 1.]), phi0=np.array([p['reference_solid_fraction'], 0.]),
        rho0=np.ones(4), fluid_bulk=np.array([0., p['water_bulk']]),
        Gc=np.array([p['Gc']/p['reference_solid_fraction'], 0.]),
        ell=np.full(2, p['ell_s']), shape=np.full(2, 1.01), capillary_offset=0., capillary_curvature=0.)
    independent = controls(data)
    selected = []
    for state, index in [(initial, 0), (final, -1)]:
        n = state['nodal']
        selected.append(dict(u=np.stack([n['ux'][index, conn], n['uy'][index, conn]], axis=-1),
            d=n['d'][index, conn[:, :4]], p=n['pw'][index, conn[:, :4]],
            cell=state['elemental']['pressure_cell'][index],
            compiled=state['elemental']['water_mass_cell'][index]))
    nodes, weights = rule(p.get('quadrature_order', 'FIFTH'), p.get('quadrature_type', 'GAUSS'))
    total = np.zeros(5)
    thresholds = (.01, .1, .5)
    near = {v: np.zeros(5) for v in thresholds}
    reconstructed = np.zeros((2, len(conn)))
    pressure_integral = np.zeros(2)
    pore_integral = np.zeros(2)
    identity_defect = 0.
    for x, wx in zip(nodes, weights):
        for y, wy in zip(nodes, weights):
            _, g2, q1, g1 = shapes(x, y, 2.)
            g2 = g2[None]*2/widths[:, None, :]
            g1 = g1[None]*2/widths[:, None, :]
            values = []
            for index, state in enumerate(selected):
                F = np.eye(2)[None]+np.einsum('eai,eaj->eij', state['u'], g2)
                J = np.linalg.det(F)
                pressure = state['p']@q1+state['cell']
                gradient = np.einsum('eai,ea->ei', g1, state['d'])
                mineral, pore, residual = reconstruct(F, state['d']@q1, gradient, pressure, data)
                assert np.min(pore) > 0 and np.max(residual) < 2e-13
                volume = J*pore
                compression = volume*pressure/p['water_bulk']
                mass = volume*(1+pressure/p['water_bulk'])
                identity_defect = max(identity_defect, float(np.max(abs(mass-volume-compression))))
                reconstructed[index] += wx*wy/4*mass
                values.append(np.stack([J, p['reference_solid_fraction']*mineral,
                    volume, compression, mass], axis=-1))
                pressure_integral[index] += np.sum(areas*wx*wy/4*pressure)
                pore_integral[index] += np.sum(areas*wx*wy/4*volume)
            increment = (values[1]-values[0])*(areas*wx*wy/4)[:, None]
            total += increment.sum(axis=0)
            for threshold in thresholds:
                near[threshold] += increment[selected[0]['d']@q1 >= threshold].sum(axis=0)
    cell_defect = max(float(np.max(abs(reconstructed[i]-state['compiled']))) for i, state in enumerate(selected))
    assert cell_defect < 2e-10 and identity_defect < 2e-14
    assert abs(total[0]) < 1e-9
    assert abs(total[2]-(total[0]-total[1])) < 1e-10
    assert abs(total[4]-total[2]-total[3]) < 1e-10
    assert abs(total[4]-supplied) < 1e-8
    keys = ['total_current_volume_change', 'mineral_volume_change', 'pore_volume_change',
            'density_change_contribution', 'water_reference_mass_change']
    regions = []
    for threshold in thresholds:
        regions.append(dict(initial_damage_threshold=threshold,
            near=dict(zip(keys, map(float, near[threshold]))),
            far=dict(zip(keys, map(float, total-near[threshold])))))
    result = dict(scope='Actual finite compressible-water inventory split, two saved endpoints '
        'and complete audited source history; no pressure-error attribution or convergence claim',
        case=case, initial_case=root_case, final_time=float(final['times'][-1]), parameters=p,
        totals=dict(zip(keys, map(float, total))), supplied_reference_mass=float(supplied),
        injected_current_volume=p['source_quarter_rate']*float(final['times'][-1]-initial['times'][0]),
        density_contribution_fraction=float(total[3]/total[4]),
        average_final_pressure=float(pressure_integral[1]/areas.sum()),
        uniform_inlet_pressure_compression_estimate=float(pore_integral[1]*
            (float(final_run['history'][-1]['pressure_continuous'])+float(final_run['history'][-1]['pressure_enrichment']))/p['water_bulk']),
        compiled_cell_mass_defect=cell_defect, point_identity_defect=identity_defect,
        independent_controls=independent, regions=regions,
        normalization='Reference densities are one. Exact point identity: mass = pore reference volume + pore reference volume times pressure/water bulk modulus. Density contribution is a signed algebraic inventory term, not an irreversible energy or a pressure-only storage coefficient.',
        region_definition='Fixed initial-damage masks at recorded volume quadrature points; no moving crack-volume interpretation.',
        source_sha256=dict(bindings, **{str(path): digest(path) for path in [Path(__file__),
            Path('validation/reference_model/model.py'), Path('validation/reference_model/integration_rule.py'),
            Path('validation/reference_model/verify_fracture_transport.py'),
            Path('validation/reference_model/wilson_landis/diagnose_pressurized_admissibility.py')]}))
    target = EVIDENCE/(case+'-compressible-inventory.json')
    assert not target.exists()
    target.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps({k: result[k] for k in ['case', 'totals', 'density_contribution_fraction',
        'average_final_pressure', 'uniform_inlet_pressure_compression_estimate', 'compiled_cell_mass_defect']}, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('case')
    diagnose(parser.parse_args().case)
