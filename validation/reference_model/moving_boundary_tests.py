"""Admissible mechanical tests for the moving material exterior with three pins."""
import types
import numpy as np

from batched_compliant_essential_work import Reference


def pin_lift(X, velocity):
    """Extend only the constrained displacement components by zero inside."""
    X = np.asarray(X)
    velocity = np.asarray(velocity)
    assert X.shape == velocity.shape and X.shape[-2:] == (9, 2)
    origin = np.all(abs(X - [0., 0.]) < 1e-10, axis=-1)
    rotation = np.all(abs(X - [6., 0.]) < 1e-10, axis=-1)
    assert origin.any() and rotation.any()
    lift = np.zeros_like(velocity)
    lift[..., 0][origin] = velocity[..., 0][origin]
    lift[..., 1][origin | rotation] = velocity[..., 1][origin | rotation]
    return lift


class PinReference(Reference):
    def work(self, *args, **kwargs):
        # Retain every independent material, pressure and drag calculation;
        # change only which displacement components require an essential lift.
        function = types.FunctionType(Reference.work.__code__,
            dict(Reference.work.__globals__, test_lift=pin_lift),
            argdefs=Reference.work.__defaults__)
        return function(self, *args, **kwargs)


def verify_fields(X, u, velocity, times, parameters, parts):
    assert parameters['moving_boundary_counterfactual']
    bcs = parts['BCs']
    for phase in velocity:
        for axis, displacement in [('x', 'ux'), ('y', 'uy')]:
            variable = 'v' + phase + axis
            bc = bcs[variable]
            assert bc['type'] == 'ADFluidFollowsSolidBC'
            assert bc['displacement'] == displacement
            assert set(bc['boundary'].strip("'").split()) == {'left','right','top','bottom'}
            assert parts['Variables'][variable]['order'] == parts['Variables'][displacement]['order'] == 'SECOND'
    assert bcs['ux']['boundary'] == "'pin_origin'"
    assert bcs['uy']['boundary'] == "'pin_origin pin_rotation'"
    boundary = np.any((abs(X) < 1e-12) | (abs(X - 6) < 1e-12), axis=-1)
    dt = np.diff(times)
    solid = np.diff(u, axis=0) / dt[:, None, None, None]
    errors = {}
    allowances = {}
    # Saved decimal times and the time-integrator difference can round
    # differently. Bound only that arithmetic error, without changing work gates.
    for phase, v in velocity.items():
        errors[phase] = float(np.max(abs((v[1:] - solid)[:, boundary])))
        allowances[phase] = float(256 * np.finfo(float).eps * max(
            np.max(abs(v[1:])), np.max(abs(u)) / dt.min(), 1e-30))
        assert errors[phase] <= allowances[phase], (phase, errors[phase], allowances[phase])
    return dict(maximum_relative_boundary_velocity=errors,
                boundary_arithmetic_allowances=allowances,
                all_boundary_states_checked=len(times)-1,
                zero_relative_boundary_verified=True,
                exterior_solid_motion_allowed=True)
