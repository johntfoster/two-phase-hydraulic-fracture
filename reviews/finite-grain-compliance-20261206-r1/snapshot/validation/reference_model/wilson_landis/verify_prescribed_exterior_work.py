"""Moving-disk aggregate work with prescribed exterior pressure and stress.

This gate uses the scalar constituent potential and reconstructed Q2 fields.
It does not certify individual cell ledgers, the entropy detector, phase
momentum work or the finite-step chemical-energy defect.
"""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import sys
import numpy as np
from netCDF4 import Dataset, chartostring
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from model import Data, evaluate
from circular_mesh import quarter_disk, shape
from exterior_phase_properties import from_reference_data
from verify_exterior_loaded_reference import remote


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def audit(case, name):
    E = Path('validation/evidence/reference-model')
    receipt_path = E/(case+'.json'); receipt = json.loads(receipt_path.read_text())
    assert receipt['exit_code'] == 0
    assert all(sha(p) == h for p, h in receipt['bindings'].items())
    target = E/(name+'.json'); runtime = Path('.agent-runtime/reference-model/wilson-landis')/name
    assert not target.exists() and not runtime.exists(); runtime.mkdir(parents=True)
    points, cells, boundary = quarter_disk(runtime/'disk.msh', cells=receipt['parameters']['cells'],
                                         radial_cells=2*receipt['parameters']['cells'])
    source_mesh = next(p for p in receipt['bindings'] if p.endswith('/disk.msh'))
    assert sha(source_mesh) == sha(runtime/'disk.msh')
    base = Path('build/reference-model/wilson-landis')/case
    with Dataset(base.with_suffix('.e')) as e:
        coordinates = np.stack([e['coordx'][:], e['coordy'][:]], axis=-1)
        lookup = {tuple(np.round(x, 10)): i for i, x in enumerate(points)}
        ex_to_orig = np.array([lookup[tuple(np.round(x, 10))] for x in coordinates]); order = np.argsort(ex_to_orig)
        names = list(chartostring(e['name_nod_var'][:])); enames = list(chartostring(e['name_elem_var'][:]))
        bulk = list(e['eb_prop1'][:]).index(1)+1
        conn = ex_to_orig[np.asarray(e[f'connect{bulk}'][:])-1]
        keys = {tuple(sorted(ids)): k for k, ids in enumerate(conn)}
        elem_order = [keys[tuple(sorted(ids))] for ids in cells]
        nod = {v: np.asarray(e[f'vals_nod_var{names.index(v)+1}'][:])[:, order]
               for v in ['ux', 'uy', 'vgx', 'vgy', 'vwx', 'vwy', 'pw', 'sg']}
        cell = {v: np.asarray(e[f'vals_elem_var{enames.index(v)+1}eb{bulk}'][:])[:, elem_order]
                for v in ['pressure_cell', 'saturation_cell']}
        times = np.asarray(e['time_whole'][:])
    with base.with_suffix('.csv').open() as f:
        rows = list(csv.DictReader(f))
    assert np.max(abs(times-np.array([float(r['time']) for r in rows]))) < 1e-12
    assert abs(times[-1]-receipt['parameters']['end']) < 1e-12
    data = Data(capillary_offset=0., capillary_curvature=.1); damage = .35
    g = -data.shape*np.expm1(np.log((data.shape-1)/data.shape)*(1-damage)**2)
    drag_weight = np.dot(data.G, g)/sum(data.G); shear_weight = 1-drag_weight
    u = np.stack([nod['ux'], nod['uy']], axis=-1)
    velocity = {f: np.stack([nod['v'+f+'x'], nod['v'+f+'y']], axis=-1) for f in ['g', 'w']}
    q, w = np.polynomial.legendre.leggauss(5)
    def state(t, k, xi, eta):
        ids = cells[k]; N, dN = shape(xi, eta); mapping = points[ids].T@dN; G = dN@np.linalg.inv(mapping)
        P = np.array([(1-xi)*(1-eta), (1+xi)*(1-eta), (1+xi)*(1+eta), (1-xi)*(1+eta)])/4
        F = np.eye(3); F[:2, :2] += u[t, ids].T@G; J = np.linalg.det(F)
        S = P@nod['sg'][t, ids[:4]]+cell['saturation_cell'][t, k]
        pw = P@nod['pw'][t, ids[:4]]+cell['pressure_cell'][t, k]
        a = evaluate(F, damage, np.zeros(3), pw, S, data)
        vs = np.zeros(3); Hs = np.zeros((3, 3))
        if t:
            rate = (u[t, ids]-u[t-1, ids])/(times[t]-times[t-1])
            vs[:2] = N@rate; Hs[:2, :2] = rate.T@G
        a.update(F=F, J=J, S=S, pw=pw, x=N@points[ids], N=N, vs=vs, Hs=Hs, det=np.linalg.det(mapping))
        a['heat'] = a['viscous_solid_power'] = a['drag'] = 0.
        for j, f in enumerate(['g', 'w']):
            vf = np.zeros(3); vf[:2] = N@velocity[f][t, ids]
            Hf = np.zeros((3, 3)); Hf[:2, :2] = velocity[f][t, ids].T@G
            spatial = Hf@np.linalg.inv(F); D = (spatial+spatial.T)/2; D -= np.eye(3)*np.trace(D)/3
            mu = .2 if f == 'g' else 1.
            sigma = 2*shear_weight*a['fractions'][j]*mu*D
            a['heat'] += J*np.sum(sigma*D)
            a['viscous_solid_power'] += J*np.sum(sigma*(Hs@np.linalg.inv(F)))
            a['drag'] += J*drag_weight*mu*a['fractions'][j]**2*np.dot(vf-vs, vf-vs)
        return a
    mass = []; records = []; initial_energy = None
    coeff = from_reference_data(data); parameters = receipt['parameters']; assert parameters['direct_follower_load'] == 0
    assert parameters['exterior_coefficients'] == coeff
    Gext = coeff['G']; Kext = coeff['K']; lam = Kext-2*Gext/3; radius = 16.
    Dext = np.zeros((9, 9)); Dext[0, 0] = 2*Gext/radius
    for h in range(4):
        n = 2*(h+1); c = (n-1)*(lam+Gext)/(lam+3*Gext)
        Dext[1+2*h:3+2*h, 1+2*h:3+2*h] = Gext/radius*np.array([[n+1+c, n+1-c], [n+1-c, n+1+c]])
    norms = np.full(9, np.pi*radius/4); norms[0] *= 2
    for t in range(len(times)):
        inventory = np.zeros(2); energy = volume = heat = drag = solid_power = cross = 0.
        min_pore = min_J = min_fraction = float('inf')
        for k, ids in enumerate(cells):
            for i, xi in enumerate(q):
                for j, eta in enumerate(q):
                    a = state(t, k, xi, eta); weight = w[i]*w[j]*a['det']
                    inventory += weight*a['masses']; energy += weight*a['energy']; volume += weight*a['J']
                    min_pore = min(min_pore, sum(a['fractions'])); min_J = min(min_J, a['J'])
                    min_fraction = min(min_fraction, *a['fractions'], *a['solid_phi'])
                    heat += weight*a['heat']; drag += weight*a['drag']; cross += weight*a['viscous_solid_power']
                    if t:
                        step = 1e-4
                        ep = evaluate(a['F']+step*a['Hs'], damage, np.zeros(3), a['pw'], a['S'], data)['potential']
                        em = evaluate(a['F']-step*a['Hs'], damage, np.zeros(3), a['pw'], a['S'], data)['potential']
                        solid_power += weight*(ep-em)/(2*step)
        assert min(min_pore, min_J, min_fraction) > 0
        assert abs(energy-float(rows[t]['energy'])) < 2e-9
        # This preliminary deck requests current_volume only at TIMESTEP_END.
        if t: assert abs(volume-float(rows[t]['current_volume'])) < 2e-9
        assert abs(heat-sum(float(rows[t]['heating_'+f]) for f in ['g', 'w'])) < 2e-10
        for j, f in enumerate(['g', 'w']):
            assert abs(inventory[j]-float(rows[t]['mass_'+f])) < 2e-9
        mass.append(inventory); initial_energy = energy if t == 0 else initial_energy
        amplitudes = np.array([float(rows[t]['modal_'+str(i)]) for i in range(9)])
        modal_rhs = np.zeros(9); exterior_power = load_power = 0.
        far_motion_power = stress_power = 0.
        scale = times[t]/parameters['end']
        far_E, far_stress = remote(Gext,Kext,coeff['B'],parameters['remote_pressure_final']*scale,
            parameters['remote_total_stress_xx_final']*scale,parameters['remote_total_stress_yy_final']*scale)
        far_rate, _ = remote(Gext,Kext,coeff['B'],parameters['remote_pressure_final']/parameters['end'],
            parameters['remote_total_stress_xx_final']/parameters['end'],parameters['remote_total_stress_yy_final']/parameters['end'])
        for k, ids in enumerate(cells):
            for side, (i0, i1, imid) in enumerate([(0, 1, 4), (1, 2, 5), (2, 3, 6), (3, 0, 7)]):
                face = ids[[i0, i1, imid]]
                if not all(abs(np.linalg.norm(points[n])-radius) < 1e-7 for n in face): continue
                for z, weight1 in zip(q, w):
                    xi, eta = [(z, -1), (1, z), (-z, 1), (-1, -z)][side]
                    a = state(t, k, xi, eta); tangent = np.array([z-.5, z+.5, -2*z])@points[face]
                    ds = np.linalg.norm(tangent); normal = np.r_[tangent[1], -tangent[0], 0.]/ds
                    x = np.r_[a['x'], 0.]; r = np.linalg.norm(x); radial = x/r; azimuthal = np.r_[-radial[1], radial[0], 0.]
                    theta = np.arctan2(x[1], x[0]); B = np.zeros((3, 9)); B[:, 0] = radial
                    for h in range(4):
                        n = 2*(h+1); B[:, 1+2*h] = radial*np.cos(n*theta); B[:, 2+2*h] = azimuthal*np.sin(n*theta)
                    circle = radius*np.dot(x, normal)/(r*r)
                    displacement = np.r_[a['N']@u[t, ids], 0.]
                    modal_rhs += weight1*ds*circle*(B.T@(displacement-np.r_[far_E@a['x'],0.]))
                    exterior_power += weight1*ds*circle*np.dot(B@Dext@amplitudes, a['vs'])
                    far_motion_power += weight1*ds*circle*np.dot(B@Dext@amplitudes,np.r_[far_rate@a['x'],0.])
                    stress_power += weight1*ds*np.dot(far_stress@normal[:2],a['vs'][:2])
        modal_error = float(np.max(abs(modal_rhs-norms*amplitudes)))
        assert modal_error < 2e-10, modal_error
        defect = solid_power+cross+exterior_power-stress_power
        if t: assert abs(defect) < 2e-8, (times[t], defect, solid_power, cross, exterior_power, load_power)
        records.append(dict(time=float(times[t]),phase_reference_masses=inventory.tolist(),energy=energy,
            energy_change=energy-initial_energy,minimum_pore=min_pore,minimum_J=min_J,minimum_phase_fraction=min_fraction,
            intrinsic_reference_heating=heat,Darcy_drag_heating=drag,solid_energetic_power=solid_power,
            intrinsic_viscous_power_on_solid=cross,exterior_power=exterior_power-stress_power,homogeneous_exterior_field_power=exterior_power,
            prescribed_far_motion_power=far_motion_power,prescribed_remote_total_stress_power=stress_power,
            prescribed_exterior_applied_power=stress_power-far_motion_power,applied_load_residual_power=load_power,
            aggregate_weak_power_defect=defect,modal_projection_defect=modal_error,
            exterior_energy=float(.5*amplitudes@np.diag(norms)@Dext@amplitudes)))
    mass_defect = float(np.max(abs(np.array(mass)-mass[0])))
    assert mass_defect < 2e-9, mass_defect
    assert max(abs(u[-1].ravel())) > 1e-5, 'No meaningful skeleton motion'
    record = dict(scope=__doc__,case=case,passed=True,maximum_reference_inventory_defect=mass_defect,records=records,
        tolerances=dict(inventory=2e-9,aggregate_weak_power=2e-8,modal_projection=2e-10),
        bindings={str(p):sha(p) for p in [receipt_path, Path(__file__),Path(__file__).parents[1]/'model.py',
            Path(__file__).with_name('circular_mesh.py'),Path(__file__).with_name('exterior_phase_properties.py'),
            Path(__file__).with_name('verify_exterior_loaded_reference.py'),runtime/'disk.msh']})
    target.write_text(json.dumps(record, indent=2)+'\n'); print(target, mass_defect, max(abs(r['aggregate_weak_power_defect']) for r in records))


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('case'); p.add_argument('--name', required=True)
    a = p.parse_args(); audit(a.case, a.name)
