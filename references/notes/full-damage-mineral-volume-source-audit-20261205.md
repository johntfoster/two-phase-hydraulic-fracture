# Full-damage mineral volume and the source porosity law

The active extension has a compressible intact mineral and a constrained
fully damaged mineral volume. The two limits have different constitutive
roles. This audit changes no material equation or MOOSE object.

## Exact source checks

The original finite-deformation source is revision
`9e469c871ccf833287771e447b90761cc5c5ab03`, preserved in the accepted review
snapshot's `reference-source/finite_deformation_biot.tex`. Its manifest hash
is verified by the checker. The intact mineral equation retains finite
`K_s` and a pressure-dependent mineral volume. Setting damage to zero in
the active extension recovers that equation, including finite deformation
and nonzero pressure. It does not set the mineral volume to one generally.

Wilson--Landis Eq. (2.52), printed page 273, multiplies pressure-quadratic
storage by `1-g_m`. Their Eq. (2.57b), printed page 274, gives the pore
volume. The fully fractured discussion on printed page 275 explicitly
sets that volume to

$$
J\phi=\varphi_0+(J-1).
$$

With the matched initial normalization `phi_s0 = 1-varphi_0` and conserved
solid reference mass, this gives

$$
J\phi_s=\phi_{s0},\qquad \bar J=1.
$$

Thus the fully damaged constraint has a source-matching purpose. It is
stronger than the intact finite-deformation reference law and is not a
consequence of solid mass conservation by itself. The source emphasizes
hydrostatic response in an opening strain state and porosity approaching
one at large opening. Its algebraic pore-volume identity also imposes a
restriction in compression, wherever pore volume is required to be positive.

## Coupling, storage and admissibility

At the reference state used for the constitutive small-opening expansion,
with fracture energy of higher order, the active law gives

$$
B=B_0+(1-B_0)g_m,\qquad
\left.\frac{\partial(J\phi)}{\partial p}\right|_{\mathbf F,d}
=\frac{1-g_m}{N},\qquad
\frac1N=\frac{\phi_{s0}-K/K_s}{K_s}.
$$

These are the Wilson--Landis coupling and storage coefficients. At full
damage the mineral contribution to pressure storage vanishes. Compressible
gas and water still have their own EOS storage; zero mineral storage does
not make the two-fluid mass system incompressible.

Keeping fixed solid mass, the exact fully fractured source pore-volume
identity, and nonzero mineral pressure compressibility at full damage
would be inconsistent: differentiating that pore-volume identity at fixed
mixture volume gives zero mineral pressure compliance. A revision that
retains such compliance must identify which source closure or matching
requirement changes. No such revision is adopted in this audit.

The selected closure requires positive pore volume, so at full damage
`J > phi_s0`. It is consequently restrictive in compaction. For example,
with `K=0.6`, `K_s=3`, `phi_s0=0.8`, and zero pressure/fracture density,
the intact mineral equation at `J=0.75` gives `bar J=J^(1/4)` and pore
fraction about 0.00735. The full-damage formula at the same `J` gives
-0.06667, outside its admissible domain. This compares constitutive states;
it is not a coupled solution or an irreversible loading trajectory.

The observed corner violations therefore expose both a restricted domain
and a lack of pointwise numerical preservation. They do not establish
continuum nonexistence or ill-posedness. Fixed-inlet histories have remained
sampled-admissible under the same law. Negative pore fractions must be
retained as exclusions, not clipped into accepted flow evidence.

## Verification and manuscript clarification

`verify_mineral_damage_source_limit.py` checks 63 local states, including
nine intact-reference comparisons, finite-pressure/root
derivatives, damaged coupling/storage and full-damage porosity. The maximum
absolute root-derivative discrepancy is 4.67e-12 against 2e-8; the maximum
intact source residual is 6.58e-15. Vanishing tangents are checked in absolute
error, not claimed to have resolved relative accuracy. A shortcut that
sets the mineral volume to one at every damage violates the intact source.

The first pass checked the intact source only at the unloaded reference
point; its source and receipt are preserved. The second pass also checks
finite compression/suction and expansion/pressure. The active manuscript
now states the full-damage source identity and its positive-pore-volume
restriction explicitly. The rebuilt manuscript's page 10 was rendered and
inspected. No coupled compaction closure, pointwise positivity guarantee,
physical-viscosity range or item-9 completion is established here.
