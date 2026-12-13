"""Independent current-section integration controls; not propagating-flow evidence."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from opening_geometry import MeasurementError
from section_profiles import phase_section, localization
from verify_opening_geometry import SQUARE, rotation


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name', required=True); args = parser.parse_args()
    output = Path('validation/evidence/reference-model')/(args.name+'.json')
    if output.exists():
        raise FileExistsError('Use a fresh control name.')
    records = []
    for count in [8, 16, 32]:
        for angle in [0., .71]:
            Q = rotation(angle); center = np.array([2., -1.]); a = .4
            edges = np.linspace(-a/2, a/2, count+1); cells = []
            for lo, hi in zip(edges[:-1], edges[1:]):
                nodes = SQUARE.copy(); nodes[:, 1] = (lo+hi)/2+(hi-lo)/2*nodes[:, 1]
                cells.append(nodes@Q.T+center)
            for phi0 in [1e-6, .25, 1.]:
                mu = 2.; gradient = -3.; wall = .7
                def evaluate(cell, local, point):
                    y = (point-center)@Q[:, 1]
                    v = -gradient/(2*mu)*(a*a/4-y*y)
                    return dict(phi=[phi0], q=[phi0*v*Q[:, 0]], vs=wall*Q[:, 0], rho=[4.])
                result = phase_section(cells, center, Q[:, 1], [-a/2, a/2], evaluate)
                exact = -phi0*a**3*gradient/(12*mu)
                measured = result['integrated']['relative_volume_flux'][0]
                error = abs(measured/exact-1)
                assert error < 2e-13
                assert abs(result['integrated']['absolute_volume_flux'][0]-(exact+phi0*wall*a)) < 2e-14
                assert abs(result['integrated']['absolute_mass_flux'][0]-4*(exact+phi0*wall*a)) < 5e-14
                assert abs(result['geometry']['effective_current_elements']-count) < 1e-10
                records.append(dict(cells=count, angle=angle, phase_fraction=phi0, relative_flux_error=error))
    # Constant q with a discontinuous fraction: preserve the velocity jump.
    cells = np.array([SQUARE*[1., .5]+[0., -.5], SQUARE*[1., .5]+[0., .5]])
    result = phase_section(cells, [0., 0.], [0., 1.], [-1., 1.],
        lambda cell, local, point:dict(phi=[.25 if cell==0 else .5], q=[[1., 0.]], vs=[0., 0.]))
    assert abs(result['integrated']['relative_volume_flux'][0]-2.) < 2e-14
    assert result['interface_jumps'][0]['intrinsic_velocity_jump']==[-2.]
    # Two phases with nonuniform fractions and different intrinsic profiles.
    # Independent polynomial integrals: integral(1-y*y)=4/3,
    # integral(y*(1-y*y))=0, integral((1-y*y)**2)=16/15.
    def two_phase(cell, local, point):
        y = point[1]
        phi = np.array([.2+.05*y, .6-.05*y])
        intrinsic = np.array([1-y*y, 2*(1-y*y)])
        return dict(phi=phi, q=np.column_stack([phi*intrinsic, np.zeros(2)]), vs=[0., 0.])
    phases = phase_section(cells, [0., 0.], [0., 1.], [-1., 1.], two_phase)
    exact = np.array([.2, 1.2])*4/3
    assert np.max(abs(np.array(phases['integrated']['relative_volume_flux'])-exact)) < 2e-14
    velocity_norms = np.sum([row['weight']*np.array(row['intrinsic_velocity'])**2
                            for row in phases['samples']], axis=0)
    assert np.max(abs(velocity_norms-np.array([1., 4.])*16/15)) < 2e-14
    # A signed opening strain measure: retain compression and cell identities.
    s = np.array([-1.5, -.5, .5, 1.5]); w = np.ones(4); ids = np.array([3, 4, 5, 6])
    loc = localization(s, w, ids, [-1., 3., 1., 0.])
    assert loc['signed_integral']==3. and loc['negative_integral']==-1.
    assert loc['positive_integral']==4. and loc['span_5_95']==[-.5, .5]
    assert [r['cell'] for r in loc['cells_carrying_90_percent']]==[4, 5]
    assert localization(s, w, ids, np.zeros(4))['span_5_95'] is None
    rejected = []
    for fraction in [0., -1e-6, 1.01, float('nan')]:
        try:
            phase_section(cells, [0., 0.], [0., 1.], [-1., 1.],
                lambda cell, local, point:dict(phi=[fraction], q=[[1., 0.]], vs=[0., 0.]))
        except MeasurementError:
            rejected.append(str(fraction))
        else:
            raise AssertionError('Invalid fraction was accepted.')
    paths = [Path(__file__), Path(__file__).with_name('section_profiles.py'),
             Path(__file__).with_name('opening_geometry.py'), Path(__file__).with_name('verify_opening_geometry.py'),
             Path(__file__).with_name('circular_mesh.py')]
    output.write_text(json.dumps(dict(passed=True, scope=__doc__, slit_controls=records,
        discontinuous_fraction_velocity_jump_retained=True,
        variable_fraction_two_phase_flux_and_unweighted_velocity_norms_passed=True, signed_localization_control=loc,
        invalid_fractions_rejected=rejected, physical_side_identification_accepted=False,
        physical_viscosity_propagation_verified=False, opening_resolution_item9='outstanding',
        bindings={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),indent=2)+'\n')
    print(output)


if __name__=='__main__':
    main()
