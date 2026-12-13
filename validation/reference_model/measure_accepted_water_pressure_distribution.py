"""Measure pressure variation in an immutable, fully audited water history.

Reconstruct the full CG1 plus cell-enrichment pressure. Report spatial
variation and source-weighted pressure separately from mean pressure.
This measurement does not establish crack propagation or flow resolution.
"""
from pathlib import Path
import argparse
import hashlib
import json

import numpy as np
from netCDF4 import Dataset, chartostring
from transverse_mesh import rectangular_layout
from accepted_history_snapshot import require_closed_history_data
from qualify_captured_native_checkpoint import KINDS, validate_bundle


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case'); parser.add_argument('--gate-prefix', required=True)
    parser.add_argument('--name', required=True); args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    output = E/(args.name+'.json'); assert not output.exists()
    receipt = E/(args.case+'.json'); run = json.loads(receipt.read_text())
    assert require_closed_history_data(run) and run['all_ranks_library_verified']
    p = run['parameters']; assert p['gas'] == 0 and not p['matched']
    paths = [Path(__file__), receipt, Path(__file__).with_name('transverse_mesh.py'),
             Path(__file__).with_name('measure_water_pressure_distribution.py'),
             Path(__file__).with_name('accepted_history_snapshot.py'),
             Path(__file__).with_name('qualify_captured_native_checkpoint.py')]
    gates = {}
    for kind in KINDS:
        path = E/(args.gate_prefix+kind+'-r1.json')
        gates[kind] = json.loads(path.read_text()); paths.append(path)
    for path in [receipt, *paths[6:]]:
        for source, digest in json.loads(path.read_text())['bindings'].items():
            assert sha(source) == digest, source
    field = Path('build/reference-model')/(args.case+'.e'); paths.append(field)
    with Dataset(field) as f:
        assert f['connect1'].elem_type == 'QUAD9'
        conn = np.asarray(f['connect1'][:], int)-1
        X = np.column_stack([f['coordx'][:], f['coordy'][:]])[conn]
        nn, en, gn = [list(chartostring(f[k][:])) for k in
                      ['name_nod_var', 'name_elem_var', 'name_glo_var']]
        pw = np.asarray(f[f'vals_nod_var{nn.index("pw")+1}'][:])[:, conn[:, :4]]
        cell = np.asarray(f[f'vals_elem_var{en.index("pressure_cell")+1}eb1'][:])
        means = np.asarray(f['vals_glo_var'][:])[:, gn.index('pressure')]
        times = np.asarray(f['time_whole'][:])
    validate_bundle(args.case, times.tolist(), gates)
    layout = rectangular_layout(X); area = layout['areas']; volume = area.sum()
    radius = p['well_half_width']; assert radius > 0
    q, w = np.polynomial.legendre.leggauss(4)
    samples, weights, source_weights = [], [], []
    positions = []
    for i, xi in enumerate(q):
        for j, eta in enumerate(q):
            N = np.array([(1-xi)*(1-eta), (1+xi)*(1-eta),
                          (1+xi)*(1+eta), (1-xi)*(1+eta)])/4
            position = np.einsum('n,eni->ei', N, X[:, :4])
            z = (position-3)/radius
            source = np.prod(np.where(abs(z) < 1, 15/(16*radius)*(1-z*z)**2, 0), axis=1)
            weight = area*w[i]*w[j]/4
            samples.append(np.einsum('ten,n->te', pw, N)+cell)
            weights.append(weight); source_weights.append(weight*source)
            positions.append(position)
    values = np.concatenate(samples, axis=1); weights = np.concatenate(weights)
    sw = np.concatenate(source_weights); positions = np.concatenate(positions)
    assert abs(sw.sum()-1) < 2e-12 and abs(weights.sum()-volume) < 1e-12
    normalized = weights/volume
    # Check integration on an affine field with known rectangular-domain moments.
    affine = .1+.02*positions[:, 0]-.03*positions[:, 1]
    assert abs(normalized@affine-.07) < 1e-13
    assert abs(normalized@((affine-.07)**2)-.0039) < 1e-13
    assert abs(sw@affine-.07) < 1e-13
    pressure_scale = p['unit_scales_SI']['pressure']
    mean = values@normalized
    assert np.max(abs(mean-means)) < 2e-11
    records = []
    for k, time in enumerate(times):
        records.append(dict(time_s=float(time*p['unit_scales_SI']['time']),
            mean_pressure_Pa=float(mean[k]*pressure_scale),
            source_weighted_pressure_Pa=float(values[k]@sw*pressure_scale),
            standard_deviation_Pa=float(np.sqrt(normalized@((values[k]-mean[k])**2))*pressure_scale),
            sampled_pressure_range_Pa=(np.array([values[k].min(), values[k].max()])*pressure_scale).tolist()))
    result = dict(scope=__doc__, case=args.case, measured=True,
                  accepted_history_snapshot=run.get('accepted_history_snapshot',False),
                  full_history_mass_work_gates_passed=True, source_execution_completion_claimed=False,
                  pressure_quadrature_and_observable_definitions_unchanged=True,
                  volume_measure='reference volume per unit reference thickness',
                  pressure_samples='four-point tensor Gauss quadrature per actual reference rectangle',
                  source_normalization=float(sw.sum()), affine_moment_checks_passed=True,
                  maximum_mean_discrepancy_from_named_postprocessor=float(np.max(abs(mean-means))),
                  records=records, physical_opening_resolution_verified=False,
                  bindings={str(path): sha(path) for path in paths})
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(output, records[-1], flush=True)


if __name__ == '__main__':
    main()
