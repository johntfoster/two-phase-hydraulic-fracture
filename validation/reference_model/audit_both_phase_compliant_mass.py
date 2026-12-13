"""Audit both density-weighted artificial phase fluxes on QUAD9 rectangles.

Use the qualified explicit-compliance mass reader, every saved state and all
volume/facet points. Retain the scalar source, facet measures, pressure and
frozen-entropy terms, gauge contributions and original acceptance thresholds.
Original scalar auditors remain independent and unchanged.
"""
from pathlib import Path
import argparse
import hashlib
import json
import os
import time
os.environ['OPENBLAS_NUM_THREADS'] = '1'
os.environ['OMP_NUM_THREADS'] = '1'
import numpy as np
from netCDF4 import Dataset, chartostring
from model import Data
from damaged_grain_mass_reference import evaluate
from transverse_mesh import reference_shapes, rectangular_layout
from accepted_history_snapshot import require_closed_history_data
from both_phase_entropy_contract import verify as verify_entropy_contract


def audit(case, omit_facets=False):
    started, cpu = time.perf_counter(), time.process_time()
    E = Path('validation/evidence/reference-model'); receipt = E/(case+'.json')
    run = json.loads(receipt.read_text()); assert require_closed_history_data(run)
    assert run['all_ranks_library_verified']
    p = run['parameters']; m = p['material']; beta = p['beta_s']
    assert p['material_interface'] == 'one_solid_s_g_w' and not p['matched']
    assert beta == m['beta_s'] == (1/m['K_s'] if p['grain_compliance_choice'] == 'physical' else 0.)
    assert m['degradation_shape'] == 1.01
    sha = lambda f: hashlib.sha256(Path(f).read_bytes()).hexdigest()
    controls = [E/'finite-grain-compliance-mass-reader-r1.json', E/'finite-grain-compliance-field-reference-r1.json']
    for path in [receipt, *controls]:
        record = json.loads(path.read_text())
        if path in controls: assert record['passed']
        for f, h in record['bindings'].items(): assert sha(f) == h, f
    field = Path('build/reference-model')/(case+'.e'); initial_hash = sha(field)
    phases = ('g', 'w') if p['gas'] else ('w',)
    with Dataset(field) as f:
        nn, en, gn = [list(chartostring(f[k][:])) for k in ['name_nod_var', 'name_elem_var', 'name_glo_var']]
        conn = np.asarray(f['connect1'][:], int)-1; assert conn.shape[1] == 9
        X = np.column_stack([f['coordx'][:], f['coordy'][:]])[conn]
        times = np.asarray(f['time_whole'][:]); ids = np.asarray(f['elem_num_map'][:], int)-1
        names = ['ux', 'uy', 'd', 'pw', 'sg']+['v'+phase+axis for phase in phases for axis in ('x', 'y')]
        if not p['condense_solid_velocity']: names += ['vsx', 'vsy']
        nod = {n: np.asarray(f[f'vals_nod_var{nn.index(n)+1}'][:])[:, conn] for n in names}
        elem = {n: np.asarray(f[f'vals_elem_var{en.index(n)+1}eb1'][:]) for n in en}
        glob = dict(zip(gn, np.asarray(f['vals_glo_var'][:]).T))
    assert len(times) > 1 and np.all(np.diff(times) > 0) and abs(times[-1]-p['end']) < 1e-12
    layout = rectangular_layout(X); volume = layout['areas']; count = len(conn)
    assert np.max(np.abs([layout['x_edges'][0], layout['y_edges'][0]])) < 1e-12
    assert np.max(abs(np.array([layout['x_edges'][-1], layout['y_edges'][-1]])-6)) < 1e-12
    radius = p.get('well_half_width', 0.)
    if radius:
        def primitive(z):
            z = np.clip(z, -1, 1)
            return 15/16*(z-2*z**3/3+z**5/5)
        source = np.prod(primitive((X.max(axis=1)-3)/radius)-primitive((X.min(axis=1)-3)/radius), axis=1)
    else:
        candidates = np.flatnonzero(np.all((np.array([3, 3]) >= X.min(axis=1)-1e-11) &
                                           (np.array([3, 3]) <= X.max(axis=1)+1e-11), axis=1))
        source = np.zeros(count)
        if p.get('point_trace', 'legacy_single_owner') == 'arithmetic': source[candidates] = 1/len(candidates)
        else: source[candidates[np.argmin(ids[candidates])]] = 1.
    np.testing.assert_allclose(source.sum(), 1., rtol=0, atol=2e-14)
    data = Data(G=np.array([m['G'], 0.]), K=np.array([m['K'], 0.]), Ks=np.array([m['K_s'], 1.]),
                phi0=np.array([m['reference_solid_fraction'], 0.]),
                rho0=np.array([m['reference_density'][0], 1., *m['reference_density'][1:]]),
                fluid_bulk=np.array([p.get('gas_bulk', 1.), p['water_bulk']]),
                Gc=np.array([m['toughness'], 0.]), ell=np.array([m['length'], 1.]),
                shape=np.array([m['degradation_shape'], 1.01]),
                capillary_offset=p.get('capillary_offset', 0.), capillary_curvature=p['capillary_curvature'])
    displacement = np.stack([nod['ux'], nod['uy']], axis=-1)
    solid = np.zeros_like(displacement)
    solid[1:] = np.diff(displacement, axis=0)/np.diff(times)[:, None, None, None]
    kinematic = 0.
    if not p['condense_solid_velocity']:
        provided = np.stack([nod['vsx'], nod['vsy']], axis=-1)
        kinematic = float(np.max(abs(provided[1:]-solid[1:]))); assert kinematic < 2e-10
        solid = provided
    velocity = {phase: np.stack([nod['v'+phase+'x'], nod['v'+phase+'y']], axis=-1) for phase in phases}
    def geometry(elements, x, y):
        values = [reference_shapes(X[e], x, y) for e in elements]
        return values[0][0], np.array([v[1] for v in values]), values[0][2], np.array([v[3] for v in values]), np.array([v[4] for v in values])
    def state(t, elements, shape, mobility=False):
        q2, g2, q1, g1, jac = shape
        F = np.broadcast_to(np.eye(3), (len(elements), 3, 3)).copy()
        F[:, :2, :2] += np.einsum('eia,eib->eab', displacement[t, elements], g2)
        d = nod['d'][t, elements, :4]@q1
        pw = nod['pw'][t, elements, :4]@q1+elem['pressure_cell'][t, elements]
        S = nod['sg'][t, elements, :4]@q1
        if 'saturation_cell' in elem: S += elem['saturation_cell'][t, elements]
        gradient = np.zeros((len(elements), 3))
        gradient[:, :2] = np.einsum('ei,eij->ej', nod['d'][t, elements, :4], g1)
        physical = evaluate(F, d, gradient, pw, S, data, beta)
        if not mobility: return physical
        inverse, J = np.linalg.inv(F), np.linalg.det(F)
        G = np.swapaxes(inverse, -1, -2)@np.diag([1., 1., 0.])@inverse/layout['hmin'][elements, None, None]**2
        H = np.trace(G, axis1=-2, axis2=-1)[:, None, None]*np.eye(3)+G/3
        gd = -1.01*np.expm1(np.log(.01/1.01)*(1-d)**2)
        values = {}
        for phase in phases:
            i = 0 if phase == 'g' else 1
            phi = physical['fractions'][:, i]; assert np.all(phi > 0)
            pressure = physical['pg' if phase == 'g' else 'pw']
            rho = data.rho0[i+2]*(1+pressure/data.fluid_bulk[i]) if data.fluid_bulk[i] else np.full(len(elements), data.rho0[i+2])
            relative = np.zeros((len(elements), 3))
            relative[:, :2] = np.einsum('n,eni->ei', q2, velocity[phase][t, elements]-solid[t, elements])
            W = (J*rho*phi)[:, None]*np.einsum('eij,ej->ei', inverse, relative)
            mu = m['gas_viscosity'] if phase == 'g' else m['water_viscosity']; sf = S if phase == 'g' else 1-S
            D = np.eye(3)*(mu*gd/(m['permeability']*(sf*sf+1e-4)))[:, None, None]+H*(mu*(1-gd)/phi)[:, None, None]
            M = (J*rho)[:, None, None]*(inverse@np.linalg.solve(D, np.swapaxes(inverse, -1, -2)))
            values[phase] = dict(W=W, M=M, p=pressure, rho=rho)
        values['gradS'] = np.zeros((len(elements), 3))
        values['gradS'][:, :2] = np.einsum('ei,eij->ej', nod['sg'][t, elements, :4], g1)
        return values
    nodes, weights = np.polynomial.legendre.leggauss({'FIFTH':3, 'SEVENTH':4, 'NINTH':5}[p.get('quadrature_order', 'FIFTH')])
    elements = np.arange(count)
    quadrature = [(geometry(elements, x, y), wx*wy) for x, wx in zip(nodes, weights) for y, wy in zip(nodes, weights)]
    reconstructed = {phase: np.zeros_like(elem[('gas' if phase == 'g' else 'water')+'_mass_cell']) for phase in phases}
    for t in range(len(times)):
        for shape, weight in quadrature:
            physical = state(t, elements, shape)
            for phase in phases:
                reconstructed[phase][t] += weight*shape[4]/volume*physical['masses'][:, 0 if phase == 'g' else 1]
    mass_error = max(float(np.max(abs(reconstructed[f]-elem[('gas' if f == 'g' else 'water')+'_mass_cell']))) for f in phases)
    start = p.get('source_start_time', p['dt']); start = p['dt'] if start is None else start
    local, global_defects = {}, {}
    for phase in phases:
        share = p['gas_source_fraction'] if phase == 'g' else 1-p['gas_source_fraction']
        mass = elem[('gas' if phase == 'g' else 'water')+'_mass_cell']*volume
        expected = p['rate']*share*np.r_[0., np.cumsum(np.diff(times)*(times[1:] > start+1e-10))]
        global_defects[phase] = float(np.max(abs(mass.sum(axis=1)-mass[0].sum()-expected)))
        local[phase] = np.diff(mass, axis=0)/np.diff(times)[:, None]
    entropy_contract = verify_entropy_contract(case, p, elem)
    artificial_local = {f: np.zeros_like(local[f]) for f in phases}
    facets = []
    grid = layout['grid']
    for axis in [0, 1]:
        pairs = [(e, grid[key]) for ij, e in grid.items()
                 for key in [(ij[0]+1, ij[1]) if axis == 0 else (ij[0], ij[1]+1)] if key in grid]
        if not pairs: continue
        left, right = np.asarray(pairs, int).T
        for z, weight in zip(nodes, weights):
            a = geometry(left, 1 if axis == 0 else z, z if axis == 0 else 1)
            b = geometry(right, -1 if axis == 0 else z, z if axis == 0 else -1)
            facets.append((axis, left, right, a, b, weight))
    work = np.zeros(len(times)-1)
    for t in range(1, len(times)):
        if not omit_facets:
            for axis, left, right, a_shape, b_shape, weight in facets:
                a, b = state(t, left, a_shape, True), state(t, right, b_shape, True)
                face_h = np.minimum(layout['hmin'][left], layout['hmin'][right])
                length = layout['heights'][left] if axis == 0 else layout['widths'][left]
                for phase in phases:
                    jump = a[phase]['p']-b[phase]['p']
                    penalty = 4/face_h*.5*(a[phase]['M'][:, axis, axis]+b[phase]['M'][:, axis, axis])
                    flux = .5*(a[phase]['W'][:, axis]+b[phase]['W'][:, axis])+penalty*jump
                    work[t-1] += float(np.sum(length*weight/2*penalty*jump*jump))
                    if len(phases) == 2:
                        nu = elem['entropy_viscosity'][t-1]
                        ca, cb = a[phase]['rho']*nu[left], b[phase]['rho']*nu[right]
                        sign = 1 if phase == 'g' else -1
                        artificial = sign*(-.5*(ca*a['gradS'][:, axis]+cb*b['gradS'][:, axis])+4/face_h*.5*(ca+cb)*(elem['saturation_cell'][t, left]-elem['saturation_cell'][t, right]))
                        flux += artificial
                        np.add.at(artificial_local[phase][t-1], left, length*weight/2*artificial)
                        np.add.at(artificial_local[phase][t-1], right, -length*weight/2*artificial)
                    np.add.at(local[phase][t-1], left, length*weight/2*flux)
                    np.add.at(local[phase][t-1], right, -length*weight/2*flux)
        for phase in phases:
            share = p['gas_source_fraction'] if phase == 'g' else 1-p['gas_source_fraction']
            local[phase][t-1] -= source*p['rate']*share*(times[t] > start+1e-10)
            gauge = glob['saturation_gauge'][t] if phase == 'g' else glob['pressure_gauge'][t]-(glob['saturation_gauge'][t] if 'saturation_gauge' in glob else 0)
            local[phase][t-1] += volume*gauge
    defects = {f: float(np.max(abs(v))) for f, v in local.items()}
    pressure_defect = float(np.max(abs(sum(local.values()))))
    pressure_artificial = float(np.max(abs(sum(artificial_local.values()))))
    rawS = nod['sg']+(elem['saturation_cell'][:, :, None] if 'saturation_cell' in elem else 0)
    passed = mass_error < 2e-10 and max(global_defects.values()) < 2e-9 and max(defects.values()) < 3e-8 and rawS.min() >= -1e-10 and rawS.max() <= 1+1e-10
    passed = passed and pressure_defect < 6e-8
    assert sha(field) == initial_hash
    paths = [Path(__file__), receipt, field, *controls, Path(__file__).with_name('model.py'),
             Path(__file__).with_name('damaged_grain_mass_reference.py'), Path(__file__).with_name('damaged_grain_field_reference.py'),
             Path(__file__).with_name('transverse_mesh.py'), Path(__file__).parent/'wilson_landis/circular_mesh.py',
             Path(__file__).with_name('accepted_history_snapshot.py'), Path(__file__).with_name('both_phase_entropy_contract.py'), Path(__file__).with_name('both_phase_entropy_forms.py')]
    return dict(both_phase_entropy=True, entropy_contract=entropy_contract, maximum_total_pressure_mass_rate_defect=pressure_defect, maximum_artificial_pressure_mass_flux_divergence=pressure_artificial, passed=bool(passed), scope=__doc__, case=case, steps=len(times)-1, final_time=float(times[-1]),
                quadrature_order=p.get('quadrature_order', 'FIFTH'), source_integral=float(source.sum()),
                nonzero_source_cells=int(np.count_nonzero(source)), beta_s=beta,
                global_phase_mass_defects=global_defects, maximum_element_phase_mass_rate_defects=defects,
                independent_constitutive_mass_defect=mass_error, maximum_numerical_pressure_work=float(work.max()),
                time_integrated_numerical_pressure_work=float(np.diff(times)@work),
                raw_saturation_bounds=[float(rawS.min()), float(rawS.max())], solid_kinematic_velocity_defect=kinematic,
                execution_exit_code=run['exit_code'], accepted_history_snapshot=run.get('accepted_history_snapshot', False),
                source_run_completion_verified=False, physical_opening_resolution_verified=False,
                negative_control_omitted_facets=omit_facets, elapsed_seconds=time.perf_counter()-started,
                CPU_seconds=time.process_time()-cpu, bindings={str(f): sha(f) for f in paths})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case'); parser.add_argument('--name', required=True)
    parser.add_argument('--negative-control-omit-facets', action='store_true'); args = parser.parse_args()
    output = Path('validation/evidence/reference-model')/(args.name+'.json'); assert not output.exists()
    result = audit(args.case, args.negative_control_omit_facets)
    output.write_text(json.dumps(result, indent=2)+'\n'); print(output, result['passed'], result['elapsed_seconds'], result['maximum_element_phase_mass_rate_defects'], flush=True)
    assert result['passed'], 'Preserve failed full phase-ledger checks.'


if __name__ == '__main__': main()
