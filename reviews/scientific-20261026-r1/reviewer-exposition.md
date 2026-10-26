# Independent simulated scientific review — exposition and notation

## Scope and isolation

Reviewed immutable snapshot `scientific-20261026-r1/snapshot`, snapshot ID and manifest SHA-256 **1a2255f8d5a9cb5282194d64ba47b00993c6aa31bec2fd68d14acaad5c0ab935**. This is an independent simulated review, not an external human referee report. I read only this snapshot for scientific content. I did not inspect sibling reports, other snapshots, live manuscript/code, or review histories. My only project write is this report; extracted PDF text and rendered pages are in `/tmp`.

I assess the stated four-positive-phase, neutral/isothermal, scalar-distension, C=0 elastic witness: three-dimensional constitutive theory and a full-dynamic one-dimensional plane-strain implementation. I do not demand a three-dimensional PDE implementation, material calibration, arbitrary reservoir boundaries, phase disappearance, or an unforced nonuniform discrete-energy theorem that the manuscript explicitly excludes.

## Integrity and evidence audit

- Outer manifest: **127/127 payload files matched**; no missing, mismatched, or unlisted payloads. `MANIFEST.json` and `SNAPSHOT_ID` are correctly self-excluded, and the ID equals the manifest digest.
- Nested sweep: **132 successful digest comparisons**: 44 nested evidence-manifest entries, 28 source bindings, 18 parent-source bindings, one homogeneous-reference source, one figure script, one figure input, two figure outputs, one framework patch, and the logs and CSVs of all 18 recorded runs. Recorded input-deck names resolve within the snapshot. No binding mismatch was found. External executable/library hashes identify recorded runtime artifacts, not shipped binaries; I did not claim to verify or rebuild those absent binaries. The supplement explicitly requires rebuilding.
- I inspected the independent homogeneous reference, symbolic MMS generator, compiled test runner, constitutive checker portions, complete C++ material and kernel, equation map, and numerical evidence. The material uses the same current-gradient and composition derivatives as the equations. The kernel retains acceleration, relative advection, conversion momentum, and kinetic affinity offsets. The forced MMS explicitly supplies loads to all 18 rows; its evidence is correctly described as operator verification, not a physical open-boundary solution.
- The reported 204 checks and maximum scaled error, homogeneous endpoint/energy values, temporal orders, compiled Jacobian discrepancies, and spatial error table agree with the preserved summaries. The CSV/log bindings establish which recorded outputs those summaries describe. I did not rerun simulations or count replayed tests as additional evidence.

## Scientific and source-fidelity assessment

I read the actual controlling parent `main.tex` and `defs.tex`, and relevant governing passages of `material_mass.tex`, `virtual_power_derivation.tex`, `multicomponent_solids.tex`, `pulled_back_solid_skeleton.tex`, and `technical_setting.tex`. In particular:

- The parent `eq:W_def` includes positive recipient-storage insertion work, and its `eq:el_conversion_component` and `eq:MC_admissible_conversion_component` support the candidate's Eqs. (16), (20), and (21). The candidate is not silently using an older transfer-potential law containing an extra solid free-energy term.
- The parent phase-reference mass constraint is distinguished from the candidate's common-skeleton-reference masses. The cross-phase mass ratio is explicitly new and is not confused with the parent's within-phase fractions.
- The scalar restriction in parent `eq:MC_scalar_distension_stress_restriction` is the appropriate authority for candidate Eq. (23). The candidate appropriately declines to assert unrestricted tensor-distension admissibility.
- The parent's printed natural traction lacks the added skeleton-domain capillary shape contribution, and the printed energy balance uses the different interfacial/rate accounting discussed by the candidate. Candidate Eqs. (24)–(25) and (32), and their surrounding prose, identify these as corrections rather than attributing them unchanged to the parent.

The pressure/chemical-potential collection and reduced-energy chain are coherent: the explicit fracture insertion term cancels from the mass potential while its pressure/composition derivatives remain; composition terms cancel from fraction equilibrium, not from conversion power. The negative current-gradient metric stress is retained. The distinction between nonconservative and conservative total momentum in Eq. (27) is stated correctly, as is the reason the conversion momentum term survives in the former. The free-plus-kinetic balance, constitutive dissipation, and homogeneous specialization are mutually consistent at the stated strength. Constitutive interpolation, compression degradation, and barotropic EOS choices are explicitly choices rather than deductions from thermodynamics.

The numerical scope is unusually clear: constitutive checks at nondiagonal three-dimensional states are not presented as three-dimensional PDE verification; forced spatial tests are not unforced energy-decay tests; the diminishing fluid-mass orders are reported without an unsupported explanation; homogeneous energy defects are not attributed to a general finite-element energy estimate. I found no scientific defect here requiring a new model, new experiment, or additional convergence campaign.

## Required minor corrections

### E-01 — Define or remove the unexplained hat on the homogeneous chemical potentials

**Location:** `sections/verification.tex:72` and `:85`; PDF p. 12, Eqs. **(58)** and **(60)**. The governing definition is `sections/coupled_theory.tex`, Eq. **(18)**, with the reduced derivative in Eq. **(46)** and affinity in Eq. **(38)**.

The verification switches from `mu_i` to `hat{mu}_i` without defining the latter anywhere in the candidate. In the controlling parent a hat can denote an electrochemical potential, so the decoration is not safely self-explanatory in a paper that carefully specializes to neutrality. The independent reference actually computes the neutral mass derivative and uses it directly in the affinity.

**Required remedy:** use the already defined `mu_i` in both equations, or define the hatted quantity before its first occurrence and explicitly relate it to `mu_i` in this neutral, zero-velocity specialization. Do not add a kinetic or electrical contribution to the implemented benchmark merely to justify the notation. This is a local definition correction, not a numerical discrepancy.

### E-02 — Do not reuse the damage viscosity symbol as its weak-form test function

**Location:** `sections/coupled_theory.tex:491`–`:495`, PDF p. 8, Eqs. **(39)**–**(40)**, versus `:655`–`:657`, PDF p. 10, Eq. **(51)**.

`eta_d` is the nonnegative physical damage viscosity in the constitutive inclusion and dissipation, but the identical symbol later denotes the arbitrary scalar test function multiplying the damage residual and appearing under `Grad`. The constitutive viscosity has not ceased to exist: it is still inside `R_0` in that same weak form. The preceding generic test-function sentence does not provide an unambiguous separation between these simultaneous roles.

**Required remedy:** give the damage test function a distinct symbol (and introduce it with the other test functions), leaving the viscosity notation unchanged. No equations or computed values otherwise need change.

## Optional clarification

### E-03 — Add explicit phase-reference and traction-measure definitions

**Location:** `sections/coupled_theory.tex:162`–`:175` (Eq. **(15)**), `:326`–`:334` (Eq. **(28)**), and `:633`–`:650` (Eq. **(50)**).

For a reader not already fluent in the parent, one sentence defining `V_{i0}`, `J_i`, and `rho_{i0}` as the phase-attached reference region, phase-map Jacobian, and initial partial density would sharpen their contrast with `V_0`, `J`, and `m_i`. Likewise, explicitly stating the surface-power pullbacks `t_0 dA = t_d da` and `t_{0i} dA = t_i da` would close the otherwise implicit measure convention. The current equations imply these conventions and I did not find a contradictory factor; this is optional exposition, not a required change in mechanics.

## Numbering, citations, and presentation

I followed `main.tex` input order and the numbered equation/align rows: Eqs. (1)–(7) are kinematics/mass, (8)–(13) energy, (14)–(28) variation/momentum/damage, (29)–(36) power, (37)–(44) closures, (45)–(55) reference forms/limits, and (56)–(60) verification. All **60** source equation labels agree with `build/main.aux`; all equation numbers are present in the extracted PDF. Cross-reference targets resolve, including the verification range (58)–(59). Findings above use the actual PDF numbering, not an assumed earlier numbering.

Citation parsing allowed optional arguments and checked both directions: the candidate's **six cited keys equal its six bibliography entries**, with matching AUX bibliography keys; no uncited entry or missing citation was found. This is an internal citation/bibliography audit, not an external re-verification of publisher metadata. Parent citations were read in their original governing context; the candidate is not being held responsible for every bibliography entry of the archived parent.

The recorded LaTeX log has no substantive warning, missing-character, undefined-reference/citation, overfull, or underfull diagnostic. The `rerunfilecheck` package-identification line is not a warning. PDF text contains no unresolved `??` reference marker. Rendered pages 4, 7, and 12–14 were visually inspected: equations and their numbers are readable, the plot has legible axes/legend and its first-order guide is clearly identified, both tables fit, and captions are separate from surrounding prose. No layout revision is requested.

## Recommendation

The theoretical contribution and supporting evidence are ready at their explicitly limited strength. Resolve E-01 and E-02 as small notation edits before acceptance; E-03 is optional. Neither required correction calls for a change of scientific claims, new simulations, or stronger validation assertions. Snapshot integrity was rechecked after writing this report.

MINOR REVISION
