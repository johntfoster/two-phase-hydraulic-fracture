"""Locate a qualified cross-mesh flux discrepancy on the common core.

Use the original Q2 flux norm and actual saved states. Integrate section
Piola fluxes on the union of the two y grids, retaining one-sided EG traces.
Reference cuts and damage values do not identify physical crack surfaces.
"""
from pathlib import Path
import argparse
import json
import numpy as np
from circular_kgd_fields import Fields
from rectangular_core_lookup import RectangularCore
from common_core_quadrature import common_quadrature
from compare_joint_startup_scales import checked, sha


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--comparison', required=True)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    evidence = Path('validation/evidence/reference-model')
    output = evidence/(args.name+'.json')
    assert not output.exists()
    path = evidence/(args.comparison+'.json')
    comparison = checked(path)
    assert comparison['diagnostic_completed']
    fields = [Fields(comparison[k]) for k in ['coarse_case', 'fine_case']]
    domain = comparison['integration_domain']
    width, height = domain['reference_x'][1], domain['reference_y'][1]
    assert domain['reference_x'][0] == domain['reference_y'][0] == 0
    cores = [RectangularCore(g.X, width, height) for g in fields]
    stage = comparison['records'][-1]
    indices = stage['indices']
    edges = [0., 1., 3., 5., 8., 12., 20., 40.]
    assert width == edges[-1]
    # Bin edges coincide with both grids: no Gaussian cell is cut by a bin.
    for core in cores:
        for edge in edges:
            assert np.min(abs(core.x-edge)) < 1e-10
    error = np.zeros(len(edges)-1)
    norm = error.copy()
    for x, y, dv in common_quadrature(*cores):
        values = [g.state(k, *core.locate(x, y))
            for g, core, k in zip(fields, cores, indices)]
        delta = values[0]['q']-values[1]['q']
        bins = np.searchsorted(edges, x, side='right')-1
        np.add.at(error, bins, dv*np.sum(delta**2, axis=1))
        np.add.at(norm, bins, dv*np.sum(values[1]['q']**2, axis=1))
    relative = float(np.sqrt(error.sum()/norm.sum()))
    expected = stage['metrics']['relative_volume_flux']['relative_L2_difference']
    np.testing.assert_allclose(relative, expected, rtol=2e-13, atol=1e-25)
    groups = [dict(reference_x_range=[lo, hi],
        squared_error=float(e), fine_squared_norm=float(n),
        fraction_of_squared_flux_error=None if error.sum() == 0 else float(e/error.sum()),
        fraction_of_fine_squared_flux_norm=float(n/norm.sum()))
        for lo, hi, e, n in zip(edges[:-1], edges[1:], error, norm)]
    y_edges = np.unique(np.round(np.r_[cores[0].y, cores[1].y], 12))
    centers, half = (y_edges[1:]+y_edges[:-1])/2, np.diff(y_edges)/2
    nodes, weights = np.polynomial.legendre.leggauss(3)
    sections = []
    for x in [1., 3., 5., 6., 7., 8., 10., 15., 20., 30.]:
        integrals = np.zeros(2)
        error_section = norm_section = 0.
        for z, w in zip(nodes, weights):
            values = [g.state(k, *core.locate(np.full(len(centers), x), centers+half*z))
                for g, core, k in zip(fields, cores, indices)]
            for j, value in enumerate(values):
                integrals[j] += float((half*w)@value['W'][:, 0])
            delta = values[0]['W'][:, 0]-values[1]['W'][:, 0]
            error_section += float((half*w)@(delta**2))
            norm_section += float((half*w)@(values[1]['W'][:, 0]**2))
        sections.append(dict(reference_x=x, reference_y_range=[0, height],
            upper_core_integrated_Piola_flux=integrals.tolist(),
            relative_integrated_flux_difference=None if integrals[1] == 0 else
                float(abs(integrals[0]-integrals[1])/abs(integrals[1])),
            relative_section_L2_difference=None if norm_section == 0 else
                float(np.sqrt(error_section/norm_section))))
    if comparison['same_field_control']:
        assert relative == 0 and all(s['relative_section_L2_difference'] == 0 for s in sections)
        assert all(s['upper_core_integrated_Piola_flux'][0] == s['upper_core_integrated_Piola_flux'][1]
            for s in sections)
    paths = [Path(__file__), path, *[g.receipt_path for g in fields], *[g.exodus for g in fields]]
    paths += [Path(__file__).with_name(n+'.py') for n in
        ['circular_kgd_fields', 'rectangular_core_lookup', 'common_core_quadrature',
         'compare_joint_startup_scales']]
    result = dict(scope=__doc__, diagnostic_completed=True,
        same_field_control=comparison['same_field_control'],
        cases=[g.receipt_path.stem for g in fields], saved_state_indices=indices,
        actual_normalized_times=stage['actual_normalized_times'],
        original_flux_gate_unchanged=True, global_relative_flux_L2_difference=relative,
        integration_domain=domain, partition_by_reference_x=groups, sections=sections,
        all_six_audits_and_own_initial_transfer_required_by_input=True,
        fields_or_times_interpolated=False, physical_crack_surfaces_identified=False,
        KGD_validation_established=False, bindings={str(p): sha(p) for p in paths})
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(output, flush=True)


if __name__ == '__main__':
    main()
