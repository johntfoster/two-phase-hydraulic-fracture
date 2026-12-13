"""Moving-disk material chemical conjugacy and measured finite-step defect.

Reference masses use the sole finite material. This is a material identity
on saved coupled states, not a cell-ledger or discrete entropy-work gate.
"""
from pathlib import Path
import argparse
import hashlib
import json
import sys
import numpy as np
from netCDF4 import Dataset, chartostring
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from model import Data, evaluate
from circular_mesh import quarter_disk, shape


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def audit(case, work_name, name):
    E = Path('validation/evidence/reference-model'); rp = E/(case+'.json'); wp = E/(work_name+'.json')
    receipt = json.loads(rp.read_text()); work = json.loads(wp.read_text())
    assert receipt['exit_code'] == 0 and work['passed'] and work['case'] == case
    for d in [receipt, work]:
        assert all(sha(p) == h for p, h in d['bindings'].items())
    out = E/(name+'.json'); runtime = Path('.agent-runtime/reference-model/wilson-landis')/name
    assert not out.exists() and not runtime.exists(); runtime.mkdir(parents=True)
    points, cells, _ = quarter_disk(runtime/'disk.msh', cells=receipt['parameters']['cells'],
                                  radial_cells=2*receipt['parameters']['cells'])
    source_mesh = next(p for p in receipt['bindings'] if p.endswith('/disk.msh'))
    assert sha(source_mesh) == sha(runtime/'disk.msh')
    base = Path('build/reference-model/wilson-landis')/case
    with Dataset(base.with_suffix('.e')) as e:
        xy = np.stack([e['coordx'][:], e['coordy'][:]], axis=-1)
        lookup = {tuple(np.round(x, 10)): i for i, x in enumerate(points)}
        indices = np.array([lookup[tuple(np.round(x, 10))] for x in xy]); order = np.argsort(indices)
        names = list(chartostring(e['name_nod_var'][:])); enames = list(chartostring(e['name_elem_var'][:]))
        ib = list(e['eb_prop1'][:]).index(1)+1; conn = indices[np.asarray(e[f'connect{ib}'][:])-1]
        keys = {tuple(sorted(ids)): k for k, ids in enumerate(conn)}; elem_order = [keys[tuple(sorted(ids))] for ids in cells]
        nod = {v: np.asarray(e[f'vals_nod_var{names.index(v)+1}'][:])[:, order] for v in ['ux', 'uy', 'pw', 'sg']}
        cell = {v: np.asarray(e[f'vals_elem_var{enames.index(v)+1}eb{ib}'][:])[:, elem_order]
                for v in ['pressure_cell', 'saturation_cell']}
        times = np.asarray(e['time_whole'][:])
    data = Data(capillary_offset=0., capillary_curvature=.1); damage = .35
    u = np.stack([nod['ux'], nod['uy']], axis=-1); q, w = np.polynomial.legendre.leggauss(5)
    records = []
    for t in range(1, len(times)):
        dt = times[t]-times[t-1]; differential = endpoint_mass_power = energetic_power = energy_rate = 0.
        maximum_local_defect = 0.
        for k, ids in enumerate(cells):
            for i, xi in enumerate(q):
                for j, eta in enumerate(q):
                    N, dN = shape(xi, eta); mapping = points[ids].T@dN; G = dN@np.linalg.inv(mapping)
                    weight = w[i]*w[j]*np.linalg.det(mapping)
                    P = np.array([(1-xi)*(1-eta), (1+xi)*(1-eta), (1+xi)*(1+eta), (1-xi)*(1+eta)])/4
                    def primitive(ti):
                        F = np.eye(3); F[:2, :2] += u[ti, ids].T@G
                        pw = P@nod['pw'][ti, ids[:4]]+cell['pressure_cell'][ti, k]
                        S = P@nod['sg'][ti, ids[:4]]+cell['saturation_cell'][ti, k]
                        return F, pw, S
                    F, pw, S = primitive(t); Fo, po, So = primitive(t-1)
                    H, dp, dS = (F-Fo)/dt, (pw-po)/dt, (S-So)/dt
                    def ev(F, p, S): return evaluate(F, damage, np.zeros(3), p, S, data)
                    a, old = ev(F, pw, S), ev(Fo, po, So)
                    eps = 1e-4
                    plus, minus = ev(F+eps*H, pw+eps*dp, S+eps*dS), ev(F-eps*H, pw-eps*dp, S-eps*dS)
                    tangent_energy = (plus['energy']-minus['energy'])/(2*eps)
                    tangent_mass = (plus['masses']-minus['masses'])/(2*eps)
                    potential_power = (ev(F+eps*H, pw, S)['potential']-ev(F-eps*H, pw, S)['potential'])/(2*eps)
                    pressures = np.array([a['pg'], pw]); chemical = data.fluid_bulk/data.rho0[2:]*np.log1p(pressures/data.fluid_bulk)
                    defect = tangent_energy-potential_power-np.dot(chemical, tangent_mass)
                    maximum_local_defect = max(maximum_local_defect, abs(defect))
                    differential += weight*defect; energetic_power += weight*potential_power
                    endpoint_mass_power += weight*np.dot(chemical, (a['masses']-old['masses'])/dt)
                    energy_rate += weight*(a['energy']-old['energy'])/dt
        assert maximum_local_defect < 1e-9 and abs(differential) < 1e-8, (maximum_local_defect, differential)
        assert abs(energetic_power-work['records'][t]['solid_energetic_power']) < 1e-9
        finite_defect = energetic_power+endpoint_mass_power-energy_rate
        records.append(dict(time=float(times[t]),maximum_local_differential_conjugacy_defect=maximum_local_defect,
            integrated_differential_conjugacy_defect=differential,energetic_solid_power=energetic_power,
            endpoint_mass_chemical_power=endpoint_mass_power,backward_Euler_energy_rate=energy_rate,
            finite_step_chemical_energy_defect=finite_defect))
    out.write_text(json.dumps(dict(scope=__doc__,case=case,passed=True,records=records,
        chemical_potential='K_f/rho_f0 * log(1+pbar_f/K_f)',
        interpretation='Finite-step defect is measured, not constrained to zero or identified as physical heating.',
        tolerances=dict(local_differential=1e-9,integrated_differential=1e-8,solid_power_cross_check=1e-9),
        bindings={str(p):sha(p) for p in [rp,wp,Path(__file__),Path(__file__).parents[1]/'model.py',
            Path(__file__).with_name('circular_mesh.py'),runtime/'disk.msh']}), indent=2)+'\n')
    print(out, records)


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('case'); p.add_argument('--work', required=True); p.add_argument('--name', required=True)
    a = p.parse_args(); audit(a.case, a.work, a.name)
