"""Compare physical Piola flux on inlet-centered reference quarter circles.

These interior contours are not EG element-boundary numerical mass fluxes.
They include neither the numerical pressure-penalty transfer nor an enclosed
storage correction. Source-normalized values are observations, not a mass
acceptance test, a crack-surface definition or a convergence verdict.
"""
from pathlib import Path
import argparse
import json

import numpy as np
from circular_kgd_fields import Fields
from rectangular_core_lookup import RectangularCore
from verify_kgd_bracket_prefix import checked, sha


def arc(core, radius, order):
    assert 0 < radius < min(core.x[-1],core.y[-1])
    edges = [0.,np.pi/2]
    edges.extend(np.arccos(x/radius) for x in core.x if 0 < x < radius)
    edges.extend(np.arcsin(y/radius) for y in core.y if 0 < y < radius)
    edges = np.unique(edges)
    nodes,weights = np.polynomial.legendre.leggauss(order)
    mid = (edges[1:]+edges[:-1])/2
    half = np.diff(edges)/2
    theta = (mid[:,None]+half[:,None]*nodes).ravel()
    normal = np.column_stack([np.cos(theta),np.sin(theta)])
    return radius*normal,normal,(radius*half[:,None]*weights).ravel()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--comparison',required=True)
    parser.add_argument('--name',required=True)
    args = parser.parse_args()
    evidence = Path('validation/evidence/reference-model')
    path = evidence/(args.comparison+'.json')
    comparison = checked(path)
    assert comparison['diagnostic_completed']
    fields = [Fields(comparison[key]) for key in ['coarse_case','fine_case']]
    cores = [RectangularCore(f.X,40,4) for f in fields]
    stage = comparison['records'][-1]
    radii = [.025,.05,.1,.2,.4,.8,1.6]
    records = []
    maximum_quadrature_change = 0.
    for radius in radii:
        fluxes = []
        for f,core,index in zip(fields,cores,stage['indices']):
            estimates = []
            for order in [8,16]:
                points,normal,ds = arc(core,radius,order)
                # Independent smooth radial controls exercise the arc rule.
                np.testing.assert_allclose(ds.sum(),np.pi*radius/2,rtol=3e-14)
                linear = ds@np.sum(points*normal,axis=1)
                inverse = ds@np.sum((points/radius**2)*normal,axis=1)
                np.testing.assert_allclose(linear,np.pi*radius**2/2,rtol=3e-14)
                np.testing.assert_allclose(inverse,np.pi/2,rtol=3e-14)
                state = f.state(index,*core.locate(points[:,0],points[:,1]))
                estimates.append(float(ds@np.sum(state['W'][:,:2]*normal,axis=1)))
            source = f.p['Q_full_per_unit_height']/4
            change = abs(estimates[1]-estimates[0])/source
            assert change < 1e-9
            maximum_quadrature_change = max(maximum_quadrature_change,change)
            fluxes.append(dict(case=f.receipt_path.stem,
                physical_Piola_flux=estimates[1],quarter_injection=source,
                flux_divided_by_quarter_injection=estimates[1]/source,
                quadrature_change_divided_by_quarter_injection=change))
        records.append(dict(reference_radius=radius,fluxes=fluxes,
            relative_integrated_flux_difference=abs(fluxes[0]['physical_Piola_flux']-
                fluxes[1]['physical_Piola_flux'])/abs(fluxes[1]['physical_Piola_flux'])))
    paths = [Path(__file__),path,*[f.receipt_path for f in fields],*[f.exodus for f in fields]]
    paths += [Path(__file__).with_name(n+'.py') for n in
              ['circular_kgd_fields','rectangular_core_lookup','verify_kgd_bracket_prefix']]
    result = dict(scope=__doc__,diagnostic_completed=True,
        cases=[f.receipt_path.stem for f in fields],actual_normalized_times=stage['actual_normalized_times'],
        saved_state_indices=stage['indices'],records=records,
        contour='Reference quarter circle centered at the prescribed corner injection',
        integration='Split at actual cell-edge intersections; compare eight- and sixteen-point Gaussian rules on each angular segment',
        smooth_radial_quadrature_controls_passed=True,
        maximum_quadrature_change_divided_by_quarter_injection=maximum_quadrature_change,
        numerical_EG_face_transfer_included=False,enclosed_storage_correction_included=False,
        physical_flux_measurement_only=True,original_mass_and_timestep_gates_unchanged=True,
        spatial_convergence_verified=False,full_KGD_agreement_verified=False,
        bindings={str(p):sha(p) for p in paths})
    output = evidence/(args.name+'.json')
    assert not output.exists()
    output.write_text(json.dumps(result,indent=2)+'\n')
    print(output)
    print(json.dumps(records[-1]))


if __name__ == '__main__':
    main()
