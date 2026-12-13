"""Batched independent inventory, work and EG cell ledgers on graded KGD meshes."""
from pathlib import Path
import argparse, hashlib, json, sys
import numpy as np
from netCDF4 import Dataset, chartostring
from scipy.special import lambertw

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from model import Data, evaluate
from integration_rule import rule
from verify_fracture_transport import shapes


def constitutive_batch(F, inverse, J, d, gradient, pressure, data):
    """Single-solid, single-water specialization of the independent scalar energy."""
    assert data.phi0[1] == 0 and data.mass is None
    assert data.capillary_offset == data.capillary_curvature == 0
    assert np.all(data.rho0 == 1)
    phi, G, K, Ks = data.phi0[0], data.G[0], data.K[0], data.Ks[0]
    spatial = np.einsum('eji,ej->ei', inverse, gradient)
    h = data.Gc[0]/2*(d*d/data.ell[0]+data.ell[0]*np.sum(spatial*spatial, axis=-1))
    chi = d*d*(3-2*d)
    c, x = (phi-K/Ks)/Ks*(1-chi), K/Ks*(1-chi)
    target = x*np.log(J)
    b = c*(pressure+h)
    argument = b/phi*np.exp(target/phi)
    root = lambertw(argument)
    assert np.max(abs(root.imag)) < 1e-12
    mineral = np.exp(target/phi-root.real)
    assert np.all(phi+b*mineral > 0)
    pore = 1-phi*mineral/J
    strain = .5*np.log(np.linalg.eigvalsh(np.swapaxes(F, -1, -2)@F))
    trace = strain.sum(axis=-1)
    lam = K-2*G/3
    plus = lam/2*np.maximum(trace, 0)**2+G*np.sum(np.maximum(strain, 0)**2, axis=-1)
    minus = lam/2*np.minimum(trace, 0)**2+G*np.sum(np.minimum(strain, 0)**2, axis=-1)
    dev = 2*(strain-strain.mean(axis=-1, keepdims=True))
    drained = G/2*np.sum(np.expm1(dev)-dev, axis=-1)+K/2*trace**2
    g = -data.shape[0]*np.expm1(np.log((data.shape[0]-1)/data.shape[0])*(1-d)**2)
    small = plus+minus < 1e-24*(G+K)
    ratio = np.divide(g*plus+minus, plus+minus, out=np.zeros_like(plus), where=~small)
    elastic = np.where(small, g*plus+minus, drained*ratio)
    energy = elastic+c*(pressure+h)**2*mineral**2/2+phi*mineral*h
    bulk = data.fluid_bulk[1]
    density = 1+pressure/bulk if bulk else np.ones_like(pressure)
    assert np.all(density > 0)
    if bulk:
        energy += J*pore*density*bulk*(np.log(density)+1/density-1)
    return J*pore*density, pore, energy


def audit(name, power=False, execution_receipt=None):
    receipt_path = (Path(execution_receipt) if execution_receipt else
                    Path('validation/evidence/reference-model')/(name+'.json'))
    receipt = json.loads(receipt_path.read_text())
    if execution_receipt:
        witness = receipt['interrupted_prefix_witness']
        assert receipt['case'] == name and receipt['exit_code'] is None
        assert witness['matching_simulation_absent'] and all(witness['original_handles_missing'].values())
        for file, expected in witness['sha256'].items():
            assert hashlib.sha256(Path(file).read_bytes()).hexdigest() == expected, file
    p = receipt['parameters']
    bulk = p.get('water_bulk', 0.)
    volume_source = p.get('source_rate_basis') == 'current_volume'
    base = Path('build/reference-model/wilson-landis')/name
    with Dataset(Path(str(base)+'.e')) as mesh:
        nn = list(chartostring(mesh['name_nod_var'][:]))
        en = list(chartostring(mesh['name_elem_var'][:]))
        gn = list(chartostring(mesh['name_glo_var'][:]))
        conn = np.asarray(mesh['connect1'][:])-1
        xy = np.array([mesh['coordx'][:], mesh['coordy'][:]]).T[conn]
        times = np.asarray(mesh['time_whole'][:])
        nod = {n: np.asarray(mesh[f'vals_nod_var{nn.index(n)+1}'][:])[:, conn]
               for n in ('ux', 'uy', 'qx', 'qy', 'd', 'pw')}
        elem = {n: np.asarray(mesh[f'vals_elem_var{en.index(n)+1}eb1'][:]) for n in en}
        glob = dict(zip(gn, np.asarray(mesh['vals_glo_var'][:]).T))
        ids = np.asarray(mesh['elem_num_map'][:])-1
    assert len(times) > 1, 'No accepted step to audit'
    widths = xy[:, :4].max(axis=1)-xy[:, :4].min(axis=1)
    areas = widths.prod(axis=1)
    data = Data(G=np.array([p['G'], 0]), K=np.array([p['K'], 0]),
                Ks=np.array([p['K_s'], 1]), phi0=np.array([p['reference_solid_fraction'], 0]),
                rho0=np.ones(4), fluid_bulk=np.array([0., bulk]),
                Gc=np.array([p['Gc']/p['reference_solid_fraction'], 0]),
                ell=np.array([p['ell_s'], p['ell_s']]), shape=np.array([1.01, 1.01]),
                capillary_offset=0, capillary_curvature=0)
    displacement = np.stack([nod['ux'], nod['uy']], axis=-1)
    flux = np.stack([nod['qx'], nod['qy']], axis=-1)
    grid = {tuple(np.round(x[:4].min(axis=0), 10)): e for e, x in enumerate(xy)}
    owner = np.argmin(ids[np.all(xy[:, :4].min(axis=1) < 1e-10, axis=1)])
    candidates = np.flatnonzero(np.all(xy[:, :4].min(axis=1) < 1e-10, axis=1))
    owner = candidates[owner]
    inlet_pressure = glob['pressure_continuous']+glob['pressure_enrichment']
    inlet_density = 1+inlet_pressure/bulk if bulk else np.ones_like(inlet_pressure)
    assert np.min(inlet_density) > 0
    source_rates = p['source_quarter_rate']*(inlet_density[1:] if volume_source else np.ones(len(times)-1))
    chemical_potential = lambda pressure: bulk*np.log1p(pressure/bulk) if bulk else pressure

    element_stretch = None
    if p.get('apparent_viscosity_geometry') == 'source_Q1_vertex_reconstruction':
        reference = xy[:, :4]
        current = reference[None]+displacement[:, :, :4]
        cross = lambda a, b: a[..., 0]*b[..., 1]-a[..., 1]*b[..., 0]
        area = lambda v: .5*np.sum(cross(v, np.roll(v, -1, axis=-2)), axis=-1)
        def corners(v):
            bottom, right = v[..., 1, :]-v[..., 0, :], v[..., 2, :]-v[..., 3, :]
            left, top = v[..., 3, :]-v[..., 0, :], v[..., 2, :]-v[..., 1, :]
            return np.stack([cross(bottom, left), cross(bottom, top), cross(right, top), cross(right, left)], axis=-1)
        ref, cur = corners(reference), corners(current)
        assert np.min(ref)>0 and np.min(cur)>0
        element_stretch = .7*area(current)/area(reference)+.3*np.max(cur/ref, axis=-1)

    def apparent_viscosity(inverse, t, e):
        stretch = element_stretch[t, e] if element_stretch is not None else 1/np.linalg.norm(inverse[:, 1, :], axis=-1)
        cutoff = p['cutoff_stretch']
        limited = np.maximum(stretch, cutoff)
        scale = limited/(limited-1)
        opening, critical = stretch-1, cutoff-1
        transition = (stretch > 1)&(opening < 2*critical)
        scale = np.where(transition,
            (opening**2+4*cutoff*critical)/(opening**2+4*critical**2), scale)
        np.divide(stretch, opening, out=scale, where=(stretch > 1)&~transition)
        return p['viscosity']*scale**3

    def state(t, e, x, y, mobility=False):
        e = np.atleast_1d(e)
        q2, g2, q1, g1 = shapes(x, y, 2.)
        g2 = g2[None]*2/widths[e, None, :]
        g1 = g1[None]*2/widths[e, None, :]
        F = np.broadcast_to(np.eye(3), (len(e), 3, 3)).copy()
        F[:, :2, :2] += np.einsum('eni,enj->eij', displacement[t, e], g2)
        inverse = np.linalg.inv(F)
        J = np.linalg.det(F)
        assert np.all(J > 0)
        d = np.einsum('n,en->e', q1, nod['d'][t, e, :4])
        pressure = np.einsum('n,en->e', q1, nod['pw'][t, e, :4])+elem['pressure_cell'][t, e]
        # Side flux and mobility use the fluid EOS without a mineral root.
        # Actual inventory and energy are reconstructed at volume points.
        gradient = np.zeros((len(e), 3))
        gradient[:, :2] = np.einsum('enj,en->ej', g1, nod['d'][t, e, :4])
        physical = None if mobility else constitutive_batch(F, inverse, J, d, gradient, pressure, data)
        local_flux = np.zeros((len(e), 3))
        local_flux[:, :2] = np.einsum('n,eni->ei', q2, flux[t, e])
        W = J[:, None]*np.einsum('eij,ej->ei', inverse, local_flux)
        density = 1+pressure/bulk if bulk else np.ones(len(e))
        assert np.all(density > 0)
        if bulk:
            W *= density[:, None]
        M = None
        if mobility:
            mu = apparent_viscosity(inverse, t, e)
            metric = np.swapaxes(inverse, -1, -2)@np.diag([1., 1., 0.])@inverse/widths[e].min(axis=-1)[:, None, None]**2
            H = np.eye(3)*np.trace(metric, axis1=-2, axis2=-1)[:, None, None]+metric/3
            if p.get('printed_trace',False):
                H += metric/3
            D = np.eye(3)*((1-d)**p['darcy_exponent']*p['viscosity']/p['permeability'])[:, None, None]+(d*d*mu)[:, None, None]*H
            M = J[:, None, None]*(inverse@np.linalg.solve(D, np.swapaxes(inverse, -1, -2)))
            if bulk:
                M *= density[:, None, None]
        dissipation = np.zeros(len(e))
        if power and t and not mobility:
            gradq, gradvs = np.zeros((len(e), 3, 3)), np.zeros((len(e), 3, 3))
            gradq[:, :2, :2] = np.einsum('eni,enj->eij', flux[t, e], g2)
            gradvs[:, :2, :2] = np.einsum('eni,enj->eij',
                (displacement[t, e]-displacement[t-1, e])/(times[t]-times[t-1]), g2)
            phi = physical[1]
            rate = (gradq+phi[:, None, None]*gradvs)@inverse
            dilation = np.trace(rate, axis1=-2, axis2=-1)
            rate = (rate+np.swapaxes(rate, -1, -2))/2
            rate -= np.eye(3)*np.trace(rate, axis1=-2, axis2=-1)[:, None, None]/3
            drag = (1-d)**p['darcy_exponent']*p['viscosity']/p['permeability']
            dissipation = J*(drag*np.sum(local_flux*local_flux, axis=-1)+
                             2*d*d*apparent_viscosity(inverse, t, e)*np.sum(rate*rate, axis=(-2, -1)))
            if p.get('printed_trace',False):
                dissipation += J*d*d*apparent_viscosity(inverse,t,e)*dilation*dilation/3
        return (physical[0] if physical is not None else None), W, pressure, M, (physical[2] if physical is not None else None), dissipation

    nodes, weights = rule(p.get('quadrature_order','FIFTH'),p.get('quadrature_type','GAUSS'))
    gauss_points = len(nodes)
    assert p.get('quadrature_points_per_axis', gauss_points) == gauss_points
    reconstructed = np.zeros_like(elem['water_mass_cell'])
    energy, physical_power = np.zeros(len(times)), np.zeros(len(times))
    elements = np.arange(len(xy))
    for t in range(len(times)):
        for x, wx in zip(nodes, weights):
            for y, wy in zip(nodes, weights):
                value = state(t, elements, x, y)
                reconstructed[t] += wx*wy/4*value[0]
                if power:
                    energy[t] += np.sum(areas*wx*wy/4*value[4])
                    physical_power[t] += np.sum(areas*wx*wy/4*value[5])
    mass_defect = float(np.max(abs(reconstructed-elem['water_mass_cell'])))
    assert mass_defect < 2e-10, mass_defect
    masses = reconstructed*areas
    supplied_mass = (np.r_[0., np.cumsum(np.diff(times)*source_rates)] if volume_source else
                     p['source_quarter_rate']*(times-times[0]))
    global_defect = float(np.max(abs(masses.sum(axis=1)-masses[0].sum()-supplied_mass)))
    assert global_defect < 2e-8, global_defect
    local = np.diff(masses, axis=0)/np.diff(times)[:, None]
    work = np.zeros(len(times)-1)
    pairs = []
    for axis in (0, 1):
        neighbors = []
        for e, x in enumerate(xy):
            lower = x[:4].min(axis=0)
            next_lower = lower.copy()
            next_lower[axis] += widths[e, axis]
            neighbor = grid.get(tuple(np.round(next_lower, 10)))
            if neighbor is not None:
                neighbors.append((e, neighbor))
        indices = np.array(neighbors, dtype=int).reshape(-1, 2)
        pairs.append((indices[:, 0], indices[:, 1]))
    for t in range(1, len(times)):
        for axis, (left_ids, right_ids) in enumerate(pairs):
            if not len(left_ids):
                continue
            h = np.minimum(widths[left_ids].min(axis=-1), widths[right_ids].min(axis=-1))
            for s, w in zip(nodes, weights):
                left = state(t, left_ids, 1 if axis == 0 else s, s if axis == 0 else 1, True)
                right = state(t, right_ids, -1 if axis == 0 else s, s if axis == 0 else -1, True)
                jump = left[2]-right[2]
                penalty = 4/h*.5*(left[3][:, axis, axis]+right[3][:, axis, axis])
                rate = .5*(left[1][:, axis]+right[1][:, axis])+penalty*jump
                measure = widths[left_ids, 1-axis]*w/2
                np.add.at(local[t-1], left_ids, measure*rate)
                np.add.at(local[t-1], right_ids, -measure*rate)
                chemical_jump = chemical_potential(left[2])-chemical_potential(right[2]) if bulk else jump
                work[t-1] += np.sum(measure*penalty*jump*chemical_jump)
        local[t-1, owner] -= source_rates[t-1]
        local[t-1] += areas*glob['pressure_gauge'][t]
    cell_defect = float(np.max(abs(local)))
    assert cell_defect < 3e-8, cell_defect
    result = dict(scope='Batched independent finite constitutive mass and complete centered physical/pressure-penalty EG water cell ledger; no propagation agreement claim',
                case=name, execution_exit_code=receipt['exit_code'], accepted_steps=len(times)-1,
                final_time=float(times[-1]), requested_end_time=p['end'],
                independent_constitutive_mass_defect=mass_defect,
                maximum_global_mass_defect=global_defect, maximum_element_mass_rate_defect=cell_defect,
                maximum_numerical_pressure_work=float(work.max()),
                time_integrated_numerical_pressure_work=float(np.diff(times)@work),
                execution_receipt_sha256=hashlib.sha256(receipt_path.read_bytes()).hexdigest(),
                exodus_sha256=hashlib.sha256(Path(str(base)+'.e').read_bytes()).hexdigest())
    result['source_rate_basis'] = 'current_volume' if volume_source else 'reference_mass'
    if execution_receipt:
        result['interrupted_prefix_receipt'] = str(receipt_path)
        result['execution_binding_limitation'] = receipt['historical_execution_binding']
    result['fluid_bulk'] = bulk
    result['supplied_reference_mass'] = float(supplied_mass[-1])
    result['quadrature_order'] = p.get('quadrature_order', 'FIFTH')
    result['quadrature_points_per_axis'] = gauss_points
    result['quadrature_type'] = p.get('quadrature_type','GAUSS')
    result['integration_rule_sha256'] = hashlib.sha256((Path(__file__).resolve().parents[1]/'integration_rule.py').read_bytes()).hexdigest()
    if result['quadrature_type']=='GAUSS':result['gauss_points_per_axis'] = gauss_points
    result['numerical_flux_work_definition'] = 'Sum of pressure-penalty flux times the chemical-potential jump; incompressible limit is penalty times squared pressure jump'
    if power:
        pressure = inlet_pressure
        supplied = source_rates*chemical_potential(pressure[1:])
        pressure_work = source_rates*pressure[1:]/inlet_density[1:]
        dt = np.diff(times)
        defect = supplied-physical_power[1:]-work-np.diff(energy)/dt
        assert np.min(physical_power) >= -1e-15
        result['power_diagnostic'] = dict(
            scope='Legacy shear heating and drag, actual finite stored energy and numerical mass-flux work; source energy uses mass rate times fluid chemical potential; the discrete energy defect is measured, not asserted zero',
            injected_pressure_work=float(dt@pressure_work),
            injected_chemical_work=float(dt@supplied),
            chemical_potential_definition='K_w log(1+p_w/K_w), with reference density one; incompressible limit p_w',
            physical_dissipation=float(dt@physical_power[1:]),
            numerical_pressure_work=float(dt@work),
            stored_energy_increment=float(energy[-1]-energy[0]),
            integrated_energy_balance_defect=float(dt@defect),
            numerical_work_fraction_of_injected_work=float(dt@work/(dt@supplied)),
            maximum_instantaneous_energy_balance_defect=float(np.max(abs(defect))),
            history=[dict(time=float(t), pressure_power=float(pressure_work[i]), source_chemical_power=float(a), physical_dissipation=float(b),
                          numerical_pressure_work=float(c), energy_balance_defect=float(d))
                     for i, (t, a, b, c, d) in enumerate(zip(times[1:], supplied, physical_power[1:], work, defect))])
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('name')
    parser.add_argument('--power', action='store_true')
    parser.add_argument('--evidence-name')
    parser.add_argument('--execution-receipt', help='Explicit recovered interrupted-prefix witness; never a successful execution.')
    args = parser.parse_args()
    before = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    result = audit(args.name, args.power, args.execution_receipt)
    result['driver_sha256'] = before
    result['driver_unchanged_during_audit'] = before == hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    target = Path('validation/evidence/reference-model', (args.evidence_name or args.name+'-batched-mass-audit')+'.json')
    assert not target.exists()
    target.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))
