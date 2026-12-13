"""Independent moving finite A/B gas/water EG ledgers and phase weak work.

Reconstruct reference phase fluxes, tensor pressure penalties and accepted-
state entropy coefficients. Numerical chemical work and finite-step energy
errors are measured separately from physical intrinsic/Darcy heating.
"""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from model import Data, evaluate
import numpy as np
from netCDF4 import Dataset, chartostring
from circular_mesh import quarter_disk, shape


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def audit(name, evidence_name, require_negative_controls=False):
    E = Path('validation/evidence/reference-model'); rp = E/(name+'.json')
    receipt = json.loads(rp.read_text()); p = receipt['parameters']; assert receipt['exit_code'] == 0
    assert all(sha(f) == h for f, h in receipt['bindings'].items())
    target = E/(evidence_name+'.json'); runtime = Path('.agent-runtime/reference-model/wilson-landis')/evidence_name
    assert not target.exists() and not runtime.exists(); runtime.mkdir(parents=True)
    points, cells, boundary = quarter_disk(runtime/'disk.msh', cells=p['cells'], radial_cells=2*p['cells'])
    old_mesh = next(Path(f) for f in receipt['bindings'] if f.endswith('/disk.msh'))
    assert sha(old_mesh) == sha(runtime/'disk.msh')
    base = Path('build/reference-model/wilson-landis')/name
    with Dataset(base.with_suffix('.e')) as e:
        xy = np.array([e['coordx'][:], e['coordy'][:]]).T
        lookup = {tuple(np.round(x, 10)): i for i, x in enumerate(points)}
        ex_to_orig = np.array([lookup[tuple(np.round(x, 10))] for x in xy]); orig_to_ex = np.argsort(ex_to_orig)
        names = list(chartostring(e['name_nod_var'][:])); enames = list(chartostring(e['name_elem_var'][:]))
        times = np.asarray(e['time_whole'][:]); bulk = list(e['eb_prop1'][:]).index(1)+1
        conn = ex_to_orig[np.asarray(e[f'connect{bulk}'][:])-1]
        keys = {tuple(sorted(map(int, ids))): k for k, ids in enumerate(conn)}
        order = [keys[tuple(sorted(map(int, ids)))] for ids in cells]
        def nodal(v):
            return np.asarray(e[f'vals_nod_var{names.index(v)+1}'][:])[:, orig_to_ex]
        def elem(v):
            return np.asarray(e[f'vals_elem_var{enames.index(v)+1}eb{bulk}'][:])[:, order]
        nod = {v: nodal(v) for v in ['pw', 'sg', 'ux', 'uy', 'vgx', 'vgy', 'vwx', 'vwy']}
        cell = {v: elem(v) for v in ['pressure_cell', 'saturation_cell', 'entropy_viscosity', 'entropy_residual',
                                    'linear_viscosity', 'transport_speed', 'cell_h', 'gas_mass_cell', 'water_mass_cell']}
        low = list(e['eb_prop1'][:]).index(10)+1
        conn_low = ex_to_orig[np.asarray(e[f'connect{low}'][:])-1]
        low_keys = [tuple(sorted(map(int, ids))) for ids in conn_low]
        reactions = {f: dict(zip(low_keys, np.asarray(e[f'vals_elem_var{enames.index("reaction_"+f)+1}eb{low}'][:]).T))
                     for f in ['g', 'w']}
    with base.with_suffix('.csv').open() as f:
        rows = list(csv.DictReader(f))
    assert np.max(abs(times-np.array([float(r['time']) for r in rows]))) < 1e-12
    assert abs(times[-1]-p['end']) < 1e-12
    assert not p['incompressible']
    data = Data(capillary_offset=0., capillary_curvature=.1); damage = .35
    K = dict(zip(['g', 'w'], data.fluid_bulk)); rho0 = dict(zip(['g', 'w'], data.rho0[2:]))
    degradation = -data.shape*np.expm1(np.log((data.shape-1)/data.shape)*(1-damage)**2)
    drag_weight = np.dot(data.G, degradation)/sum(data.G); shear_weight = 1-drag_weight
    displacements = np.stack([nod['ux'], nod['uy']], axis=-1)
    mu = {'g': .2, 'w': 1.}; count = len(cells); nt = len(times)
    velocities = {f: np.stack([nod['v'+f+a] for a in ['x', 'y']], axis=-1) for f in ['g', 'w']}
    h = np.array([min(np.linalg.norm(points[a]-points[b]) for j, a in enumerate(ids[:4]) for b in ids[:4][j+1:]) for ids in cells])
    assert np.max(abs(cell['cell_h']-h[None, :])) < 1e-11
    q, w = np.polynomial.legendre.leggauss(5)

    def primitive(t, k, xi, eta):
        ids = cells[k]; xy = points[ids]; N, dN = shape(xi, eta); mapping = xy.T@dN
        inv = np.linalg.inv(mapping); G = dN@inv
        P = np.array([(1-xi)*(1-eta), (1+xi)*(1-eta), (1+xi)*(1+eta), (1-xi)*(1+eta)])/4
        dP = np.array([[-(1-eta), -(1-xi)], [(1-eta), -(1+xi)], [(1+eta), (1+xi)], [-(1+eta), (1-xi)]])/4
        GP = dP@inv
        S = P@nod['sg'][t, ids[:4]]+cell['saturation_cell'][t, k]
        pw = P@nod['pw'][t, ids[:4]]+cell['pressure_cell'][t, k]
        gs = GP.T@nod['sg'][t, ids[:4]]; gp = GP.T@nod['pw'][t, ids[:4]]
        F = np.eye(3); F[:2, :2] += displacements[t, ids].T@G
        physical = evaluate(F, damage, np.zeros(3), pw, S, data)
        return dict(S=S, pw=pw, gs=gs, gp=gp, P=P, GP=GP, N=N, G=G, x=N@xy,
                    det=np.linalg.det(mapping), mapping_inverse=inv, F=F, J=np.linalg.det(F),
                    inverse=np.linalg.inv(F), physical=physical)

    def state(t, k, xi, eta):
        result = primitive(t, k, xi, eta); ids = cells[k]
        F, J, inverse = result['F'], result['J'], result['inverse']
        result['pore'] = sum(result['physical']['fractions'])
        vs = np.zeros(2); Hs = np.zeros((3, 3))
        if t:
            udot = (displacements[t, ids]-displacements[t-1, ids])/(times[t]-times[t-1])
            vs = result['N']@udot; Hs[:2, :2] = udot.T@result['G']
        result['vs'] = vs; result['solid_spatial_gradient'] = Hs@inverse
        fraction_gradient = np.zeros((2, 2))
        if t:
            # Differentiate the independent scalar mineral solution along the
            # local polynomial fields; this also includes nonuniform F.
            step = 1e-4
            for j, direction in enumerate([(step, 0), (0, step)]):
                plus = primitive(t, k, xi+direction[0], eta+direction[1])['physical']['fractions']
                minus = primitive(t, k, xi-direction[0], eta-direction[1])['physical']['fractions']
                fraction_gradient[:, j] = (plus-minus)/(2*step)
            fraction_gradient = fraction_gradient@result['mapping_inverse']@inverse[:2, :2]
        metric = inverse.T@np.diag([1., 1., 0.])@inverse/h[k]**2
        symbol = np.eye(3)*np.trace(metric)+metric/3
        for j, f in enumerate(['g', 'w']):
            phi = result['physical']['fractions'][j]
            pressure = result['pw']+(.1*result['S'] if f == 'g' else 0.)
            rho = rho0[f]*(1+pressure/K[f]); gradient_pressure = result['gp']+(.1*result['gs'] if f == 'g' else 0.)
            v = result['N']@velocities[f][t, ids]; Hf = np.zeros((3, 3)); Hf[:2, :2] = velocities[f][t, ids].T@result['G']
            spatial = Hf@inverse; strain = (spatial+spatial.T)/2; strain -= np.eye(3)*np.trace(strain)/3
            sigma = 2*shear_weight*phi*mu[f]*strain
            relative = np.r_[v-vs, 0.]; reference_relative = inverse@relative
            resistance = np.eye(3)*(drag_weight*mu[f])+symbol*(shear_weight*mu[f]/phi)
            response = np.linalg.inv(resistance)
            mobility = J*rho*inverse@response@inverse.T
            speed = inverse@(np.eye(3)-response*(drag_weight*mu[f]))@relative
            result[f] = dict(phi=phi, pressure=pressure, rho=rho, mass=result['physical']['masses'][j], v=v,
                relative=v-vs, gradient=spatial, relative_gradient=spatial-Hs@inverse,
                fraction_gradient=fraction_gradient[j], volume_flux=(J*phi*reference_relative)[:2],
                flux=(J*phi*rho*reference_relative)[:2], chem=K[f]/rho0[f]*np.log1p(pressure/K[f]),
                grad_chem=gradient_pressure/rho, mobility=mobility[:2, :2], speed=speed[:2],
                heating=J*np.sum(sigma*strain), cross=J*np.sum(sigma*(Hs@inverse)),
                drag=J*drag_weight*mu[f]*phi**2*np.dot(relative, relative))
        return result

    def rate(t, k, s, xi, eta):
        old = primitive(t-1, k, xi, eta); A, B = s['F'], old['F']
        delta_J = ((A[0,0]-B[0,0])*A[1,1]+B[0,0]*(A[1,1]-B[1,1])
                   -(A[0,1]-B[0,1])*A[1,0]-B[0,1]*(A[1,0]-B[1,0]))
        delta_volume = delta_J-np.dot(data.phi0, s['physical']['volumes']-old['physical']['volumes'])
        volume = s['J']*s['pore']; ds = s['S']-old['S']; dp = s['pw']-old['pw']; out = {}
        for j, f in enumerate(['g', 'w']):
            saturation = s['S'] if f == 'g' else 1-s['S']; old_sat = old['S'] if f == 'g' else 1-old['S']
            delta_sat = ds if f == 'g' else -ds; delta_pressure = dp+(.1*ds if f == 'g' else 0.)
            old_pressure = old['pw']+(.1*old['S'] if f == 'g' else 0.)
            old_rho = rho0[f]*(1+old_pressure/K[f])
            delta = old_rho*(old_sat*delta_volume+volume*delta_sat)+volume*saturation*rho0[f]*delta_pressure/K[f]
            out[f] = delta/(times[t]-times[t-1])
        return out

    volume = np.zeros(count); mass = {f: np.zeros((nt, count)) for f in ['g', 'w']}
    energy = np.zeros(nt); means_entropy = np.zeros((nt, count)); bounds = [1., 0., float('inf')]
    volume_states = {}
    for k in range(count):
        for i, xi in enumerate(q):
            for j, eta in enumerate(q):
                for t in range(nt):
                    s = state(t, k, xi, eta); weight = w[i]*w[j]*s['det']; volume_states[t, k, i, j] = (s, weight)
                    if t == 0: volume[k] += weight
                    bounds = [min(bounds[0], s['S']), max(bounds[1], s['S']), min(bounds[2], s['g']['rho'], s['w']['rho'])]
                    for f in ['g', 'w']: mass[f][t, k] += weight*s[f]['mass']
                    energy[t] += weight*s['physical']['energy']
                    means_entropy[t, k] -= weight*np.log(np.clip(s['S'], 0, 1)*(1-np.clip(s['S'], 0, 1))+1e-4)
    means_entropy /= volume[None, :]
    spread = np.maximum(np.ptp(means_entropy, axis=1), 1e-8)
    assert np.max(abs(spread-np.array([float(r['entropy_spread']) for r in rows]))) < 2e-10
    assert bounds[0] > 0 and bounds[1] < 1 and bounds[2] > 0, bounds
    corner_S = nod['sg'][:, cells[:, :4]]+cell['saturation_cell'][:, :, None]
    corner_pw = nod['pw'][:, cells[:, :4]]+cell['pressure_cell'][:, :, None]
    assert corner_S.min() > 0 and corner_S.max() < 1
    corner_rho = {'g': rho0['g']*(1+(corner_pw+.1*corner_S)/K['g']) if K['g'] else np.ones_like(corner_S),
                  'w': rho0['w']*(1+corner_pw/K['w']) if K['w'] else np.ones_like(corner_S)}
    assert min(float(r.min()) for r in corner_rho.values()) > 0
    for f, kind in [('g', 'gas'), ('w', 'water')]:
        assert np.max(abs(mass[f]/volume[None, :]-cell[kind+'_mass_cell'])) < 2e-12
        assert np.max(abs(mass[f].sum(axis=1)-mass[f][0].sum())) < 2e-9
        # Some preliminary inputs did not request the INITIAL scalar integral.
        assert np.max(abs(mass[f].sum(axis=1)[1:]-np.array([float(r['mass_'+f]) for r in rows])[1:])) < 2e-9
    assert np.max(abs(energy[1:]-np.array([float(r['energy']) for r in rows])[1:])) < 2e-11
    sides = {}
    for k, ids in enumerate(cells):
        for side, (a, b, mid) in enumerate([(0, 1, 4), (1, 2, 5), (2, 3, 6), (3, 0, 7)]):
            ids_side = ids[[a, b, mid]]
            sides.setdefault(tuple(sorted(map(int, ids_side))), []).append((k, side, ids_side))
    def face_state(t, item, z):
        k, side, ids = item
        xi, eta = [(z, -1), (1, z), (-z, 1), (-1, -z)][side]
        s = state(t, k, xi, eta); tangent = np.array([z-.5, z+.5, -2*z])@points[ids]
        length = np.linalg.norm(tangent); normal = np.array([tangent[1], -tangent[0]])/length
        return s, length, normal

    records = []; sensor_errors = []; max_pair = 0.
    for t in range(nt):
        jumps = np.zeros(count)
        for adjacent in sides.values():
            if len(adjacent) != 2: continue
            a, b = adjacent; k, l = a[0], b[0]
            for z in q:
                se, _, n = face_state(t, a, z); sn, _, _ = face_state(t, b, -z)
                jump_flux = np.dot(se['g']['flux']-sn['g']['flux'], n)
                sat_jump = abs(se['S']-sn['S'])
                speed = max(abs(np.dot(se['g']['speed'], n)), abs(np.dot(sn['g']['speed'], n)))
                value = (abs(jump_flux)/min(se['J']*se['pore']*se['g']['rho'], sn['J']*sn['pore']*sn['g']['rho'])+speed*sat_jump)/min(h[k], h[l])
                jumps[k] = max(jumps[k], value); jumps[l] = max(jumps[l], value)
        for k, ids in enumerate(cells):
            states = [volume_states[t, k, i, j] for i in range(5) for j in range(5)]
            center = points[ids[:4]].mean(axis=0)
            X = np.array([np.r_[1., (s['x']-center)/h[k]] for s, _ in states])
            weights = np.array([v for _, v in states]); flux = np.array([s['g']['flux'] for s, _ in states])
            fit = np.linalg.lstsq(X*np.sqrt(weights)[:, None], flux*np.sqrt(weights)[:, None], rcond=None)[0]
            divergence = (fit[1, 0]+fit[2, 1])/h[k]; expected = np.zeros(4)
            for qp, (s, weight) in enumerate(states):
                speed = np.linalg.norm(s['g']['speed']); length = h[k]
                if speed > 1e-30:
                    projections = points[ids[:4]]@(s['g']['speed']/speed); length = max(np.ptp(projections), 1e-6)
                # The parent detector differences reconstructed inventories.
                # Keep the stable PDE increment separate from this diagnostic.
                old = volume_states[t-1, k, qp//5, qp % 5][0] if t else None
                stored = (s['g']['mass']-old['g']['mass'])/(times[t]-times[t-1]) if t else 0.
                saturation = np.clip(s['S'], 0, 1)
                derivative = abs((2*saturation-1)/(saturation*(1-saturation)+1e-4))
                residual = derivative*max(abs(stored+divergence)/(s['J']*s['g']['rho']*max(s['pore'], 1e-3)), jumps[k])
                cap = 2*length*speed
                expected += weight*np.array([min(cap, length*length*residual/spread[t]), residual, cap, speed])/volume[k]
            actual = np.array([cell[v][t, k] for v in ['entropy_viscosity', 'entropy_residual', 'linear_viscosity', 'transport_speed']])
            sensor_errors.append(float(np.max(abs(actual-expected)/np.maximum(1., abs(expected)))))
        if t == 0: continue
        cg = {f: np.zeros(len(points)) for f in ['g', 'w']}; residual = {f: np.zeros(count) for f in ['g', 'w']}
        current_viscosity_delta = np.zeros(count); continuous_adjoint = np.zeros(len(points))
        heating = {f: 0. for f in ['g', 'w']}; body = pressure_volume = fraction_work = pressure_boundary = reaction_work = 0.
        viscous_cross = drag_heat = 0.
        chemical_rate = numerical_work = entropy_work = 0.; normal_moments = {'g': [], 'w': []}
        pressure_gauge = float(rows[t]['pressure_gauge_value']); saturation_gauge = float(rows[t]['saturation_gauge_value'])
        cg_gauge = float(rows[t].get('pressure_mean_gauge_value', 0))
        for k, ids in enumerate(cells):
            for i in range(5):
                for j in range(5):
                    s, weight = volume_states[t, k, i, j]; rates = rate(t, k, s, q[i], q[j])
                    for f in ['g', 'w']:
                        a = s[f]; cg[f][ids[:4]] += weight*(rates[f]*s['P']-s['GP']@a['flux'])
                        residual[f][k] += weight*rates[f]
                        heating[f] += weight*a['heating']; viscous_cross += weight*a['cross']; drag_heat += weight*a['drag']
                        grad_phi = a['fraction_gradient']
                        pressure_volume -= weight*s['J']*a['pressure']*(a['phi']*np.trace(a['relative_gradient'])+np.dot(grad_phi, a['relative']))
                        chemical_rate += weight*a['chem']*rates[f]
                    D = s['g']['rho']*cell['entropy_viscosity'][t-1, k]
                    cg['g'][ids[:4]] += weight*D*(s['GP']@s['gs'])
                    cg['w'][ids[:4]] += weight*cg_gauge*s['P']
                    entropy_work += weight*D*np.dot(s['gs'], s['g']['grad_chem'])
            residual['g'][k] += saturation_gauge*volume[k]
            residual['w'][k] += (pressure_gauge-saturation_gauge)*volume[k]
        for key, adjacent in sides.items():
            a = adjacent[0]; k = a[0]; moments = {'g': 0., 'w': 0.}
            for z, weight in zip(q, w):
                se, length, ne = face_state(t, a, z)
                if len(adjacent) == 1:
                    for f in ['g', 'w']:
                        normal_flux = np.dot(se[f]['volume_flux'], ne)
                        moments[f] += weight*length*normal_flux
                        pressure_boundary += weight*length*se[f]['pressure']*normal_flux
                        reaction_work += weight*length*reactions[f][key][t]*normal_flux
                    continue
                b = adjacent[1]; l = b[0]; sn, length_n, nn = face_state(t, b, -z)
                for f in ['g', 'w']:
                    fe, fn = se[f], sn[f]
                    tau = 4/min(h[k], h[l])*.5*(ne@fe['mobility']@ne+ne@fn['mobility']@ne)
                    dp = fe['pressure']-fn['pressure']
                    flux_e = .5*np.dot(fe['flux']+fn['flux'], ne)+tau*dp
                    flux_n = .5*np.dot(fn['flux']+fe['flux'], nn)-tau*dp
                    residual[f][k] += weight*length*flux_e; residual[f][l] += weight*length_n*flux_n
                    max_pair = max(max_pair, abs(weight*(length*flux_e+length_n*flux_n)))
                    numerical_work += weight*length*tau*dp*(fe['chem']-fn['chem'])
                    fraction_work += weight*length*.5*(fe['pressure']+fn['pressure'])*(fe['phi']-fn['phi'])*np.dot(.5*(fe['relative']+fn['relative']), (se['J']*se['inverse'].T[:2,:2]+sn['J']*sn['inverse'].T[:2,:2])@ne*.5)
                De = se['g']['rho']*cell['entropy_viscosity'][t-1, k]
                Dn = sn['g']['rho']*cell['entropy_viscosity'][t-1, l]
                jump = cell['saturation_cell'][t, k]-cell['saturation_cell'][t, l]
                entropy_e = -.5*np.dot(De*se['gs']+Dn*sn['gs'], ne)+4/min(h[k], h[l])*.5*(De+Dn)*jump
                entropy_n = -.5*np.dot(Dn*sn['gs']+De*se['gs'], nn)-4/min(h[k], h[l])*.5*(De+Dn)*jump
                residual['g'][k] += weight*length*entropy_e; residual['g'][l] += weight*length_n*entropy_n
                current_De = se['g']['rho']*cell['entropy_viscosity'][t, k]
                current_Dn = sn['g']['rho']*cell['entropy_viscosity'][t, l]
                current_flux = -.5*np.dot(current_De*se['gs']+current_Dn*sn['gs'], ne)+4/min(h[k], h[l])*.5*(current_De+current_Dn)*jump
                current_viscosity_delta[k] += weight*length*(current_flux-entropy_e)
                current_viscosity_delta[l] -= weight*length_n*(current_flux-entropy_e)
                for c, n, D, jj, s, item, lf in [(k, ne, De, jump, se, a, length), (l, nn, Dn, -jump, sn, b, length_n)]:
                    ff = entropy_e if c == k else entropy_n
                    adjoint = -.5*weight*lf*D*(s['GP']@n)*jj
                    continuous_adjoint[cells[c][:4]] += adjoint
                    cg['g'][cells[c][:4]] += weight*lf*ff*s['P']+adjoint
                entropy_work += weight*length*(entropy_e*(se['g']['chem']-sn['g']['chem'])-
                    .5*np.dot(De*se['g']['grad_chem']+Dn*sn['g']['grad_chem'], ne)*jump)
            if len(adjacent) == 1:
                for f in ['g', 'w']: normal_moments[f].append(moments[f])
        total_heat = sum(heating.values())
        weak_work = total_heat-viscous_cross+drag_heat+pressure_volume+fraction_work+pressure_boundary+reaction_work-body
        scale = max(abs(body), total_heat+drag_heat, abs(viscous_cross), 1e-20)
        phase_records = {}
        for f in ['g', 'w']:
            local = float(np.max(abs(residual[f]))); continuous = float(np.max(abs(cg[f])))
            assert local < 3e-11 and continuous < 3e-11, (t, f, local, continuous)
            assert max(abs(np.array(normal_moments[f]))) < 3e-11
            compiled = float(rows[t]['heating_'+f]); assert abs(heating[f]-compiled)/max(compiled, 1e-20) < 2e-9
            phase_records[f] = dict(maximum_cell_mass_residual=local, maximum_CG_mass_residual=continuous,
                maximum_normal_volume_flux_moment=float(max(abs(np.array(normal_moments[f])))), heating=heating[f])
        assert abs(weak_work)/scale < 2e-8, (t, weak_work, scale)
        assert max(abs(pressure_gauge), abs(saturation_gauge), abs(cg_gauge)) < 3e-11
        energy_rate = (energy[t]-energy[t-1])/(times[t]-times[t-1])
        records.append(dict(time=float(times[t]), phases=phase_records, body_work=body, pressure_volume_work=pressure_volume, intrinsic_solid_cross_work=viscous_cross, Darcy_drag_heating=drag_heat,
            pressure_fraction_face_work=fraction_work, boundary_pressure_lift_work=pressure_boundary,
            boundary_reaction_work=reaction_work, relative_momentum_work_defect=abs(weak_work)/scale,
            energy_rate=energy_rate, endpoint_mass_chemical_power=chemical_rate,
            backward_Euler_energy_defect_not_closed=chemical_rate+viscous_cross-total_heat-drag_heat-energy_rate, numerical_pressure_work=numerical_work,
            entropy_diffusion_chemical_work=entropy_work,
            discrete_chemical_power_defect=body-total_heat+viscous_cross-drag_heat-chemical_rate-numerical_work-entropy_work,
            current_instead_of_frozen_viscosity_cell_residual=float(np.max(abs(residual['g']+current_viscosity_delta))),
            omitted_continuous_adjoint_residual=float(np.max(abs(cg['g']-continuous_adjoint))),
            omitted_pressure_fraction_face_relative_work_defect=abs(weak_work-fraction_work)/scale,
            omitted_boundary_pressure_lift_relative_work_defect=abs(weak_work-pressure_boundary)/scale))
    assert np.max(cell['entropy_viscosity'][1:]) > 0
    assert max_pair < 3e-11
    negative_controls = {k: max(r[k] for r in records) for k in [
        'current_instead_of_frozen_viscosity_cell_residual', 'omitted_continuous_adjoint_residual',
        'omitted_pressure_fraction_face_relative_work_defect', 'omitted_boundary_pressure_lift_relative_work_defect']}
    if require_negative_controls:
        assert negative_controls['current_instead_of_frozen_viscosity_cell_residual'] > 3e-11
        assert negative_controls['omitted_continuous_adjoint_residual'] > 3e-11
        assert negative_controls['omitted_pressure_fraction_face_relative_work_defect'] > 2e-8
        assert negative_controls['omitted_boundary_pressure_lift_relative_work_defect'] > 2e-8
    result = dict(scope=__doc__, case=name, records=records, minimum_saturation=bounds[0], maximum_saturation=bounds[1],
        minimum_intrinsic_density=bounds[2], independent_entropy_sensor_maximum_scaled_error=max(sensor_errors),
        maximum_prepared_entropy_viscosity=float(np.max(cell['entropy_viscosity'])), viscosity_used='previous accepted saved state',
        paired_physical_facet_maximum_defect=max_pair,
        global_phase_inventory_defects={f: float(np.max(abs(mass[f].sum(axis=1)-mass[f][0].sum()))) for f in ['g', 'w']},
        initial_scalar_integrals_requested=all(float(rows[0]['mass_'+f]) > 0 for f in ['g', 'w']),
        raw_corner_saturation_bounds=[float(corner_S.min()), float(corner_S.max())],
        raw_corner_density_minimum=min(float(r.min()) for r in corner_rho.values()),
        negative_controls=negative_controls, negative_controls_required=require_negative_controls,
        physical_phase_and_weak_work_gates_passed=True,
        entropy_sensor_error_threshold=2e-7, entropy_sensor_gate_passed=max(sensor_errors) < 2e-7,
        overall_audit_passed=max(sensor_errors) < 2e-7,
        limitation='Momentum weak work and FE mass rows are asserted. The finite-step chemical energy defect is measured; it is not asserted zero or counted as physical heating.',
        bindings={str(f): sha(f) for f in [rp, Path(__file__), Path(__file__).with_name('circular_mesh.py'), Path(__file__).parents[1]/'model.py', runtime/'disk.msh']})
    target.write_text(json.dumps(result, indent=2)+'\n'); print(target, max(sensor_errors), flush=True)
    assert result['entropy_sensor_gate_passed'], max(sensor_errors)


def main():
    parser = argparse.ArgumentParser(); parser.add_argument('case'); parser.add_argument('--name', required=True)
    parser.add_argument('--require-negative-controls', action='store_true')
    args = parser.parse_args(); audit(args.case, args.name, args.require_negative_controls)


if __name__ == '__main__':
    main()
