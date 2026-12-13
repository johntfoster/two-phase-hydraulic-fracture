"""Signed endpoint work of the initial prescribed-seed roundoff correction.

Raw source-minus-internal work is minus the complete nodal damage test power.
After subtracting free-node cone work, add r_fixed dot Delta d_fixed / dt.
This signed numerical correction is separate from physical dissipation.
"""
import numpy as np


def seed_correction_power(current, previous, residual, dt, *, first_step,
                          explicit_unit_seed_bound, bound_tolerance):
    current, previous, residual = map(np.asarray, (current, previous, residual))
    assert current.shape == previous.shape == residual.shape and current.size
    assert np.all(np.isfinite(current)) and np.all(np.isfinite(previous))
    assert np.all(np.isfinite(residual)) and np.isfinite(dt) and dt > 0
    assert np.max(abs(current-1)) == 0, 'Current prescribed seed must be exactly one'
    delta=current-previous
    if np.max(abs(delta)) != 0:
        assert first_step and explicit_unit_seed_bound
        assert bound_tolerance == 32*np.finfo(float).eps
        assert np.min(previous-1) >= 0 and np.max(previous-1) <= bound_tolerance
    return dict(fixed_seed_test_power=float(residual@delta/dt),
        maximum_fixed_seed_increment=float(np.max(abs(delta))),
        initial_seed_roundoff_correction_accounted=bool(np.any(delta != 0)))
