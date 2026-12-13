"""Independent intact mineral inventory and centered EG cell/continuous rows.

Use the scalar Lambert root of the accepted intact energy on saved EDGE3
fields. Include the shared interior pressure penalty and reservoir flux.
Keep the existing consolidation mass tolerances. Positive quadrature and end
samples do not establish positivity between samples or a fracture-flow range.
"""
from pathlib import Path
import argparse, hashlib, json
import numpy as np
from scipy.special import lambertw
from netCDF4 import Dataset, chartostring


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('case'); p.add_argument('--name', required=True); a = p.parse_args()
    E = Path('validation/evidence/reference-model'); receipt = E/(a.case+'.json')
    run = json.loads(receipt.read_text()); parameters = run['parameters']
    assert run['exit_code'] == 0 and run['all_ranks_library_verified'] and run['library_unchanged']
    assert parameters['beta_s'] == 0 and parameters['material_interface'] == 'one_solid_s_g_w'
    sha = lambda path: hashlib.sha256(Path(path).read_bytes()).hexdigest()
    for path, digest in run['bindings'].items(): assert sha(path) == digest, path
    field = Path('build/reference-model')/(a.case+'.e')
    with Dataset(field) as f:
        conn = np.asarray(f['connect1'][:], dtype=int)-1; assert conn.shape[1] == 3
        X = np.asarray(f['coordx'][:]); h = X[conn[:, 1]]-X[conn[:, 0]]
        assert np.all(h > 0)
        np.testing.assert_allclose(X[conn[:, 2]], (X[conn[:, 0]]+X[conn[:, 1]])/2, atol=1e-12)
        times = np.asarray(f['time_whole'][:])
        names = list(chartostring(f['name_nod_var'][:]))
        nod = {n: np.asarray(f[f'vals_nod_var{i+1}'][:])[:, conn] for i, n in enumerate(names)}
        enames = list(chartostring(f['name_elem_var'][:]))
        pc = np.asarray(f[f'vals_elem_var{enames.index("pressure_cell")+1}eb1'][:])
    assert np.max(abs(nod['damage'])) == 0
    assert len(conn) == parameters['cells'] and len(times) == parameters['steps']+1
    phi, b, Ks = .9, parameters['K']/parameters['Ks'], parameters['Ks']
    C = (phi-b)/Ks; minimum_J = 1.; minimum_pore = 1.; minimum_density = 1.
    nt, ne = len(times), len(conn)
    masses = np.zeros((nt, ne)); moments = np.zeros((nt, ne, 2)); gradients = np.zeros_like(moments)
    def state(xi):
        nonlocal minimum_J, minimum_pore, minimum_density
        N = np.array([(1-xi)/2, (1+xi)/2])
        N2 = np.array([xi*(xi-1)/2, xi*(xi+1)/2, 1-xi*xi])
        B2 = 2/h[:, None]*np.array([xi-.5, xi+.5, -2*xi])
        J = 1+np.einsum('ei,tei->te', B2, nod['u'])
        pressure = np.einsum('i,tei->te', N, nod['pw'][:, :, :2])+pc
        rho = 1+pressure/parameters['Kfluid']
        assert np.all(J > 0) and np.all(rho > 0)
        r0 = J**(b/phi); argument = C*pressure*r0/phi
        assert np.all(argument > -1/np.e)
        W = lambertw(argument); assert np.max(abs(W.imag)) < 1e-12
        r = r0*np.divide(W.real, argument, out=np.ones_like(argument), where=argument != 0)
        pore = 1-phi*r/J; assert np.all(pore > 0)
        minimum_J = min(minimum_J, float(np.min(J)))
        minimum_pore = min(minimum_pore, float(np.min(pore)))
        minimum_density = min(minimum_density, float(np.min(rho)))
        q = np.einsum('i,tei->te', N2, nod['q'])
        return J*pore*rho, rho*q, rho/J, pressure
    for xi, weight in zip(*np.polynomial.legendre.leggauss(3)):
        mass, flux, _, _ = state(xi); N = np.array([(1-xi)/2, (1+xi)/2])
        masses += mass*h*weight/2
        moments += mass[:, :, None]*N*h[None, :, None]*weight/2
        gradients += flux[:, :, None]*np.array([-1., 1.])*weight/2
    left, right = state(-1.), state(1.)
    penalty = 4/np.minimum(h[:-1], h[1:])*(right[2][:, :-1]+left[2][:, 1:])/2*(right[3][:, :-1]-left[3][:, 1:])
    flux = np.zeros((nt, ne+1))
    flux[:, 1:-1] = (right[1][:, :-1]+left[1][:, 1:])/2+penalty
    flux[:, 0] = left[1][:, 0]-4/h[0]*left[2][:, 0]*(left[3][:, 0]-parameters['pressure_load'])
    flux[:, -1] = right[1][:, -1]
    dt = np.diff(times); assert np.all(dt > 0)
    rates = np.diff(masses, axis=0)/dt[:, None]+np.diff(flux[1:], axis=1)
    cg = np.zeros((nt-1, len(X)))
    local = np.diff(moments, axis=0)/dt[:, None, None]-gradients[1:]
    for e, ids in enumerate(conn):
        cg[:, ids[0]] += local[:, e, 0]; cg[:, ids[1]] += local[:, e, 1]
    cg[:, conn[0, 0]] -= flux[1:, 0]
    cg[:, conn[-1, 1]] += flux[1:, -1]
    compiled = np.array([float(row['water_mass']) for row in run['history']])
    inventory_error = float(np.max(abs(masses.sum(axis=1)-compiled)))
    cell_error = float(np.max(abs(rates))); cg_error = float(np.max(abs(cg)))
    global_error = float(np.max(abs(masses[1:].sum(axis=1)-masses[0].sum()+np.cumsum(dt*(flux[1:, -1]-flux[1:, 0])))))
    wrong = np.zeros_like(flux); wrong[:, 1:-1] = penalty
    omitted_penalty_error = float(np.max(abs(rates-np.diff(wrong[1:], axis=1))))
    out = E/(a.name+'.json'); assert not out.exists()
    passed = inventory_error < 1e-9 and max(cell_error, cg_error) < 1e-8 and global_error < 1e-7
    paths = [Path(__file__), receipt, field]
    result = dict(scope=__doc__, case=a.case, passed=passed,
        maximum_compiled_inventory_defect=inventory_error, maximum_cell_mass_rate_defect=cell_error,
        maximum_continuous_mass_rate_defect=cg_error, maximum_global_water_mass_defect=global_error,
        omitted_pressure_penalty_cell_rate_defect=omitted_penalty_error,
        minimum_J=minimum_J, minimum_pore_fraction=minimum_pore, minimum_density_ratio=minimum_density,
        saved_states=nt, sample_points_per_cell=5, positive_samples_only=True,
        bindings={str(path): sha(path) for path in paths})
    out.write_text(json.dumps(result, indent=2)+'\n'); print(out, result, flush=True)
    assert passed


if __name__ == '__main__':
    main()
