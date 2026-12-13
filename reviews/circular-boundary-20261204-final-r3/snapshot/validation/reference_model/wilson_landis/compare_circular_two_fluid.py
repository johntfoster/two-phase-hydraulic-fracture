"""Bind gas/water MPI, refinement and incompressible-limit comparisons."""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import re
import numpy as np
from netCDF4 import Dataset, chartostring
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from circular_mesh import quarter_disk


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def fields(name, water=False):
    base = Path('build/reference-model/wilson-landis')/name
    with Dataset(base.with_suffix('.e')) as e:
        coords = [tuple(np.round(p, 10)) for p in np.array([e['coordx'][:], e['coordy'][:]]).T]
        names = list(chartostring(e['name_nod_var'][:])); enames = list(chartostring(e['name_elem_var'][:]))
        bulk = list(e['eb_prop1'][:]).index(1)+1; low = list(e['eb_prop1'][:]).index(10)+1
        conn = np.asarray(e[f'connect{bulk}'][:])-1; lower = np.asarray(e[f'connect{low}'][:])-1
        corners = set(int(i) for ids in conn for i in ids[:4]); data = {}
        vectors = ['vx', 'vy'] if water else ['vgx', 'vgy', 'vwx', 'vwy']
        for v in vectors+(['pw'] if water else ['pw', 'sg']):
            values = np.asarray(e[f'vals_nod_var{names.index(v)+1}'][:])
            for i, key in enumerate(coords):
                if v in ['pw', 'sg'] and i not in corners: continue
                data[v, key] = values[:, i]
        bulk_names = ['pressure_cell'] if water else ['pressure_cell', 'saturation_cell', 'entropy_viscosity',
            'entropy_residual', 'linear_viscosity', 'transport_speed', 'gas_mass_cell', 'water_mass_cell']
        for v, ib, connectivity in [(v, bulk, conn) for v in bulk_names]+[(v, low, lower) for v in (['reaction'] if water else ['reaction_g', 'reaction_w'])]:
            values = np.asarray(e[f'vals_elem_var{enames.index(v)+1}eb{ib}'][:])
            for k, ids in enumerate(connectivity):
                data[v, tuple(sorted(coords[i] for i in ids))] = values[:, k]
        times = np.asarray(e['time_whole'][:])
    return data, times


def normal_trace(name, cells_per_core, runtime):
    data, _ = fields(name)
    points, cells, boundary = quarter_disk(runtime/(name+'.msh'), cells=cells_per_core, radial_cells=2*cells_per_core)
    coordinates = [tuple(np.round(p, 10)) for p in points]
    owners = {}
    for ids in cells:
        cell_key = tuple(sorted(coordinates[i] for i in ids))
        for a, b, m in [(0, 1, 4), (1, 2, 5), (2, 3, 6), (3, 0, 7)]:
            owners[tuple(sorted(coordinates[ids[i]] for i in [a, b, m]))] = cell_key
    q, weights = np.polynomial.legendre.leggauss(5); records = {}
    for f in ['g', 'w']:
        norm_n = norm_all = 0.; moments = []
        for _, ids in boundary:
            ids = np.array(ids)-1; xy = points[ids]; keys = [coordinates[i] for i in ids]
            owner = owners[tuple(sorted(keys))]
            velocity = np.array([[data['v'+f+a, key][-1] for a in ['x', 'y']] for key in keys])
            moment = 0.
            for s, weight in zip(q, weights):
                N = np.array([s*(s-1)/2, s*(s+1)/2, 1-s*s]); tangent = np.array([s-.5, s+.5, -2*s])@xy
                length = np.linalg.norm(tangent); normal = np.array([tangent[1], -tangent[0]])/length
                S = ((1-s)*data['sg', keys[0]][-1]+(1+s)*data['sg', keys[1]][-1])/2+data['saturation_cell', owner][-1]
                flux = (S if f == 'g' else 1-S)*(N@velocity)
                norm_n += weight*length*np.dot(flux, normal)**2
                norm_all += weight*length*np.dot(flux, flux)
                moment += weight*length*np.dot(flux, normal)
            moments.append(moment)
        records[f] = dict(normal_to_total_relative_volume_flux_L2_ratio=float(np.sqrt(norm_n/norm_all)),
                          maximum_face_mean_volume_flux=float(max(abs(np.array(moments)))))
    return records


def main():
    parser = argparse.ArgumentParser(); parser.add_argument('--name', required=True); args = parser.parse_args()
    E = Path('validation/evidence/reference-model'); output = E/(args.name+'.json')
    artifact = Path('build/reference-model/wilson-landis')/(args.name+'.pdf')
    runtime = Path('.agent-runtime/reference-model/wilson-landis')/args.name
    assert not output.exists() and not artifact.exists()
    assert not runtime.exists(); runtime.mkdir(parents=True)
    cases = ['circular-gas-water-compressible-n2-r2', 'circular-gas-water-compressible-n2-mpi2-r2',
             'circular-gas-water-compressible-n4-r2', 'circular-gas-water-compressible-n2-halfstep-r2',
             'circular-gas-water-compressible-n2-jacobian-r2', 'circular-gas-water-incompressible-uniform-n2-r2']
    audits = ['circular-gas-water-compressible-n2-audit-r3', 'circular-gas-water-compressible-n2-mpi2-audit-r3',
              'circular-gas-water-compressible-n4-audit-r3', 'circular-gas-water-compressible-n2-halfstep-audit-r3',
              'circular-gas-water-compressible-n2-jacobian-audit-r3', 'circular-gas-water-incompressible-uniform-n2-audit-r3']
    bindings = {}; reports = {}; simulations = {}
    for name, audit_name in zip(cases, audits):
        rp, ap = E/(name+'.json'), E/(audit_name+'.json')
        run, audit = json.loads(rp.read_text()), json.loads(ap.read_text())
        assert run['exit_code'] == 0 and all(sha(p) == h for p, h in run['bindings'].items())
        assert all(sha(p) == h for p, h in audit['bindings'].items())
        assert audit['physical_phase_and_weak_work_gates_passed'] and audit['entropy_sensor_gate_passed']
        assert audit['independent_entropy_sensor_maximum_scaled_error'] < 2e-7
        bindings.update({str(rp): sha(rp), str(ap): sha(ap)})
        reports[name], simulations[name] = audit, run
    data, times = fields(cases[0]); mpi, mt = fields(cases[1]); assert data.keys() == mpi.keys() and np.array_equal(times, mt)
    mpi_errors = {}
    for k in data:
        error = float(np.max(abs(data[k]-mpi[k]))/max(1., np.max(abs(data[k]))))
        mpi_errors[k[0]] = max(mpi_errors.get(k[0], 0.), error)
    assert max(mpi_errors.values()) < 2e-10
    uniform, ut = fields(cases[-1]); reference, _ = fields('circular-water-flow-n2-r2', water=True)
    reference_receipt = E/'circular-water-flow-n2-r2.json'; bindings[str(reference_receipt)] = sha(reference_receipt)
    # The data paths stay bound by the archived reference receipt; its mutable driver
    # source is resolved by the existing pure-water refinement provenance.
    ref = json.loads(reference_receipt.read_text())
    for p, h in ref['bindings'].items():
        if p.endswith(('.e', '.csv', '.msh', '.i')): assert sha(p) == h
    limit_errors = {}
    for (v, key), actual in uniform.items():
        if v in ['vgx', 'vgy', 'vwx', 'vwy']:
            target = reference['v'+v[-1], key][-1]*(.05 if v[1] == 'g' else .01)
        elif v in ['pw', 'pressure_cell']:
            target = reference[v, key][-1]*.01
        elif v in ['reaction_g', 'reaction_w']:
            target = reference['reaction', key][-1]*.01
        elif v == 'sg': target = .25
        elif v == 'saturation_cell': target = 0.
        else: continue
        error = float(np.max(abs(actual[ut > 0]-target))/max(1., abs(target)))
        limit_errors[v] = max(limit_errors.get(v, 0.), error)
    assert max(limit_errors.values()) < 2e-9
    jacobian_run = simulations[cases[4]]
    log = next(Path(p) for p in jacobian_run['bindings'] if p.endswith('/flow.log'))
    ratios = [float(x) for x in re.findall(r'\|\|J - Jfd\|\|_F/\|\|J\|\|_F\s*=\s*([0-9.eE+-]+)', log.read_text())]
    assert ratios and max(ratios) < 2e-6
    precision = Path('.agent-runtime/circular-two-fluid-sensor-diagnostic/details.json')
    details = json.loads(precision.read_text()); bindings[str(precision)] = sha(precision)
    def scaled_error(r):
        return np.max(abs(np.array(r['actual'])-r['expected'])/np.maximum(1., abs(np.array(r['expected']))))
    worst = max(details, key=scaled_error)
    residual_difference = abs(worst['actual'][1]-worst['expected'][1])
    amplification = worst['expected'][0]/worst['expected'][1]
    one_ulp_S = np.nextafter(.25, np.inf)-.25
    sensitivity = amplification*abs((2*.25-1)/(.25*.75+1e-4))*one_ulp_S/.01
    sensor_precision = dict(original_threshold=2e-7, original_incorrect_reference_scaled_error=float(scaled_error(worst)),
        corrected_gate_passed=reports[cases[-1]]['entropy_sensor_gate_passed'],
        corrected_scaled_error=reports[cases[-1]]['independent_entropy_sensor_maximum_scaled_error'],
        unnormalized_residual_difference=residual_difference, viscosity_to_residual_amplification=amplification,
        estimated_one_ulp_saturation_storage_viscosity_sensitivity=float(sensitivity),
        interpretation='The original verifier used the stable PDE storage increment in the detector reference. The corrected reference uses complete reconstructed inventory differences as specified by the pinned parent. Original failed evidence is preserved; the unchanged2e-7 gate passes on the same saved simulation states.')
    curves = [(cases[0], '20 cells, dt0.01'), (cases[2], '80 cells, dt0.01'), (cases[3], '20 cells, dt0.005')]
    fig, axes = plt.subplots(1, 3, figsize=(12.5, 4.6), layout='constrained')
    summary = []
    for name, label in curves:
        a = reports[name]; records = a['records']; t = [r['time'] for r in records]
        axes[0].semilogy(t, [max(r['phases'][f]['maximum_cell_mass_residual'] for f in ['g', 'w']) for r in records], 'o-', label=label)
        axes[1].plot(t, [r['body_work'] for r in records], 'o-', label=label)
        axes[2].plot(t, [r['backward_Euler_energy_defect'] for r in records], 'o-', label=label)
        summary.append(dict(case=name, initial_scalar_integrals_requested=a['initial_scalar_integrals_requested'],
            minimum_saturation=a['raw_corner_saturation_bounds'][0], maximum_saturation=a['raw_corner_saturation_bounds'][1],
            minimum_intrinsic_density=a['raw_corner_density_minimum'],
            maximum_cell_mass_residual=max(r['phases'][f]['maximum_cell_mass_residual'] for r in records for f in ['g', 'w']),
            maximum_relative_weak_work_defect=max(r['relative_momentum_work_defect'] for r in records),
            final_body_power=records[-1]['body_work'], final_energy_rate=records[-1]['energy_rate'],
            final_discrete_chemical_power_defect=records[-1]['discrete_chemical_power_defect'],
            final_boundary_normal_trace=normal_trace(name, simulations[name]['parameters']['cells'], runtime)))
    axes[0].set(title='(a) Separate phase cell balances', ylabel='Maximum absolute mass-rate residual')
    axes[1].set(title='(b) Body-force power', ylabel='Power')
    axes[2].set(title='(c) Backward Euler energy defect', ylabel='Endpoint chemical power minus energy rate')
    for ax in axes: ax.set(xlabel='Time'); ax.grid(alpha=.25)
    axes[1].legend(fontsize=8)
    fig.suptitle('Closed curved-boundary compressible gas–water verification')
    fig.supxlabel('Intrinsic shear, separate phase masses and parent centered EG with frozen entropy viscosity.\n'
                  'Fixed absent solids; prescribed identity deformation. A short verification case, not a fracture-figure comparison.', fontsize=9)
    fig.savefig(artifact); plt.close(fig)
    bindings[str(Path(__file__))] = sha(__file__)
    output.write_text(json.dumps(dict(scope=__doc__, cases=summary, MPI_maximum_scaled_field_errors=mpi_errors,
        incompressible_physical_limit_maximum_errors=limit_errors, uniform_entropy_sensor_precision=sensor_precision,
        coupled_transient_Jacobian_defects=ratios, negative_controls=reports[cases[0]]['negative_controls'],
        bindings=bindings, artifact=str(artifact), artifact_sha256=sha(artifact)), indent=2)+'\n')
    print(output, max(mpi_errors.values()), max(limit_errors.values()), max(ratios), flush=True)


if __name__ == '__main__':
    main()
