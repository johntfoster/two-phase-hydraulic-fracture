"""Current-energy reservoir ledger with explicit matched viscosity/permeability.

The constrained reservoir rows supply reactions. Retain the existing solid
mass, motion and prescribed-state gates, using explicit beta_s=0 in the
independent energy. This does not verify hidden reservoir physics or all
source boundary assumptions.
"""
from pathlib import Path
import argparse
import hashlib
import json
import sys

import numpy as np
from netCDF4 import Dataset, chartostring

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from model import Data
from damaged_grain_reference import evaluate as current_energy


def evaluate(F, d, q, pw, S, data):
    return current_energy(F, d, q, pw, S, data, beta_s=0.)


def audit(name, allow_partial=False):
    assert not Path('validation/evidence/reference-model', name+'-mass-reservoir.json').exists()
    receipt_path = Path('validation/evidence/reference-model')/(name+'.json')
    receipt = json.loads(receipt_path.read_text())
    assert receipt['exit_code'] == 0 and receipt['library_unchanged'] and receipt['all_ranks_library_verified']
    assert not allow_partial
    for file, digest in receipt['bindings'].items():
        assert hashlib.sha256(Path(file).read_bytes()).hexdigest() == digest, file
    p = receipt['parameters']
    assert p['viscosity'] > 0 and p['permeability'] > 0 and p['viscosity']/p['permeability'] == 1.
    assert p['beta_s'] == 0 and p['material_interface'] == 'one_solid_s_g_w'
    path = Path('build/reference-model/wilson-landis')/(name+'.e')
    with Dataset(path) as mesh:
        names = list(chartostring(mesh['name_nod_var'][:]))
        nod = {v: np.asarray(mesh[f'vals_nod_var{names.index(v)+1}'][:]) for v in ('u', 'vs', 'q', 'pw', 'damage')}
        en = list(chartostring(mesh['name_elem_var'][:]))
        coordinates = np.asarray(mesh['coordx'][:])
        conn, pc, block_ids = [], [], []
        for b, block_id in enumerate(mesh['eb_prop1'][:], 1):
            cells = np.asarray(mesh[f'connect{b}'][:])-1
            conn.append(cells)
            pc.append(np.asarray(mesh[f'vals_elem_var{en.index("pressure_cell")+1}eb{b}'][:]))
            block_ids.extend([int(block_id)]*len(cells))
        conn, pc, block_ids = np.concatenate(conn), np.concatenate(pc, axis=1), np.array(block_ids)
        times = np.asarray(mesh['time_whole'][:])
        gn = list(chartostring(mesh['name_glo_var'][:]))
        compiled_mass = np.asarray(mesh['vals_glo_var'][:])[:, gn.index('water_mass_solid')]
    widths = coordinates[conn[:, 1]]-coordinates[conn[:, 0]]
    assert len(times) > 1, 'No accepted step to audit'
    order = np.argsort(coordinates[conn[:, 0]])
    conn, pc, block_ids, widths = conn[order], pc[:, order], block_ids[order], widths[order]
    assert np.min(widths) > 0 and set(block_ids) == {0, 1}
    assert np.max(abs(coordinates[conn[:-1, 1]]-coordinates[conn[1:, 0]])) < 1e-12
    solid = np.flatnonzero(block_ids == 1)
    reservoir = np.flatnonzero(block_ids == 0)
    interface_node = conn[solid[0], 0]
    assert abs(coordinates[interface_node]) < 1e-12
    rnodes = np.unique(conn[reservoir])
    rvertices = np.unique(conn[reservoir, :2])
    pressure_defect = float(np.max(abs(nod['pw'][:, rvertices]-p['pressure_load'])))
    enrichment_defect = float(np.max(abs(pc[:, reservoir])))
    damage_defect = float(np.max(abs(nod['damage'][:, rvertices]-1)))
    motion_errors = {v: float(np.max(abs(nod[v][:, rnodes]-nod[v][:, [interface_node]]))) for v in ('u', 'vs')}
    data = Data(G=np.array([1., 0.]), K=np.array([p['K'], 0.]),
                Ks=np.array([p['Ks'], 1.]), phi0=np.array([.9, 0.]), rho0=np.ones(4),
                fluid_bulk=np.array([0., p['Kfluid']]), Gc=np.array([p['toughness'], 0.]),
                ell=np.array([2., 2.]), capillary_offset=0, capillary_curvature=0)
    points, weights = np.polynomial.legendre.leggauss(3)
    masses = np.zeros((len(times), len(conn)))
    fluxes = np.zeros((len(times), len(conn)+1))
    penalties = np.zeros_like(fluxes)
    min_pore, min_J = 1., 1.
    reservoir_flux_gradient = 0.

    def state(t, e, xi, inventory=False):
        ids = conn[e]
        N = np.array([(1-xi)/2, (1+xi)/2])
        B = np.array([-1., 1.])/widths[e]
        N2 = np.array([xi*(xi-1)/2, xi*(xi+1)/2, 1-xi*xi])
        B2 = np.array([xi-.5, xi+.5, -2*xi])*2/widths[e]
        stretch = 1+B2@nod['u'][t, ids]
        d = N@nod['damage'][t, ids[:2]]
        pressure = N@nod['pw'][t, ids[:2]]+pc[t, e]
        density = 1+pressure/p['Kfluid']
        assert stretch > 0 and density > 0
        flow = density*(N2@nod['q'][t, ids])
        resistance = p['viscosity']/p['permeability']*(1-d)**4+(4/3+int(p['printed_trace'])/3)*p['viscosity']*d*d/(stretch*widths[e])**2
        mobility = density/(stretch*resistance)
        physical = None
        if inventory:
            physical = evaluate(np.diag([stretch, 1., 1.]), d,
                                np.array([B@nod['damage'][t, ids[:2]], 0., 0.]), pressure, 0., data)
        return pressure, flow, mobility, stretch, physical, abs(B2@nod['q'][t, ids])

    for t in range(len(times)):
        for e in range(len(conn)):
            for xi, weight in zip(points, weights):
                _, _, _, J, physical, gradient = state(t, e, xi, inventory=True)
                masses[t, e] += widths[e]*weight*physical['masses'][1]/2
                min_pore = min(min_pore, float(physical['fractions'][1]))
                min_J = min(min_J, J)
                if block_ids[e] == 0:
                    reservoir_flux_gradient = max(reservoir_flux_gradient, gradient)
        for e in range(len(conn)-1):
            left, right = state(t, e, 1.), state(t, e+1, -1.)
            penalties[t, e+1] = 4/min(widths[e:e+2])*(left[2]+right[2])/2*(left[0]-right[0])
            fluxes[t, e+1] = (left[1]+right[1])/2+penalties[t, e+1]
        fluxes[t, 0] = state(t, 0, -1.)[1]
        fluxes[t, -1] = state(t, len(conn)-1, 1.)[1]
    dt = np.diff(times)
    rates = np.diff(masses, axis=0)/dt[:, None]+np.diff(fluxes[1:], axis=1)
    total = masses[:, solid].sum(axis=1)
    inlet = fluxes[:, solid[0]]
    outflow = fluxes[:, -1]
    global_defect = float(np.max(abs(total[1:]-total[0]+np.cumsum(dt*(outflow[1:]-inlet[1:])))))
    cell_defect = float(np.max(abs(rates[:, solid])))
    compiled_defect = float(np.max(abs(total-compiled_mass)))
    wrong_rates = rates-np.diff(penalties[1:], axis=1)
    reservoir_balance = np.diff(masses[:, reservoir].sum(axis=1))/dt+fluxes[1:, solid[0]]-fluxes[1:, 0]
    result = dict(scope='Unconstrained solid-side cell masses and centered EG interface flux; prescribed reservoir mass rows supply reaction sources',
        case=name, final_time=float(times[-1]), accepted_steps=len(times)-1,
        execution_exit_code=receipt['exit_code'],
        requested_end_time=4*p['L']**2/p['diffusivity'],
        maximum_global_solid_water_mass_defect=global_defect,
        maximum_solid_cell_mass_rate_defect=cell_defect,
        maximum_compiled_inventory_defect=compiled_defect,
        omitted_pressure_penalty_cell_rate_defect=float(np.max(abs(wrong_rates[:, solid]))),
        reservoir_continuous_pressure_defect=pressure_defect,
        reservoir_enrichment_defect=enrichment_defect, reservoir_damage_defect=damage_defect,
        reservoir_motion_defects=motion_errors,
        maximum_reservoir_flux_gradient=float(reservoir_flux_gradient),
        reservoir_reaction_rate_maximum=float(np.max(abs(reservoir_balance))),
        minimum_pore_fraction=float(min_pore), minimum_J=float(min_J),
        numerical_interface_pressure_jump_final=float(pc[-1, solid[0]]),
        supplied_solid_mass=float(np.sum(dt*inlet[1:])),
        sha256={str(f): hashlib.sha256(f.read_bytes()).hexdigest() for f in (receipt_path, path, Path(__file__), Path(__file__).resolve().parents[1]/'model.py', Path(__file__).resolve().parents[1]/'damaged_grain_reference.py')})
    result['passed'] = bool(global_defect < 1e-7 and cell_defect < 1e-8 and compiled_defect < 1e-9
                        and max(pressure_defect, enrichment_defect, damage_defect) < 1e-12
                        and max(motion_errors.values()) < 1e-8 and min_pore > 0 and min_J > 0)
    Path('validation/evidence/reference-model', name+'-mass-reservoir.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))
    assert result['passed'], result


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('case')
    parser.add_argument('--allow-partial', action='store_true')
    args = parser.parse_args()
    audit(args.case, args.allow_partial)
