"""Compare re-equilibrated mechanical prefixes after closed independent gates.

Compare actual scalar pressure at matched increments of control displacement.
This short-history comparison does not verify a pressure peak, quadrature
convergence, hydraulic propagation or physical opening resolution.
"""
from pathlib import Path
import argparse
import hashlib
import json
import os

os.environ['OPENBLAS_NUM_THREADS'] = '1'
os.environ['OMP_NUM_THREADS'] = '1'
import numpy as np
from netCDF4 import Dataset, chartostring
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reference-case', required=True)
    parser.add_argument('--case', required=True)
    for prefix in ['reference-', '']:
        for label in ['history', 'domain', 'work']:
            parser.add_argument('--'+prefix+label, required=True)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    output = E/(args.name+'.json'); assert not output.exists()
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    paths = [Path(__file__)]

    def read(case, gate_names):
        receipt = E/(case+'.json')
        execution = json.loads(receipt.read_text())
        assert execution['exit_code'] == 0 and execution['all_ranks_library_verified']
        for name in gate_names:
            path = E/(name+'.json'); gate = json.loads(path.read_text())
            assert gate['passed'] and gate['case'] == case
            for p, digest in gate['bindings'].items(): assert sha(p) == digest, p
            paths.append(path)
        field = Path('build/reference-model/wilson-landis')/(case+'.e')
        assert sha(field) == execution['bindings'][str(field)]
        paths.extend([receipt, field])
        with Dataset(field) as f:
            global_names = list(chartostring(f['name_glo_var'][:]))
            nodal_names = list(chartostring(f['name_nod_var'][:]))
            times = np.asarray(f['time_whole'][:])
            pressure = np.asarray(f['vals_glo_var'][:, global_names.index('pressure_load')])
            opening = np.asarray(f['vals_glo_var'][:, global_names.index('opening_probe')])
            points = np.column_stack([f['coordx'][:], f['coordy'][:]])
            conn = np.asarray(f['connect1'][:], int)-1
            damage = np.asarray(f[f'vals_nod_var{nodal_names.index("d")+1}'][:])
        return execution, times, pressure, opening, points, conn, damage

    reference = read(args.reference_case, [args.reference_history, args.reference_domain, args.reference_work])
    current = read(args.case, [args.history, args.domain, args.work])
    old, times, old_pressure, old_opening, points, conn, old_damage = reference
    run, new_times, pressure, opening, new_points, new_conn, damage = current
    assert np.array_equal(times, new_times) and len(times) > 1
    assert np.array_equal(points, new_points) and np.array_equal(conn, new_conn)
    assert old['library_sha256'] == run['library_sha256']
    p, old_p = run['parameters'], old['parameters']
    for key in ['G', 'K', 'K_s', 'reference_solid_fraction', 'Gc', 'ell_s', 'radius',
                'modes', 'opening_scale', 'beta_s', 'half_length', 'spacing', 'damage_residual_scale']:
        assert p[key] == old_p[key], key
    assert p['beta_s'] == 0 and p['quadrature_type'] == old_p['quadrature_type'] == 'GAUSS'
    assert p['quadrature_order'] == 'ELEVENTH' and old_p['quadrature_order'] == 'FIFTH'
    increment = opening-opening[0]; old_increment = old_opening-old_opening[0]
    mismatch = float(np.max(abs(increment-old_increment)))
    assert mismatch < 5e-11, 'Compare matched control increments; do not silently resample.'
    vertices = np.unique(conn[:, :4])
    phase_difference = np.max(abs(damage[:, vertices]-old_damage[:, vertices]), axis=1)
    pressure_scale = float(np.max(abs(old_pressure))); assert pressure_scale > 0
    G, K = p['G'], p['K']
    young = 9*K*G/(3*K+G); nu = (3*K-2*G)/(2*(3*K+G))
    plane_strain = young/(1-nu**2); ell0 = p['ell_s']/2
    sigma0 = np.sqrt(plane_strain*p['Gc']/ell0)
    displacement_scale = sigma0*ell0/plane_strain
    records = [dict(time=float(t), reference_pressure=float(a), pressure=float(b),
                    pressure_change=float(b-a), relative_pressure_change=None if a == 0 else float((b-a)/a),
                    maximum_damage_DOF_difference=float(d))
               for t, a, b, d in zip(times, old_pressure, pressure, phase_difference)]
    artifact = Path('build/reference-model/wilson-landis')/(args.name+'.pdf')
    assert not artifact.exists()
    fig, axes = plt.subplots(1, 2, figsize=(10, 4), constrained_layout=True)
    for x, y, label in [(old_increment, old_pressure, '3-point Gauss'), (increment, pressure, '6-point Gauss')]:
        axes[0].plot(x/displacement_scale, y/sigma0, 'o-', label=label)
    axes[0].set(xlabel=r'Control increment $\Delta u_c E^\prime/(\sigma_0\ell_0)$',
                ylabel=r'Pressure $p/\sigma_0$', title='(a) Re-equilibrated loading prefixes')
    row = vertices[abs(points[vertices, 1]) < 1e-10]
    row = row[np.argsort(points[row, 0])]
    for d, label in [(old_damage, '3-point Gauss'), (damage, '6-point Gauss')]:
        axes[1].plot(points[row, 0]/ell0, d[-1, row], label=label)
    axes[1].set(xlim=(0, 3*p['half_length']/ell0), xlabel=r'$X_1/\ell_0$',
                ylabel=r'Damage $\alpha$', title='(b) Final along-axis damage')
    for ax in axes: ax.grid(alpha=.3); ax.legend()
    fig.suptitle('Mechanical prefix only; critical pressure and quadrature convergence unverified')
    fig.savefig(artifact); plt.close(fig)
    result = dict(scope=__doc__, reference_case=args.reference_case, case=args.case,
                  all_closed_history_domain_work_gates_passed=True, diagnostic_completed=True,
                  same_mesh_and_material_library=True, maximum_control_increment_mismatch=mismatch,
                  sigma0=float(sigma0), maximum_pressure_change_over_reference_max=float(np.max(abs(pressure-old_pressure))/pressure_scale),
                  records=records, pressure_peak_verified=False, quadrature_convergence_verified=False,
                  physical_flow_resolution_verified=False, artifact=str(artifact), artifact_sha256=sha(artifact),
                  bindings={str(p): sha(p) for p in paths})
    output.write_text(json.dumps(result, indent=2)+'\n'); print(output, flush=True)


if __name__ == '__main__':
    main()
