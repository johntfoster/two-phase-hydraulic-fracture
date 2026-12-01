# Final independent derivation review

This is a simulated AI scientific review. The SHA-256 of the frozen
MANIFEST.json is 6007ca0ff5ced7fea824d33ca2bc6ce14371fbece4cd3945d3208a6c26ca40cc.
All 56 listed payloads matched their SHA-256 digests. The only unlisted
files are the manifest and snapshot identifier.

## Required findings

None.

## Independent checks

- CF-FD01, momentum and traction. The frozen parent
  virtual_power_derivation.tex, lines 39–88 and 1300–1355, pairs positive
  applied work with the variations and retains the phase pressure and
  conversion terms in fluid momentum. Varying the squared projected
  velocity gradient in crack_flow.tex, lines 65–117, produces the factor of
  two and both fluid and skeleton test terms. Integrating the stress term
  by parts yields the fluid increment div(stress) minus stress times the
  fraction gradient divided by fraction, hence fraction times
  div(stress/fraction). The skeleton receives the opposite fraction-gradient
  term. Adding the phase increments leaves only div(stress), and the
  boundary increment is the fluid viscous traction. The reference weak
  form has the opposite work sign and applies the correct Jacobian and
  inverse-transpose to each spatial gradient. The viscous qualifier also
  preserves the reversible prime in the frozen parent
  multicomponent_solids.tex, lines 2297–2304.
- CF-FD02, heat and entropy. Dotting the viscous forces with the phase
  velocities gives the divergence of fluid traction power minus the
  stress-per-fraction contraction with the specified flux-gradient rate
  (crack_flow.tex, lines 163–201). Symmetry and deviatoric projection
  reduce the contraction to the nonnegative squared projected rate with
  the same positive coefficient. Thus the negative mechanical power and
  positive heat terms cancel in the total-energy balance and leave positive
  production in the isothermal entropy inequality. This accounts for the
  viscous exchange once and preserves the drag transfer-power relation in
  the frozen parent multicomponent_solids.tex, lines 3980–4009. The factor
  of fraction squared in drag agrees with pulled_back_solid_skeleton.tex,
  lines 37–64.
- CF-FD03, limiting flow. The two weights reduce to the stated intact and
  fully broken limits for the chosen quadratic solid energy. The smooth
  single-fluid limit makes the viscous rate the fluid velocity gradient and
  removes the fraction-gradient work. In the barotropic example,
  coupled_theory.tex, lines 611–624, pressure remains a finite unknown as
  reference fluid bulk modulus tends to infinity and the density tends to
  its reference value. The source-free phase mass equation then gives
  incompressibility. In the fully developed channel with zero axial gravity,
  integrating the no-slip solution with quadratic transverse profile yields
  the negative pressure gradient times aperture cubed divided by twelve
  times viscosity, as stated in crack_flow.tex, lines 203–236.

## Optional findings

None.

ACCEPT
