"""Measure crack-line versus matrix pressure in the qualified physical case.

Sample intrinsic water pressure in reference coordinates. Retain all CG1/P0
cell traces at interfaces and bound the pressure contrast using those traces.
This is separate from the Wilson--Landis KGD benchmark and proves no cause
of the negligible crack advance or physical opening resolution.
"""
from pathlib import Path
import json
import numpy as np
from netCDF4 import Dataset, chartostring

from wilson_landis.verify_kgd_bracket_prefix import checked, sha


def main():
    E = Path('validation/evidence/reference-model')
    name = 'localwell-n48-water-t1-reference-pressure-contrast-r1'
    output = E / (name + '.json')
    assert not output.exists()
    qualification = E / 'localwell-n48-water-t1-pressure-distribution-r1.json'
    qualified = checked(qualification)
    assert qualified['measured']
    case = qualified['case']
    assert case == 'pressure-work-compliant-skeleton-low-permeability-localwell-n48-t1-r1'
    receipt = E / (case + '.json')
    run = checked(receipt)
    assert run['exit_code'] == 0 and run['all_ranks_library_verified']
    field = Path('build/reference-model') / (case + '.e')
    with Dataset(field) as f:
        names = list(chartostring(f['name_nod_var'][:]))
        enames = list(chartostring(f['name_elem_var'][:]))
        points = np.column_stack([f['coordx'][:], f['coordy'][:]])
        corners = np.asarray(f['connect1'][:, :4], int) - 1
        assert f['connect1'].elem_type == 'QUAD9'
        pressure = np.asarray(f['vals_nod_var' + str(names.index('pw') + 1)][:])
        cell = np.asarray(f['vals_elem_var' + str(enames.index('pressure_cell') + 1) + 'eb1'][:])
        times = np.asarray(f['time_whole'][:])
    X = points[corners]
    lower, upper = X.min(axis=1), X.max(axis=1)
    width = upper - lower
    assert np.all(width > 0)
    pscale = run['parameters']['unit_scales_SI']['pressure']
    tscale = run['parameters']['unit_scales_SI']['time']
    lscale = run['parameters']['unit_scales_SI']['length']
    assert len(times) == len(qualified['records']) == 21

    def location(point):
        point = np.asarray(point, float)
        ids = np.flatnonzero(np.all((point >= lower - 1e-12) &
                                    (point <= upper + 1e-12), axis=1))
        assert 0 < len(ids) <= 4
        xi, eta = (2 * (point - lower[ids]) / width[ids] - 1).T
        N = np.stack([(1-xi)*(1-eta), (1+xi)*(1-eta),
                      (1+xi)*(1+eta), (1-xi)*(1+eta)], axis=-1) / 4
        assert N.min() > -1e-10 and np.max(abs(N.sum(axis=1) - 1)) < 1e-14
        affine = .4 + .03 * X[ids, :, 0] - .02 * X[ids, :, 1]
        np.testing.assert_allclose(np.sum(N * affine, axis=1),
                                   .4 + .03 * point[0] - .02 * point[1],
                                   rtol=0, atol=2e-15)
        return ids, N

    def sample(point):
        ids, N = location(point)
        values = (np.einsum('ten,en->te', pressure[:, corners[ids]], N) + cell[:, ids]) * pscale
        return dict(reference_position_m=(np.asarray(point) * lscale).tolist(),
                    element_ids_one_based=(ids + 1).tolist(), traces_Pa=values.tolist())

    records = []
    for along in [3., 3.25, 3.5, 3.75, 4., 4.25, 4.5]:
        crack = sample([along, 3.])
        c = np.asarray(crack['traces_Pa'])
        for offset in [.5, 1., 2.]:
            matrix = [sample([along, 3. - offset]), sample([along, 3. + offset])]
            m = np.concatenate([np.asarray(r['traces_Pa']) for r in matrix], axis=1)
            history = []
            for k, time in enumerate(times):
                history.append(dict(time_s=float(time * tscale),
                    crack_trace_mean_Pa=float(c[k].mean()),
                    matrix_trace_mean_Pa=float(m[k].mean()),
                    mean_contrast_Pa=float(c[k].mean() - m[k].mean()),
                    contrast_trace_bounds_Pa=[float(c[k].min() - m[k].max()),
                                              float(c[k].max() - m[k].min())],
                    crack_pressure_trace_range_Pa=[float(c[k].min()), float(c[k].max())],
                    matrix_pressure_trace_range_Pa=[float(m[k].min()), float(m[k].max())]))
            records.append(dict(reference_along_position_m=along * lscale,
                reference_normal_offset_m=offset * lscale,
                crack_sample=crack, matrix_samples=matrix, history=history))
    result = dict(scope=__doc__, case=case, measured=True,
        affine_interpolation_controls_passed=True,
        reference_initial_seed_tip_m=[.002, .004],
        coordinates='Fixed reference positions; not deformed-normal or physical-wall locations',
        pressure='Intrinsic water CG1 plus each containing cell enrichment; no averaging before retaining traces',
        records=records, confinement_cause_verified=False,
        physical_opening_resolution_verified=False, KGD_validation=False,
        bindings={str(p): sha(p) for p in [Path(__file__), qualification, receipt, field]})
    output.write_text(json.dumps(result, indent=2) + '\n')
    print(output, flush=True)
    for r in records:
        if r['reference_along_position_m'] in [.003, .004]:
            print(r['reference_along_position_m'], r['reference_normal_offset_m'], r['history'][-1], flush=True)


if __name__ == '__main__':
    main()
