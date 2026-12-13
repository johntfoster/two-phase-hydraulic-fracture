# Independent simulated scientific review — constituent derivation

Scope: the sole active finite-deformation reference-model damage energy, its
A/B constituent extension and the separate gas/water pressure and storage
relations. This is a simulated AI review of the frozen scientific snapshot,
not journal acceptance or verification of a completed MOOSE implementation.

## Snapshot integrity

The SHA-256 digest of `manifest.json` is
`f567e850f1859d05469bc56dfce2add48350de4836b15d71991e02e3e16c93d6`,
which matches the declared identifier. All 26 payload hashes were recomputed;
there are no missing files or mismatches. Only the immutable snapshot was
read for scientific source content. No manuscript or implementation source
was edited, and no other review report was consulted.

## Derivation assessment

**Constituent normalization.** In `sections/constituent_extension.tex:25–39`,
the calibrated energy per reference mixture volume is divided by
`phi_s0*rho_bar_s0` to obtain the specific constituent bulk energy. Its actual
reference contribution is subsequently weighted by `J*rho_s`. These are distinct
operations. At fixed reference constituent mass, varying its current fraction
changes `bar J_s` by `J*rho_bar_s0/(J*rho_s)`. Consequently the current mass
cancels from intrinsic pressure equilibrium, leaving precisely the mineral
residual at `sections/coupled_theory.tex:439–447`. The construction does not
silently equate the evolving mass with its calibration value or postulate a
composition-dependent averaged bulk modulus.

**Mineral equation and admissible branch.** Writing, for this audit only,
`c=(phi_s0-K/K_s)*(1-g_m)/K_s`, `x=(K/K_s)*(1-g_m)` and
`R=x*ln J-phi_s0*ln bar J_s`, the penalty is `R^2/(2c)`.
Its intrinsic-volume derivative is `-phi_s0*R/(c*bar J_s)`.
Adding the current-solid-volume fracture energy therefore gives
`R=c*(p_E+h_s)*bar J_s`, exactly the displayed logarithmic residual.
The derivative with respect to logarithmic mineral volume is
`phi_s0+c*(p_E+h_s)*bar J_s`; this proves the stated nonnegative-pressure
monotonicity and the selected positive-tangent suction branch. Full damage
is explicitly treated as an intrinsic-volume constraint, not a state of
finite intrinsic compressibility.

**Reference Piola and crack-gradient work.** At fixed intrinsic volume,
the penalty's deformation derivative is `(R/c)*x*F^{-T}`. Substitution of
mineral equilibrium gives the second line of
`eq:active-constituent-piola` (`coupled_theory.tex:470–481`) with the correct
actual-mass weight. The derivative of the spatial crack metric contributes
`-J*(grad_x alpha tensor xi_alpha)*F^{-T}`. The aggregate pressure term is
`-J*p_E*F^{-T}`. Thus the displayed formula matches the parent-style total
inviscid Piola stress, before the separately assembled fluid viscous stresses.

The capillary cancellation has the correct signs. From phase equilibrium,
`p_f=p_E+gamma_f`, and homogeneity gives `sum_f phi_f*gamma_f=phi*gamma`.
Summing the frozen skeleton and fluid natural tractions therefore gives
`sigma_s_prime-p_E*I`. The cancellation in aggregate traction does not remove
the separate phase fraction-gradient forces or their work.

**Shared damage force and microstress.** Differentiating the penalty at
fixed deformation and intrinsic density gives
`(R/c)*x_alpha*ln J-R^2*c_alpha/(2*c^2)`.
Substituting mineral equilibrium yields exactly the second and third sums of
`eq:active-constituent-damage-force` (`coupled_theory.tex:492–506`).
The degradation derivative and current-volume crack derivative supply the
first and fourth sums. The common microstress in
`constituent_extension.tex:49–59` is correctly weighted by the separate
current phase volumes; its reference coefficient is `J*F^{-1}*xi_alpha`.
The reminder to differentiate the mineral roots in consistent tangents is
necessary and present.

**Pressure and fluid storage.** The mixed-derivative identity at
`coupled_theory.tex:537–545` follows from the solid pressure Legendre transform
at fixed reference constituent masses. Differentiating its pressure derivative
`sum_s (J*rho_s)*bar J_s/rho_bar_s0-J` with respect to deformation produces
the displayed tensor, with the indicated ordering of `F^T`.
The root derivative includes the spatial crack metric. The capillary pressure
relations and the independently reconstructed gas/water masses at
`coupled_theory.tex:523–533` have the correct signs and preserve distinct
phase storage. Successive reconstructed masses, rather than a pressure-only
compressibility approximation, are required for the declared discretization.

**Single-solid correspondence and active-law selection.** With one surviving
constituent of reference mass `phi_s0*rho_bar_s0`, the constituent energy and
fracture-volume weighting reduce to the independently stated single-solid
reference construction. Zero damage and zero damage gradient recover the
reference finite energy and mineral law exactly. The damaged Wilson–Landis
claim retains its explicit small-opening/toughness scaling and separate flow
qualification. Source symbols and reference/current normalizations agree with
the pinned finite pressure-coupling source included in the snapshot.
`main.tex` includes the new constituent extension and excludes the old
homogeneous separable benchmark. The appendix identifies Wilson–Landis equations
as comparison data, not an alternative active solid material.

## Independent numerical cross-check

I independently reconstructed the two-solid relaxed pressure potential and
solved each logarithmic mineral root with a bracketed scalar solver. I compared
centered differences of that potential with the displayed aggregate Piola,
damage coefficient and reference microstress. The actual solid masses were
chosen independently of the calibration masses to exercise the new normalization.

Test state: `F=[[1.12,.13,-.03],[.02,.96,.05],[.01,-.04,1.08]]`, damage `.37`,
reference damage gradient `(.18,-.12,.09)`, common pressure `.24`, and centered
step `2e-6`. The parameter order below is
`(phi_s0,rho_bar_s0,G,K,K_s,G_cs,ell_s,shape,actual_reference_mass)`:

- A: `(.31,2.0,1.2,2.7,19.,.7,.24,1.02,.67)`.
- B: `(.22,3.1,.8,1.9,22.,1.1,.31,1.04,.53)`.

Maximum absolute differences were:

| Quantity | Defect |
| --- | ---: |
| Aggregate reference Piola | `2.60e-11` |
| Reference damage coefficient | `9.75e-12` |
| Reference microstress | `1.36e-11` |

This is a targeted independent check of the displayed multiphase extension,
not a replacement for the implementation's future automated Jacobian,
conservation, core-flood and spatial propagation tests.

## Required changes

None identified within this derivation-review scope.

## Optional clarifications

- **D-O1 — `sections/coupled_theory.tex:464–466`.** State explicitly that a
  fixed absent constituent is removed from the active sums before evaluating
  its density and calibration ratios. The current statement already has the
  standard reduction interpretation; spelling out the evaluation order would
  help the implementation handoff avoid `0/0` expressions.
- **D-O2 — `sections/coupled_theory.tex:468–489`.** Calling the displayed
  Piola the aggregate inviscid stress coefficient would be more precise than
  “solid contribution,” because its last line includes the full aggregate
  pressure traction. The formula itself and the subsequent viscous addition
  are correct.

ACCEPT
