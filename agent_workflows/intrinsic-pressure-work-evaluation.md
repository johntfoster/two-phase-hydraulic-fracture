# Intrinsic pressure work on thin elements

The pressure-work identity in
`references/notes/intrinsic-pressure-work-by-parts.md` supplies an alternative
evaluation of the existing intrinsic-velocity weak equation. Its volume term
uses the phase-pressure gradient; its interface term uses the pressure jump;
its exterior term retains partial pressure traction. The intrinsic shear,
Darcy drag, separate phase masses and paired entropy diffusion are unchanged.
The relative-flux viscous fraction-gradient term remains required. This
experiment applies to intrinsic velocity with intrinsic Newtonian shear.

The isolated science sources are in
`.agent-runtime/intrinsic-pressure-gradient-cohort-r1/moose_app/`.
The build receipt is in the enclosing cohort. Its source manifest binds the
two modified fluid-balance files and six new pressure-work files against the
qualified unused-gradient base. The production application is unchanged.

The following controls establish separate levels of evidence:

1. `intrinsic-phase-pressure-weak-work-identity-r1.json` in the reference-model
   evidence directory verifies the prescribed integral identity, including
   finite Q2 geometry, discontinuous normal deformation derivatives, variable
   fractions, enriched phase pressures and nonzero exterior tests. Omission
   controls detect missing volume, face and exterior terms.
2. `intrinsic-pressure-work-input-contract-r1.json` verifies the experimental
   closed-box adapter against qualified water and gas–water inputs. Every
   phase mass, pressure-penalty and entropy row stays unchanged. Four defects
   per case are rejected. This is an input check.
3. `intrinsic-pressure-work-AD-actions-r1.json` verifies 33 compiled Jacobian
   actions and 363 row blocks. It probes all displacement, damage, pressure,
   saturation, enrichment and velocity fields at three finite-difference
   increments. The largest best-step fluid-row scaled error is below
   2.25e-10, against the existing 2e-6 gate. Auxiliary reaction rows keep the
   prescribed fields in the nonlinear system; no physical solve is claimed.
4. Compiled original-versus-integrated pressure residuals still require
   quadrature convergence and omitted-face/exterior rejection tests. Use
   `verify_intrinsic_pressure_operator.py`. The science cohort does not
   contain the residual-export problem. The separate
   `.agent-runtime/intrinsic-pressure-gradient-diagnostic-cohort-r1/` adds
   only the previously qualified diagnostic source/header and compiles
   fresh objects. Its manifest binds all 79 science files and the two
   diagnostic files. Preserve the science build and old failed startup logs.
5. After the operator gates pass, run fresh water and gas–water controls with
   `prepared_intrinsic_pressure_gradient.py` and compare with the default
   evaluation using the same library, physical data and solver settings.
   Each preparation must belong to that library. Retain the original domain,
   phase/cell mass, damage, mechanical and fluid work gates. Audit the actual
   new discrete pressure work, including face and exterior terms; an integral
   identity alone cannot certify the finite-quadrature work balance.
6. Only qualified coupled controls authorize the new thin-element flow study.
   Measure physical openings, deformed element spacings, localization and
   matched profiles under GOAL item 9. The algebraic identity and the small
   controls do not establish a physical opening range or a solver improvement.

The adapter initially permits the existing square with all fluid velocity
components fixed to zero on its exterior. It still assembles exterior pressure
work explicitly. It rejects relative-flux velocity variables, the legacy shear
option, incomplete closed walls and remaining fraction-gradient consumers.
The exact P0 pressure jump includes the gas capillary enrichment. Pressure
penalty 4 and paired entropy penalty 4 remain the baseline. Entropy penalties
100 and 1000 retain their separate sensitivity scope.

The Wilson–Landis benchmark keeps its named legacy shear, explicit zero
damaged-grain compliance and published apparent-viscosity correction. The new
pressure evaluation is not adopted in that benchmark.

The 9.5 ms physical-water accepted prefix has passed its independent mass and
work gates. Opening candidates remain unaccepted, and its reference crack tip
has not advanced. The standalone diagnostic plot is
`build/reference-model/physical-stiff-water-opening-diagnostics-r1.pdf`, bound
by the same name in the evidence directory. Its five sections distinguish
opening candidates, deformed spacing, excess-opening strain localization,
velocity gradients and sampling-window flux. The phase-field widths remain
separate measurements in the bound opening receipt. These results do not
replace an active manuscript figure or close GOAL item 9.
