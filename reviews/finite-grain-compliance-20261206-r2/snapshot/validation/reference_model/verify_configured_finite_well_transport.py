"""Batched finite-well phase ledgers with an explicit physical source start.

The scalar verifier remains independent and unchanged. This implementation
batches cells at each saved time and quadrature point, with the same source,
quadrature, accepted entropy coefficient, face terms and acceptance thresholds.
"""
from pathlib import Path
import argparse
import hashlib
import json

import numpy as np
from netCDF4 import Dataset, chartostring
from scipy.special import lambertw

from model import Data
from verify_fracture_transport import shapes


def phase_masses(F, inverse, J, d, gradient, pw, saturation, data):
    """Evaluate constituent mineral roots and both fluid masses in batches."""
    assert np.all(J > 0)
    spatial = np.einsum('eji,ej->ei', inverse, gradient)
    norm2 = np.sum(spatial*spatial, axis=-1)
    chi = d*d*(3-2*d)
    equivalent_pressure = pw-data.capillary_offset+data.capillary_curvature*saturation**2/2
    solid_fraction = np.zeros_like(J)
    masses = data.phi0*data.rho0[:2] if data.mass is None else data.mass
    for s in range(2):
        phi = data.phi0[s]
        if phi == 0 or masses[s] == 0:
            continue
        h = data.Gc[s]/2*(d*d/data.ell[s]+data.ell[s]*norm2)
        c = (phi-data.K[s]/data.Ks[s])/data.Ks[s]*(1-chi)
        target = data.K[s]/data.Ks[s]*(1-chi)*np.log(J)
        b = c*(equivalent_pressure+h)
        root = lambertw(b/phi*np.exp(target/phi))
        assert np.all(np.isfinite(root)) and np.max(abs(root.imag)) < 1e-12
        mineral = np.exp(target/phi-root.real)
        assert np.all(phi+b*mineral > 0), 'Not on the positive-tangent mineral branch'
        solid_fraction += masses[s]*mineral/(J*data.rho0[s])
    pore = 1-solid_fraction
    fractions = pore[:, None]*np.stack([saturation, 1-saturation], axis=-1)
    pressures = np.stack([pw+data.capillary_curvature*saturation, pw], axis=-1)
    density = np.ones_like(pressures)
    for i in range(2):
        if data.fluid_bulk[i]:
            density[:, i] += pressures[:, i]/data.fluid_bulk[i]
    assert np.all(density > 0)
    return dict(pore=pore, fractions=fractions, density=density,
                masses=J[:, None]*fractions*data.rho0[None, 2:]*density,
                pressures=pressures)


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def audit(name, data=None):
    receipt_path = Path('validation/evidence/reference-model')/(name+'.json')
    receipt = json.loads(receipt_path.read_text())
    p = receipt['parameters']
    assert receipt['exit_code'] == 0 and not p['matched'] and p['condense_solid_velocity']
    path = Path('build/reference-model')/(name+'.e')
    initial_hash = digest(path)
    with Dataset(path) as mesh:
        nn, en, gn = [list(chartostring(mesh[k][:])) for k in
                      ['name_nod_var', 'name_elem_var', 'name_glo_var']]
        conn = np.asarray(mesh['connect1'][:])-1
        assert conn.shape[1] == 9
        xy = np.stack([mesh['coordx'][:], mesh['coordy'][:]], axis=-1)[conn]
        times = np.asarray(mesh['time_whole'][:])
        phases = ('g', 'w') if p['gas'] else ('w',)
        nod = {n:np.asarray(mesh[f'vals_nod_var{nn.index(n)+1}'][:])[:, conn]
               for n in ['ux', 'uy', 'd', 'pw', 'sg']+['v'+f+a for f in phases for a in ('x', 'y')]}
        elem = {n:np.asarray(mesh[f'vals_elem_var{en.index(n)+1}eb1'][:]) for n in en}
        glob = dict(zip(gn, np.asarray(mesh['vals_glo_var'][:]).T))
    assert abs(times[-1]-p['end']) < 1e-12 and np.all(np.diff(times) > 0)
    n, count = p['cells'], len(conn)
    h = 6/n
    volume = h*h
    assert count == n*n
    np.testing.assert_allclose(xy[:, :4].max(axis=1)-xy[:, :4].min(axis=1), h, rtol=0, atol=1e-12)
    radius = p['well_half_width']
    assert radius > 0
    def primitive(z):
        z = np.clip(z, -1, 1)
        return 15/16*(z-2*z**3/3+z**5/5)
    source = np.prod(primitive((xy.max(axis=1)-3)/radius)-primitive((xy.min(axis=1)-3)/radius), axis=1)
    np.testing.assert_allclose(source.sum(), 1, rtol=0, atol=2e-14)
    if data is None:
        data = Data(G=np.array([.3, .3]), K=np.array([.6, .6]), Ks=np.array([3., 3.]),
            phi0=np.array([.4, .4]), rho0=np.ones(4), fluid_bulk=np.array([1., p['water_bulk']]),
            Gc=np.array([.0025, .0025]), ell=np.array([.5, .5]), shape=np.array([1.01, 1.01]),
            capillary_offset=0, capillary_curvature=p['capillary_curvature'])
    displacement = np.stack([nod['ux'], nod['uy']], axis=-1)
    solid_velocity = np.zeros_like(displacement)
    solid_velocity[1:] = np.diff(displacement, axis=0)/np.diff(times)[:, None, None, None]
    velocity = {f:np.stack([nod['v'+f+a] for a in ('x', 'y')], axis=-1) for f in phases}
    def state(t, e, x, y, mobility=False):
        q2, g2, q1, g1 = shapes(x, y, h)
        F = np.broadcast_to(np.eye(3), (len(e), 3, 3)).copy()
        F[:, :2, :2] += np.einsum('eni,nj->eij', displacement[t, e], g2)
        inverse, J = np.linalg.inv(F), np.linalg.det(F)
        d = nod['d'][t, e, :4]@q1
        pw = nod['pw'][t, e, :4]@q1+elem['pressure_cell'][t, e]
        S = nod['sg'][t, e, :4]@q1
        if 'saturation_cell' in elem:
            S += elem['saturation_cell'][t, e]
        gradient = np.zeros((len(e), 3))
        gradient[:, :2] = nod['d'][t, e, :4]@g1
        physical = phase_masses(F, inverse, J, d, gradient, pw, S, data)
        gd = -1.01*np.expm1(np.log(.01/1.01)*(1-d)**2)
        H = None
        if mobility:
            G = np.swapaxes(inverse, -1, -2)@np.diag([1., 1., 0.])@inverse/(h*h)
            H = np.trace(G, axis1=-2, axis2=-1)[:, None, None]*np.eye(3)+G/3
        result = {}
        for f in phases:
            i = 0 if f == 'g' else 1
            phi, rho = physical['fractions'][:, i], physical['density'][:, i]
            relative = np.zeros((len(e), 3))
            relative[:, :2] = np.einsum('n,eni->ei', q2, velocity[f][t, e]-solid_velocity[t, e])
            W = (J*rho*phi)[:, None]*np.einsum('eij,ej->ei', inverse, relative)
            M = None
            if mobility:
                assert np.all(phi > 0)
                mu, sf = (.05, S) if f == 'g' else (.2, 1-S)
                D = np.eye(3)*(mu*gd/(1e-5*(sf*sf+1e-4)))[:, None, None]+H*(mu*(1-gd)/phi)[:, None, None]
                M = (J*rho)[:, None, None]*(inverse@np.linalg.solve(D, np.swapaxes(inverse, -1, -2)))
            result[f] = dict(mass=physical['masses'][:, i], W=W, M=M,
                             p=physical['pressures'][:, i], rho=rho)
        result['gradS'] = np.zeros((len(e), 3))
        result['gradS'][:, :2] = nod['sg'][t, e, :4]@g1
        return result
    nodes, weights = np.polynomial.legendre.leggauss(3)
    elements = np.arange(count)
    reconstructed = {f:np.zeros_like(elem[('gas' if f == 'g' else 'water')+'_mass_cell']) for f in phases}
    for t in range(len(times)):
        for x, wx in zip(nodes, weights):
            for y, wy in zip(nodes, weights):
                physical = state(t, elements, x, y)
                for f in phases:
                    reconstructed[f][t] += wx*wy/4*physical[f]['mass']
    inventory_defect = max(float(np.max(abs(reconstructed[f]-elem[('gas' if f == 'g' else 'water')+'_mass_cell']))) for f in phases)
    assert inventory_defect < 2e-10
    local, global_defects = {}, {}
    for f in phases:
        mass = elem[('gas' if f == 'g' else 'water')+'_mass_cell']*volume
        share = p['gas_source_fraction'] if f == 'g' else 1-p['gas_source_fraction']
        expected = p['rate']*share*np.r_[0, np.cumsum(np.diff(times)*(times[1:] > p.get('source_start_time', p['dt'])+1e-10))]
        global_defects[f] = float(np.max(abs(mass.sum(axis=1)-mass[0].sum()-expected)))
        assert global_defects[f] < 2e-9
        local[f] = np.diff(mass, axis=0)/np.diff(times)[:, None]
    grid = {tuple(np.rint(x[:4].min(axis=0)/h).astype(int)):e for e, x in enumerate(xy)}
    pairs = []
    for axis in (0, 1):
        pairs.append(np.array([(e, grid[tuple(np.array(ij)+np.eye(2, dtype=int)[axis])])
            for ij, e in grid.items() if tuple(np.array(ij)+np.eye(2, dtype=int)[axis]) in grid], dtype=int))
    work = np.zeros(len(times)-1)
    for t in range(1, len(times)):
        for axis, pair in enumerate(pairs):
            left, right = pair[:, 0], pair[:, 1]
            for point, w in zip(nodes, weights):
                a = state(t, left, 1 if axis == 0 else point, point if axis == 0 else 1, True)
                b = state(t, right, -1 if axis == 0 else point, point if axis == 0 else -1, True)
                for f in phases:
                    jump = a[f]['p']-b[f]['p']
                    penalty = 4/h*.5*(a[f]['M'][:, axis, axis]+b[f]['M'][:, axis, axis])
                    flux = .5*(a[f]['W'][:, axis]+b[f]['W'][:, axis])+penalty*jump
                    work[t-1] += h*w/2*np.sum(penalty*jump*jump)
                    if f == 'g':
                        nu = elem['entropy_viscosity'][t-1]
                        ca, cb = a[f]['rho']*nu[left], b[f]['rho']*nu[right]
                        flux += -.5*(ca*a['gradS'][:, axis]+cb*b['gradS'][:, axis])+4/h*.5*(ca+cb)*(elem['saturation_cell'][t, left]-elem['saturation_cell'][t, right])
                    np.add.at(local[f][t-1], left, h*w/2*flux)
                    np.add.at(local[f][t-1], right, -h*w/2*flux)
        for f in phases:
            share = p['gas_source_fraction'] if f == 'g' else 1-p['gas_source_fraction']
            local[f][t-1] -= source*p['rate']*share*(times[t] > p.get('source_start_time', p['dt'])+1e-10)
            gauge = glob['saturation_gauge'][t] if f == 'g' else glob['pressure_gauge'][t]-(glob['saturation_gauge'][t] if 'saturation_gauge' in glob else 0)
            local[f][t-1] += volume*gauge
    defects = {f:float(np.max(abs(v))) for f, v in local.items()}
    assert max(defects.values()) < 3e-8, defects
    rawS = nod['sg']+(elem['saturation_cell'][:, :, None] if 'saturation_cell' in elem else 0)
    assert rawS.min() >= -1e-10 and rawS.max() <= 1+1e-10
    assert digest(path) == initial_hash
    return dict(case=name, source_integral=float(source.sum()), nonzero_source_cells=int(np.count_nonzero(source)),
        parameters=p, steps=len(times)-1, final_time=float(times[-1]), execution_exit_code=receipt['exit_code'],
        raw_saturation_bounds=[float(rawS.min()), float(rawS.max())], global_phase_mass_defects=global_defects,
        maximum_element_phase_mass_rate_defects=defects, independent_constitutive_mass_defect=inventory_defect,
        maximum_numerical_pressure_work=float(work.max()), time_integrated_numerical_pressure_work=float(np.diff(times)@work),
        library_sha256=receipt['library_sha256'], input_sha256=receipt['input_sha256'],
        execution_receipt_sha256=digest(receipt_path), exodus_sha256=initial_hash)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('names', nargs='+')
    parser.add_argument('--evidence-name', required=True)
    args = parser.parse_args()
    path = Path('validation/evidence/reference-model')/(args.evidence_name+'.json')
    assert not path.exists()
    result = dict(scope='Batched independent constituent inventories and complete intrinsic-flow EG phase ledgers; same scalar audit thresholds; no propagation convergence claim',
        cases=[audit(n) for n in args.names], source_sha256={str(Path(__file__)):digest(__file__),
        'validation/reference_model/model.py':digest('validation/reference_model/model.py'),
        'validation/reference_model/verify_fracture_transport.py':digest('validation/reference_model/verify_fracture_transport.py')})
    path.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
