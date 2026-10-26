# Preparatory audit disposition

This record distinguishes established local results from outstanding candidate
requirements. It does not confer source-fidelity clearance or acceptance.
The controlling parent and all prior reports remain unchanged.

## Compressible solid energy

`compressible-energy-compatibility-audit.md` gives a constructive PS-04 witness.
Its equations C3–C5 show that an energy depending on
\(H=a_s^{1/3}\bar F_s\) and intrinsic density satisfies the parent's scalar
distension compatibility identically. C5 supplies a compressible example;
C8 states its EOS domain and the subsequent Hessian calculation restricts
local stability. This establishes existence, not the admissibility of every
energy, load path, or anisotropic tensor-distension law.

Disposition: retain this family as an illustrative constitutive candidate.
Select its fracture split and parameters explicitly before implementation.
The C=0 branch has a nonnegative degradable elastic energy; the nonzero-C
branch needs care because its proposed degradable part is not nonnegative
everywhere. Both intrinsic solid densities remain variable.

For current-phase-volume fracture with a spatial gradient, retain the pressure
term \(-G_c\Gamma\), metric stress, and fixed-reference-gradient tensor
Legendre correction C16. Do not substitute the trace-based scalar coefficient
C15 for that tensor. The full cross-phase Model II collection is not supplied
by this phase-local witness. The report's seven checks were rerun successfully;
the report/script digests and output are in
`validation/evidence/compressible-audit-reproduction-2026-10-26.json`.

## Capillary force and power

`capillary-boundary-power-audit.md` establishes that the parent's bulk stress
and printed natural traction differ by \(\phi\gamma I\). Its A3–A8 show
the exact algebra and weak form. Its separate kinetic-plus-storage derivation
A9–A13 leaves the boundary-power residual
\(\int_{\partial V}\phi\gamma v\cdot n\,da\) in the neutral isothermal
common-velocity branch. This is a local balance-identity obstruction, not a
full initial-boundary-value solution or a proof that every parent branch fails.

Disposition: PS-10 remains open. The report's A14–A15 identify a constructive
route using the same capillary functional on the skeleton-moving domain.
The corresponding Reynolds/shape term changes the aggregate natural traction
without changing the energy density, current accumulated mass weight, or
recipient-energy insertion convention. This is a documented correction to
the domain variation, not an inherited identity of the pinned source.

The follow-up audit must propagate the correction through the common solid
and separate fluid variations, arbitrary relative velocities, mass-conserving
conversion, and the complete force/power ledger of the selected neutral
isothermal branch. It must determine whether additional interface work is
derived or remains unspecified. No corrected traction is yet approved as a
completed governing law. The six checks embedded in the first report were
rerun successfully; evidence is in
`validation/evidence/capillary-audit-reproduction-2026-10-26.json`.

## Cross-phase storage and next gate

The working `source-specialization-contract.md` supplies a total-storage
derivative map for the common solid mass fraction. A separate auditor has the
immutable preparatory snapshot
`418e1ea070dd22223b6a72b9e38bbde3ee4951d355b4e8173342303c9dc4a6c2`, including
exact parent contexts, with no access to these other audit reports. Its local
algebra review is pending. This snapshot is not a complete manuscript or a
scientific acceptance round.

After both pending reports: resolve the source-convention findings, write the
complete two-model variational and Coleman–Noll derivation, establish the
equation-to-implementation map, and then adapt and verify code. No legacy run
or local symbolic check substitutes for that verification. The three-reviewer,
editorial, final-review and delivery gates in GOAL.md remain outstanding.
