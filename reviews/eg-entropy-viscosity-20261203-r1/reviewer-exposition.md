# Independent exposition, notation and claims review

Simulated independent AI review of the intermediate numerical-method scope in
`snapshot/REVIEW_SCOPE.md`. I reviewed only the frozen scientific state and did
not consult other reviewer reports. Locations below are relative to `snapshot/`.

The raw SHA-256 of `manifest.json` is
`b97bdaa2a3fd5133dee485992da7680e71d51b51a192dc485d07b3757c4603b6`,
matching the declared identifier. I independently re-hashed all 309 listed
files: no missing files or mismatches. I made no snapshot changes.

The method exposition makes the principal scientific distinctions clearly:
reference mass versus intrinsic density, physical versus artificial flux,
paired gas diffusion versus the separate water row, intrinsic Brinkman shear
versus a numerical principal-symbol resistance, and point evaluation versus
the detector's cell-mean source. The accepted-state freeze, raw saturation
limits and absence of a maximum-principle or uniform-stability claim are
explicit. The short fracture results are appropriately separated from loading
and propagation convergence. I inspected the source and rendered appendix
pages 28–29; the new resistance, speed and point-source displays are legible.

## Required changes

**EX-01 — Identify the reported core-flood norm as an error of cell averages.**
`sections/verification.tex:40–44` calls the three numbers saturation
\(L^1\) errors. However, `validation/reference_model/verify_core_flood.py:107–108`
first averages the numerical linear field over each cell and the exact
solution over the same cell, then sums the absolute differences of these
averages. This is \(\sum_E |E|\,|\overline S_{h,E}-\overline S_E|\), not
\(\int |S_h-S|\,dX\). Cancellation inside each cell makes the distinction
material for an enriched linear transport field. Independent integration of
the raw piecewise-linear field from the frozen Exodus files against the
included entropy solution gives approximately 0.05376362, 0.03027954 and
0.01701106, rather than 0.05100886, 0.02826525 and 0.01544475. Both sequences
decrease. Thus this does not invalidate the observed refinement trend, but
the claim needs its actual metric. Define and call the existing quantity the
cell-average saturation error, or compute and report the field norm. Align
the receipt/plot labels and matrix wording with that choice. This is a
bounded evidence-label correction, not a request for additional PDE runs.

**EX-02 — State the scalar-permeability specialization and use the defined
viscosity notation.** `sections/crack_flow.tex:85–88` defines a general
symmetric positive definite phase permeability tensor
\(\boldsymbol\kappa_f\) and \(\mu_f^{\rm visc}\).
`sections/eg_discretization.tex:18–21,153–168` switches to
\(\kappa k_{{\rm rel},f}\) without stating
\(\boldsymbol\kappa_f=\kappa k_{{\rm rel},f}\mathbf I\), and the first
Darcy weight uses the otherwise undefined \(\mu_f\). The implemented new
resistance has scalar drag (`moose_app/src/materials/ReferenceEGBrinkmanTransport.C:58–59`).
State this isotropic specialization next to the first numerical mobility,
define the positive absolute and relative permeabilities, and use
\(\mu_f^{\rm visc}\) consistently. Qualify the exact Darcy-recovery statement
by that specialization. This prevents the numerical expression from appearing
to recover the preceding general anisotropic physical law without restriction.

## Optional notes

**EX-03 — Introduce the volume flux before the Darcy transport scale.**
`sections/eg_discretization.tex:108–114` uses \(\mathbf q_g\) before its
definition at line 142. Move or repeat
\(\mathbf q_f=\phi_f(\mathbf v_f-\mathbf v_{\mathcal S})\) at first use,
and identify \(\Pi_0^E\) explicitly as the element-mean projection near
lines 93–102. The later prose allows the intended reading, so this is an
editorial improvement.

**EX-04 — Refresh the baseline map entry.**
`moose_app/EQUATION_MAP.md:16` still says fracture migration is pending,
whereas `validation/README.md:77–83`, the later map entries and the review
scope identify the intrinsic production fracture deck as migrated and only
other fixtures/matched-flow transport as pending. Replace the broad phrase
with the specific remaining fixture scope.

The frozen new receipts support the scoped convergence, ledger and derivative
claims apart from the norm label above. The raw-bound statements explicitly
admit excursions outside the initial/injected interval, and no propagation
acceptance is inferred from the twenty-step smoke cases. Historical material
verification remains background to this intermediate review; I did not rerun
the application or treat archived constitutive acceptance as acceptance of
this numerical port. The requested corrections can be addressed without
changing the physical model or extending the present review scope.

MINOR REVISION
