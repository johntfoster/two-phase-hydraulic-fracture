# Backward-Euler work when a damage node reaches its upper bound

The active normal-cone law is `eq:ct-irreversibility`; its weak equation is
`eq:ct-damage-weak`. The manuscript already distinguishes continuous cone
work from finite-step work. The implementation uses the previous accepted
damage as a lower bound and1 as the upper bound. See the damage kernel and
`Bounds` blocks in the bound run input. No new constitutive branch is needed.

Let R_i be the assembled damage residual before imposing bounds, including
the energetic derivative and current-volume viscous term. For a damage degree
of freedom outside the prescribed starter, the discrete inclusion is

R_i + lambda_U,i - lambda_L,i = 0,

with nonnegative multipliers, lambda_U,i(1-d_i)=0 and
lambda_L,i(d_i-d_old,i)=0. Prescribed starter nodes are excluded. Testing with
the backward-Euler damage increment gives

sum_i R_i (d_i-d_old,i)/dt + W_U = 0,

where W_U = sum_i lambda_U,i (d_i-d_old,i)/dt. The lower-bound term vanishes
by complementarity. A node first reaching1 can have a positive finite
increment and positive upper multiplier at the endpoint. Its W_U is therefore
nonzero, although the continuous admissible evolution has zero cone power.
Retain this finite-step constraint contribution separately from physical
viscous heating. Its time-step sensitivity still requires verification.

## Demonstrated accounting gap

The original mechanical audit excludes steps with newly active upper bounds
and tests the remaining raw power against zero. The201-state growing-water
snapshot has four such events, at saved indices169,176,180 and188. Each
contains eight element-corner copies of two distinct newly upper-bound mesh
nodes. Their raw relative work defects are0.3666,0.2149,0.6214 and0.3936.
The raw failure and the stopped downstream queue remain preserved.

`validation/reference_model/measure_damage_bound_work.py` independently
assembles the nodal damage row from the pressure-potential directional
derivative and viscous term on the actual reference rectangles. It evaluates
the upper reactions from that row, rather than fitting a correction to the
aggregate defect. At the four events, all upper reactions have the required
sign. The largest measured projected damage residual is3.08e-18. Adding the
measured upper reaction work to each raw aggregate defect leaves an absolute
defect below5.69e-16. The independently assembled damage-row power gives the
same explanation. The preceding saved index168 has no upper reaction work.

The receipt is
`validation/evidence/reference-model/physical-water-growth-upper-damage-work-diagnostic-r1.json`.
This diagnoses the four failed steps; it does not confer full-history work,
energy-stability or physical opening acceptance.

## Required follow-up

Preserve all raw failed receipts and the no-new-upper-bound audit. Qualify a
separate explicit constrained-work ledger against the existing normal-cone
law. Assemble every relevant nodal residual, verify primal bounds, reaction
signs and complementarity, and retain W_U as a measured finite-step remainder.
Keep the work tolerance unchanged. A missing or wrong-sign reaction must
fail the new ledger. Check every saved interval, the essential-boundary lift
and the complete fluid-energy reconstruction. Verify time-step behavior at
upper-bound events before interpreting the algorithmic contribution as small.
Do not zero the recorded upper-node count, omit failing intervals or replace
the raw defect with an unexplained correction. The original scalar full-history
audit remains running for an independent comparison.
