"""Nodal normal-cone reactions and finite-step work for irreversible damage.

Trace eq:ct-irreversibility and eq:ct-damage-weak. Energetic and viscous rows
are assembled before imposing bounds. Keep constraint work separate from
physical heating and retain residuals on all nonprescribed nodes.
"""
import numpy as np


def measure(energetic, viscous, damage, previous, prescribed, dt,
            primal_tolerance=1e-12, relative_force_gate=2e-6):
    energy, viscosity, d, old = [np.asarray(v, float) for v in [energetic, viscous, damage, previous]]
    fixed = np.asarray(prescribed, bool)
    assert d.ndim == 1 and all(v.shape == d.shape for v in [energy, viscosity, old, fixed])
    assert dt > 0 and all(np.all(np.isfinite(v)) for v in [energy, viscosity, d, old])
    R = energy+viscosity
    upper = (d >= 1-primal_tolerance)&~fixed
    lower = (d <= old+primal_tolerance)&~upper&~fixed
    free = ~upper&~lower&~fixed
    lambda_upper = np.where(upper, np.maximum(-R, 0.), 0.)
    lambda_lower = np.where(lower, np.maximum(R, 0.), 0.)
    equation = R+lambda_upper-lambda_lower
    equation[fixed] = 0.
    scale = max(float(np.max((abs(energy)+abs(viscosity))[~fixed], initial=0.)), 1e-20)
    complementarity = max(float(np.max(abs(lambda_upper*(1-d)), initial=0.)),
                          float(np.max(abs(lambda_lower*(d-old)), initial=0.)))
    force_error = float(np.max(abs(equation), initial=0.))/scale
    complementarity_error = complementarity/scale
    primal_error = max(float(np.max(old-d, initial=0.)), float(np.max(d-1, initial=0.)),
                       float(np.max(-old, initial=0.)), float(np.max(old-1, initial=0.)))
    rate = (d-old)/dt
    upper_work = float(lambda_upper@rate)
    lower_work = float(-lambda_lower@rate)
    row_power = float(R[~fixed]@rate[~fixed])
    return dict(passed=bool(primal_error <= primal_tolerance and force_error < relative_force_gate
                           and complementarity_error < relative_force_gate),
        primal_tolerance=primal_tolerance, relative_force_gate=relative_force_gate,
        maximum_primal_violation=primal_error, force_scale=scale,
        relative_normal_cone_equation_defect=force_error,
        relative_complementarity_defect=complementarity_error,
        upper_nodes=int(upper.sum()), lower_nodes=int(lower.sum()), free_nodes=int(free.sum()),
        newly_upper_unique_nodes=int(np.count_nonzero(upper&(old < 1-1e-10))),
        upper_endpoint_constraint_work=upper_work, lower_endpoint_constraint_work=lower_work,
        endpoint_normal_cone_work=upper_work+lower_work,
        nodal_damage_row_power=row_power,
        damage_row_power_plus_constraint_work=row_power+upper_work+lower_work,
        vectors=dict(residual=R, energetic=energy, viscous=viscosity, damage=d, previous=old,
                     prescribed=fixed, lambda_upper=lambda_upper, lambda_lower=lambda_lower,
                     normal_cone_equation_residual=equation))
