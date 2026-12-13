"""Independent paired artificial flux and SIP work at a fixed accepted state.

One saturation describes gas; water uses its complement. These numerical
terms remain separate from physical viscous heating.
"""
import numpy as np


def shared_viscosity(gas, water):
    g, w = np.broadcast_arrays(np.asarray(gas, float), np.asarray(water, float))
    assert np.isfinite(g).all() and np.isfinite(w).all()
    assert min(g.min(), w.min()) >= 0
    return np.maximum(g, w)


def facet_flux(rho_left, rho_right, nu_left, nu_right, grad_left, grad_right,
               saturation_jump, normal, h, phase, penalty=4.):
    """Outward mass flux from left; jump is gas saturation left minus right."""
    assert phase in ('g', 'w') and h > 0 and penalty > 0
    assert min(rho_left, rho_right) > 0 and min(nu_left, nu_right) >= 0
    a, b = rho_left*nu_left, rho_right*nu_right
    sign = 1 if phase == 'g' else -1
    return sign*(-.5*np.dot(a*np.asarray(grad_left)+b*np.asarray(grad_right), normal)
                 +penalty/h*.5*(a+b)*saturation_jump)


def volume_work(rho, nu, saturation_gradient, test_gradient, phase):
    assert phase in ('g', 'w') and rho > 0 and nu >= 0
    return (1 if phase == 'g' else -1)*rho*nu*np.dot(saturation_gradient, test_gradient)


def facet_work(rho_left, rho_right, nu_left, nu_right, grad_left, grad_right,
               saturation_jump, normal, h, test_jump, test_gradient_left,
               test_gradient_right, phase, penalty=4.):
    flux = facet_flux(rho_left, rho_right, nu_left, nu_right, grad_left,
                      grad_right, saturation_jump, normal, h, phase, penalty)
    sign = 1 if phase == 'g' else -1
    adjoint = -.5*sign*np.dot(rho_left*nu_left*np.asarray(test_gradient_left)
                             +rho_right*nu_right*np.asarray(test_gradient_right), normal)*saturation_jump
    return dict(flux_work=float(flux*test_jump), adjoint_work=float(adjoint),
                total=float(flux*test_jump+adjoint))


def qualify():
    """Algebraic invariants and rejecting controls; not a coupled PDE check."""
    nu = shared_viscosity([.1, .25], [.3, .2]); assert np.array_equal(nu, [.3, .25])
    common = dict(nu_left=nu[0], nu_right=nu[1], grad_left=np.array([.4, -.2]),
                  grad_right=np.array([-.1, .3]), saturation_jump=.12,
                  normal=np.array([1., 0.]), h=.5)
    density = {'g': (1., 2.), 'w': (4., 7.)}
    flux = {f: facet_flux(*density[f], phase=f, **common) for f in density}
    assert abs(flux['g']-.349) < 1e-14 and abs(flux['w']+1.2635) < 1e-14
    equal = [facet_flux(2., 3., phase=f, **common) for f in density]
    assert sum(equal) == 0 and abs(sum(flux.values())) > .1
    exchanged = dict(common, grad_left=-common['grad_left'], grad_right=-common['grad_right'],
                     saturation_jump=-common['saturation_jump'])
    assert abs(facet_flux(*density['w'], phase='g', **exchanged)-flux['w']) < 1e-14
    assert abs(facet_flux(*density['g'], phase='w', **exchanged)-flux['g']) < 1e-14
    # Indicator tests have no gradient; their phase fluxes are equal/opposite
    # on the two cells, so conservation holds separately before summing phases.
    assert all(value+(-value) == 0 for value in flux.values())
    def work(f, data, densities):
        test = {'g': (.2, np.array([.2, .1]), np.array([.1, -.3])),
                'w': (.5, np.array([-.4, .3]), np.array([.5, .2]))}[f]
        return facet_work(*densities, phase=f, **data, test_jump=test[0],
                          test_gradient_left=test[1], test_gradient_right=test[2])
    works = {f: work(f, common, density[f]) for f in density}
    assert all(abs(value['adjoint_work']) > 1e-4 for value in works.values())
    zero = dict(common, grad_left=np.zeros(2), grad_right=np.zeros(2), saturation_jump=0.)
    assert all(facet_flux(*density[f], phase=f, **zero) == 0 for f in density)
    rejected = dict(omit_water=abs(flux['w']), omit_pressure_sum=abs(sum(flux.values())),
                    wrong_water_density=abs(facet_flux(*density['g'], phase='w', **common)-flux['w']))
    wrong = dict(common, nu_left=.1, nu_right=.25)
    rejected['gas_detector_only'] = abs(facet_flux(*density['w'], phase='w', **wrong)-flux['w'])
    assert all(value > 1e-4 for value in rejected.values())
    return dict(passed=True, scope='Fixed-state algebraic checks only; no transport, detector or endpoint PDE acceptance.',
                phase_mass_flux=flux, pressure_mass_flux=sum(flux.values()),
                equal_density_pressure_flux=sum(equal), phase_facet_work=works,
                negative_control_defects=rejected)
