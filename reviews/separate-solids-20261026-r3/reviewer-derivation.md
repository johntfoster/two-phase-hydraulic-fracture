# Independent simulated scientific review — derivation seat

## Scope and recommendation

The current manuscript is scientifically ready within its explicitly delimited scope: separate compressible A/B solids with distinct constant toughnesses and regularization lengths, shared skeleton motion and damage, and separate compressible gas/water phases. The active numerical branch is Model I. This assessment does not extend to archival Model II, multidimensional crack propagation, material calibration, arbitrary reservoirs, phase disappearance, or an unforced nonuniform discrete-energy theorem.

Scientific authority used: the candidate TeX and its included sections, `references/notes/constituent-scope-contract.md:3`, and the exact packaged parent revision `b0610a4f520de54bd164d345e6654a8b206ba376`. Historical derivation notes were not promoted above that contract. This is an independent simulated scientific review, not an external journal referee decision.

## Required corrections

None identified. The comments below record substantive checks, not requests to change already-correct equations.

## Derivation assessment

### D-01 — Separate phases, measures, pressures and mass potentials — checked; no required change

Locations: `sections/coupled_theory.tex:23`, `:55`, `:88`, `:116`, `:213`, `:242` (Eqs. 1–4, 7, 9–11, 15–17).

The four masses and densities remain distinct; sharing motion does not collapse the two solid mass balances. The relations `a_s = J bar-rho_s/bar-rho_s0` retain finite intrinsic compressibility rather than silently setting `a_s=J`. Current-volume fracture storage is exactly `phi_A h_A + phi_B h_B`. Varying the specific energies with transported masses held fixed gives `pi_s=phi_s(bar-rho_s^2 psi^d_{s,bar-rho_s}-h_s)`, not a derivative of the mass weight a second time. Consequently the explicit `h_s/bar-rho_s` cancels from the mass potential but remains in the intrinsic pressure and therefore the equilibrated densities/fractions. Independent differentiation of the reduced energy corroborates all mass and fraction derivatives.

Parent anchors: `references/parent-theory/sections/virtual_power_derivation.tex:74` (`eq:U_def`), `:92` (`eq:C2_def`), `:472` (`eq:primitive_gamma_derivatives`), `:1078` (`eq:equivalent_pore_pressure_capillary_relation`); `references/parent-theory/sections/multicomponent_solids.tex:2310` (`eq:MC_phase_pressure_definitions`), `:2440` (`eq:MC_volume_fraction_restrictions`). The neutral single-component restrictions agree. The added fracture storage is an explicit constitutive extension, not claimed as verbatim parent content.

### D-02 — Deformation metric, scalar distension and pressure-path chain — checked; no required change

Locations: `sections/coupled_theory.tex:71`, `:292`, `:589`, `:646`, `:801` (Eqs. 5–6, 20–21, 39, 42–44, 53).

At fixed reference gradient, varying `F^{-T} q_d` produces the negative metric stress `-grad(d) tensor xi_d`. The phase-weighted microstress is the derivative of both solid crack terms; its pullback is `J F^{-1} xi_d`. The reduced deformation derivative contains both the pressure-volume term and the capillary volume term before fraction equilibrium. Replacing the pressure sum by `p_E` is justified only after imposing the fraction restrictions.

The scalar-distension condition is consistent when the gradient is transported in both derivatives, as the text explicitly requires. The model does not assert the stronger arbitrary-tensor-distension restriction. Parent anchors: `multicomponent_solids.tex:2400` (`eq:MC_distension_force_definition`), `:5891` (`eq:MC_scalar_distension_deformation`), `:5925` (`eq:MC_scalar_distension_stress_restriction`). The reference elastic derivative notation preserves the specified mass normalization; the coefficients in the numerical implementation agree with that normalization.

My independently written scalar energy and gradients, using all three printed nondiagonal deformation states, gave maximum scaled centered-difference error `6.03083694095119e-10` across 63 scalar partial derivatives (9 deformation, 4 mass, 4 fraction, 1 damage, 3 gradient components per state). This is a separate local check, not a rerun or relabeling of the packaged 119-check suite. The determinants independently reproduced `1.18912`, `1.228528`, and `1.2678960000000001`. Direct finite differences of inverse density at fixed pressure/damage/reference gradient checked Eq. 53 with maximum absolute tensor discrepancy `8.753365409895283e-12`.

### D-03 — Insertion power, transfer normalization and conservative momentum — checked; no required change

Locations: `sections/coupled_theory.tex:176`, `:200`, `:260`, `:347`, `:506` (Eqs. 12–14, 18–19, 24–25, 33–34).

Positive recipient storage in insertion work is retained. The resulting `L_xi = muhat_xi - psi_xi + D_xi tau/Dt - |v_xi|^2/2` and the reference-solid normalization give `D_S tau/Dt=|v_S|^2/2`. Fluid offsets survive; they do not generally equal the stationary-solid value. Parent anchors: `virtual_power_derivation.tex:88` (`eq:W_def`), `multicomponent_solids.tex:2863` (`eq:MC_transfer_work_full_recovery`), `:2880` (`eq:MC_transfer_work_reference_normalization`), `:2906` (`eq:MC_admissible_conversion_component`).

Summed mass production vanishes but `sum dot-c_xi v_xi` need not. Its retention in acceleration form and cancellation upon conversion to conservative mixture momentum are correct. Conservative kinetic transport supplies the factor one-half in the source power. A separate numerical contraction at nonzero relative velocities and transfer-potential gradient reproduced `sum muhat dot-c + kinetic-source = sum (psi+L) dot-c` to `9.486769009248164e-20`.

### D-04 — Capillary domain correction and thermal/free-energy collection — checked; no required change

Locations: `sections/coupled_theory.tex:316`, `:391`, `:428`, `:452`, `:491`, `:552` (Eqs. 22–23, 27–38).

The capillary domain-boundary term is included, and the closed-boundary variation is stated before using it. At fraction equilibrium, the reversible force-density sum vanishes because `sum phi_f grad(gamma_f)=0`, while the relative phase-fraction power does not generally vanish. The total traction reduces to the mixture effective stress minus `p_E I` without dropping that power.

The two deviations from the printed parent accounting are disclosed and substantively justified: capillary energy uses a conservative skeleton-volume rate, and intrinsic fluid-density work follows each fluid. These corrections close the independently derived free-energy rate. Parent anchors for the retained interaction and reaction structures are `multicomponent_solids.tex:3190` (`eq:MC_reaction_power_local_thermal_equilibrium`), `:3998` (`eq:MC_interaction_energy_conservation`), and `:4024` (`eq:MC_mechanical_interaction_admissibility`).

I evaluated the raw phase-specific free-energy rate and Eq. 32 at a positive, fraction-equilibrated state with nonzero deformation rate, distinct phase velocities/divergences, phase-fraction gradients, conversion, damage rate and damage-rate gradient. Their absolute discrepancy was `2.7755575615628914e-17`. This check uses the mass balances to construct phase-following density rates rather than suppressing the fluid density-work correction. The resulting reaction/drag/damage closures make the stated dissipative sum nonnegative. An isothermal bath is not confused with thermal insulation.

### D-05 — Strong/weak forms, implementation relation and limits — checked; no required change

Locations: `sections/coupled_theory.tex:686`, `:703`, `:726`, `:759`, `:777`, `:791`; `moose_app/src/kernels/FourPhaseRow1D.C:46`; `sections/verification.tex:131`, `:161`, `:200` (Eqs. 45–53).

Reference fluid acceleration retains relative advection. Integration-by-parts signs in mass, momentum and microforce rows are consistent with the displayed strong equations. The reference microstress contains the deformation metric and variable phase fractions. The boundary test restrictions permit a common normal traction without imposing independent fluid normal traction data in conflict with impermeability.

The compiled implementation uses total mixture momentum plus two fluid rows, an admissible rearrangement of the stated independent phase equations. Its material evaluates the complete reduced deformation derivative; total momentum is therefore represented off the fraction-equilibrium manifold with algebraic fraction rows retained. The three velocities, kinetic insertion terms, four mass rows, and reaction offsets are visible in the source. Its one-dimensional character is accurately stated.

The undamaged, equal-constituent, capillarity-free and infinite-grain-modulus limits are consistent with the governing formulas. The caution that deleting acceleration while retaining kinetic conversion powers does not simply delete kinetic energy from the closed identity is necessary and correct. Positivity and local dissipation are not represented as a global ellipticity or stability result.

### D-06 — Numerical claim trace and rendered source consistency — checked; no required change

Locations: `sections/verification.tex:20`, `:89`, `:115`, `:149`, `:170`, `:193`.

Independent selection of the frozen check records reproduces 119 applicable records, all passing, and largest scaled error `5.566405739121372e-10`. The branch selection is 82 constituent-specific plus 37 shared records; Model II is not counted toward current claims.

Direct reconstruction from the printed constitutive parameters gives initial reference masses `[0.8262, 1.0293750000000002, 0.25633333333333336, 0.4383125]`, initial energy `0.46383083811388354`, and final energy `0.4531284173419985`. With the recorded integrated dissipation, the signed ledger remainder is `-9.67628754899863e-15`, consistent with the quoted absolute defect at floating-point precision. Recomputed backward-Euler orders are `1.1071781794335471`, `1.0587705833651488`, `1.0307917406656286`.

The raw Model I CSVs reproduce the displacement/damage table and the reported fluid error endpoints (`3.8402452508595e-08`, `5.0204193598546e-08`). The Jacobian log records `1.26355e-08` and `1.2654e-08`. All four positive-time unloading rows retain `d_avg=0.3`; the initial zero postprocessor placeholders are correctly excluded, as explained in the supplement. These are inspections/recalculations of frozen evidence, not newly executed compiled solves. The decreasing fixed-time-step fluid-mass orders are appropriately disclosed without asserting a second-order rate or an established cause for the limiting error.

Recursive input-order reconstruction yields 57 equation labels. These exactly match the AUX map, and PDF text extraction gives consecutive printed tags 1 through 57 without gaps. Both citation checks are clean: no missing bibliography keys and no uncited entries. No `??`, undefined-reference warnings, missing-character messages or overfull boxes were found. Figure 1 is cited on page 13 and captioned on page 14, not displaced by several pages. These checks concern extracted PDF text and the build log, not a full visual/typesetting proof.

## Optional notes

No optional improvement is made a condition of acceptance. Further multidimensional, nonuniform unforced-energy, or calibrated studies would expand the research, but are not missing evidence for the claims actually made here.

## Integrity, commands and isolation

Initial top-level check: declared manifest hash and `SNAPSHOT_ID` agree at `1708fe96a5e171840f77b4db5cd308efc985ffe10c852a818a0e1e08ff06da2c`. All 134 listed payloads were rehashed. Hash mismatches: **0**. Listed-but-missing: **0**. Present-but-unlisted: **0**, excluding the expected self-referential metadata `MANIFEST.json` and `SNAPSHOT_ID`. No report-tree payload needed digest-only exclusion.

The nested audit performed 168 digest comparisons, including the 18-file parent closure, constitutive and homogeneous source bindings, both figure inputs/scripts/outputs, the MOOSE evidence manifest, source/operator bindings, raw run log/CSV records and constituent-only selection. Nested shipped-target mismatches: **0**. Nested shipped-target missing files: **0**. No byte-length declarations were present in these JSON digest surfaces. Three historical binary identities cannot be rehashed because the executable, application shared library and framework shared library are intentionally not shipped; `implementation-binding.json` says `rebuild_required=true`, and the supplement explicitly describes the external framework dependency. Those are unverified external provenance, not missing declared snapshot payloads. The preserved count of 945 historical files is a recorded preservation summary, not an independently verified inventory of this 134-file packet.

Commands for the independent scratch checks were exactly:

```bash
python3 /tmp/separate_r3_d_integrity.py
python3 /tmp/separate_r3_d_algebra.py
```

The first command used a pruned `os.walk` confined to the snapshot, SHA-256 on every top-level manifest entry, and a recursive traversal of the packaged JSON records resolving each declared scientific target within the snapshot. It did not follow recorded absolute run commands or read their live targets. Its output was:

```text
TOP: payloads=134, manifest=1708fe96a5e171840f77b4db5cd308efc985ffe10c852a818a0e1e08ff06da2c,
     mismatches=[], missing=[], unlisted=[]
NESTED: checked=168, mismatches_or_missing=[];
        unresolved external binary identities=3 (the ones identified above)
```

The second script was independently written in `/tmp`, using only NumPy and frozen JSON parameter/state data. It did not import, modify, or execute the project's checkers. Its numerical outputs are reported in D-02, D-03, D-04 and D-06. This is explicitly a scratch algebra reconstruction, not an unmodified replay of the packaged suite.

Rendered checks used the exact command `pdftotext -layout build/main.pdf /tmp/separate_r3_d_pdf.txt` from the snapshot root, followed by input-order TeX expansion/equation-row counting, AUX comparison, terminal PDF-tag extraction, and source-side citation-set comparison in read-only Python. Log scanning used `rg -n 'Warning|Overfull|Missing character|undefined' build/main.log` and returned no matches. A first attempt to invoke `python` failed because that command was absent; all actual checks used `python3`.

Isolation statement: all scientific reads were confined to the assigned frozen snapshot. The only other instruction file read was the expressly authorized reviewer-isolation protocol. No live manuscript/source path, external source, prior round, other reviewer report, review-directory listing, or other agent was consulted. No compiled PDE was run. No snapshot file was changed. Project writes were confined to this assigned report; scratch files were confined to `/tmp`.

Final integrity recheck after writing the substantive report reproduced the initial results: all 134 payloads and the manifest unchanged; mismatches **0**, missing **0**, unlisted **0**; all 168 resolvable nested digest comparisons still match. The same three unshipped binary provenance hashes remain unverified. No integrity defect affects this assessment.

ACCEPT
