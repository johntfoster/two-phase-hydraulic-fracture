# Requested KGD profile figures

The dedicated profile figure uses the audited target stages at approximate
half-lengths25,50and75. The final-journal Figure7 labels these three
lengths and plots upper displacement u_y/ell0. The caption and adjacent
text on physical PDF page21 do not specify a numerical sampling height.
Keep this distinction when comparing a continuous diffuse calculation
whose normal displacement vanishes on its symmetry line.

`render_kgd_target_profiles.py` requires the completed execution, full six
physical checks and bound profile extraction. It verifies the original PDF
hash against the published-curve metadata. Use the matching toughness or
viscosity CSV family and Darcy exponent8. Preserve those source files.
The plotted source band is the extracted stroke footprint, not statistical
uncertainty. The finite-model curves show displacement increments from
their own prepared state, divided by the finite opening scale, at reference
heights h,1and2. Record the difference between total displacement and the
increment, the actual attained length and its mismatch from the target.

For the toughness regime, the dotted analytical curve is evaluated at the
same injected volume and at height h. Its pressure and length are not
fitted to the finite solution. The uniform-pressure reference is omitted
for the viscosity regime. The figure and discrepancy records retain the
unknown source sampling height; they do not certify physical surface
opening or overall KGD agreement.

The eligibility-only check at time0.15002 confirms that all three targets
are unavailable and produces no figure. A real figure requires at least
one attained stage. Partial figures label the remaining computed stages
as unavailable; they do not synthesize fields for those stages.

The observer is
`.agent-runtime/detached-launches/KGD-target-profile-renders-r1-state.json`.
It follows the existing physically audited milestones, renders each newly
available profile family under a distinct case-bound filename, and stops
when all three requested profiles have been rendered or the source
campaign terminates. The native session must inspect the resulting pages
and quantify the discrepancies before adding a new manuscript figure.
The twelve current manuscript figure bindings remain unchanged meanwhile.
