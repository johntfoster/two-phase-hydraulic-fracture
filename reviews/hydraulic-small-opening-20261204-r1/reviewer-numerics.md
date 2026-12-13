# Simulated AI scoped scientific review — numerical verification and source fidelity

Snapshot: `2fbe81b895cdc29c3eac1a28715a9075131fcfd0ca03beb40d78b0e5a17a9b2a`.
Scope: the hydraulic scaling and six two-advance startup comparisons defined in
`snapshot/REVIEW_SCOPE.md`, including the excluded failed longer histories.
This review does not establish full-project, Foster, final scientific or journal
acceptance. All source locations below are relative to `snapshot/`.

## Integrity and independent calculations

I computed SHA256 of the manifest bytes and obtained the snapshot identifier
above, equal to `snapshot-id.txt` and the assigned identifier. I checked every
one of the 421 manifest payloads: zero missing files and zero hash mismatches.
I also checked all 379 entries in the provenance resolutions table against their
archived objects: zero missing objects or mismatches. Historical source bindings
were interpreted through that table, rather than against later bytes at a reused
logical path.

I read the immutable sources and reran their Python reconstructions against the
saved immutable Exodus fields, with new outputs confined to
`.agent-runtime/hydraulic-review-numerics-r1/independent-01/`. I did not launch
MOOSE, modify the snapshot, or overwrite a receipt. Checks included all six mass
and combined-work audits, all six successful admissibility audits, both explicit
failed-prefix admissibility audits, the six-case comparison, and the symbolic
and numerical viscosity/scaling checks. The mass/work values and paired field
differences reproduce the retained values exactly. I rendered and inspected
the retained three-panel comparison figure.

## Required changes

None within the assigned scientific increment.

## Findings supporting the verdict

**NUM-01 — Source viscosity and scaling are consistent.**
Locations: `sections/wl_hydraulic_scaling.tex:12–121`;
`moose_app/src/materials/ADFractureFluidBalance.C:223–278`;
`moose_app/src/materials/ADQ1ApparentViscosityStretch.C:61–100`;
`validation/reference_model/wilson_landis/verify_hydraulic_scaling.py:20–98`.
I checked the printed journal Appendix C, equation (C.2), against the implemented
branches. With opening `a=s-1` and cutoff opening `delta`, its transition cube
root reduces to `1+4*delta/(a*a+4*delta*delta)`. Substituting
`a=eta*c`, `delta=eta*delta_hat` gives the stated exact identity, including the
compressed and open branches and transition endpoints. The Q1 vertex geometry
estimate is used only for this named apparent-viscosity comparison; the
deformation and its constitutive evaluation remain Q2. The fixed intrinsic
viscosity, permeability order three, flux/source order four and time order
minus three balance storage, Darcy resistance and apparent-viscous resistance.
Energy order two gives power order five. The toughness group is unchanged.
The retained correction and positive fixed reference porosity are expressly
distinguished from the active intrinsic-flow and ideal source specializations.

**NUM-02 — The actual six cases implement the claimed family.**
Locations: `validation/reference_model/wilson_landis/circular_kgd.py:36–70,
111–158`; the six execution receipts identified in the provenance `cases`
array and their archived `flow.i` bindings;
`sections/two_phase_hydraulic_limit_checks.tex:7–19`.
Each execution exits zero and has initial output plus exactly two accepted
advances. Their physical final times are respectively
`0.00002, 0.00016, 0.00128, 0.01024, 0.08192, 20`; multiplication by `eta^3`
gives the same comparison endpoint `0.00002`. The actual bound input decks
contain the prescribed scaled toughness, injection, permeability and cutoff,
and fixed viscosity `7.745966692414835e-12`. The scaled variable factors are
`eta^-1` for displacement, fluid momentum, exterior amplitudes and pressure
gauge; `eta^-2` for damage; and `eta^-4` for the two pressure mass rows and
normal-flux multiplier. These are positive MOOSE equation row factors and
preserve the algebraic roots. No new factor is inserted for default `eta=1`.
Independent residual audits additionally prevent small physical sources from
passing solely because of an absolute solver tolerance.

**NUM-03 — Mass and work gates remain meaningful and reproduce.**
Locations: `validation/reference_model/wilson_landis/verify_circular_kgd_mass.py:30–89,
126–156`; `validation/reference_model/wilson_landis/verify_circular_kgd_work.py:25–139`;
`sections/two_phase_hydraulic_limit_checks.tex:21–49`.
The mass audit integrates finite fluid storage, reconstructs every continuous
row and P0 cell row, includes the centered shared face flux and pressure
penalty, and accounts for the quarter source and gauge. The physical mass-rate
defects are divided by `eta^4`, while inventory defects are divided by `eta`.
The combined work audit includes total inlet pressure, physical heating,
numerical pressure work, material directional work, pressure storage work and
modal exterior traction work. Its relative scale tracks physical order-five
powers. Signed backward-Euler remainders are retained separately; the result
is correctly described as an endpoint weak-work check.

The independently reproduced table entries are:

| eta | Maximum normalized P0 mass-rate defect | Maximum relative weak-work defect |
| --- | ---: | ---: |
| 1 | 7.371668936132761e-11 | 1.5534339765518099e-10 |
| 1/2 | 1.4540901623083524e-10 | 2.0607374442593436e-11 |
| 1/4 | 4.543939149574369e-10 | 6.608977398251183e-11 |
| 1/8 | 9.059263691064541e-10 | 1.8280716070921316e-10 |
| 1/16 | 1.1163468780669764e-9 | 4.231575838862352e-11 |
| 1/100 | 1.435984816185329e-8 | 3.829040995850327e-10 |

All satisfy the unchanged `3e-8` mass-row and `2e-6` work gates. The reported
maximum continuous-row defect `6.84e-9` and inventory defect `2.93e-13` also
agree with reconstruction.

**NUM-04 — Enrichment and figure values are included correctly.**
Locations: `validation/reference_model/wilson_landis/circular_kgd_fields.py:96–119`;
`validation/reference_model/wilson_landis/compare_hydraulic_scaling.py:26–58`;
`validation/reference_model/wilson_landis/plot_hydraulic_scaling.py:22–47`;
`sections/two_phase_hydraulic_limit_checks.tex:52–71`.
Total pressure is Q1 pressure plus the element P0 enrichment, evaluated at
each element's own corner trace. Displacement comparisons use increments from
each independently prepared initial state, divided by `eta`; flux uses saved
Q2 samples divided by `eta^4`. Recalculated adjacent differences are exactly
the recorded six-case comparison. The last two halving ratios are
`0.5082221219, 0.5079840664` for total pressure and
`0.5126474586, 0.5101588599` for relative flux. The plotted four halving pairs,
first-order guides and prose rounding are correct. The non-halving
`1/16` versus `1/100` comparison is not presented as another halving pair.

**NUM-05 — Failed evidence and default regression are preserved.**
Locations: `validation/reference_model/wilson_landis/circular_kgd_fields.py:35–66`;
`validation/reference_model/wilson_landis/verify_circular_kgd_admissibility.py:19–61`;
`sections/two_phase_hydraulic_limit_checks.tex:75–81`;
the provenance resolutions and preserved coordinate-shadow auditor.
The successful cases have positive sampled pore fractions in all three saved
states; the respective minima reproduce as approximately
`0.000900043, 0.000947159, 0.000972823, 0.000986222, 0.000993063, 0.000998884`.
These are sampling checks, not a global positivity certificate for quadratic
fields. Both longer eta-one runs preserve execution exit code one. Repeating
the explicit accepted-prefix diagnostics reproduces three and twelve accepted
advances and minimum pore fractions `-0.000304080924` and `-0.000330457420`.
The diagnostic commands fail, as they should. Neither history is qualified.

I also compared the default eta-one physical mass defects and all four power
arrays with the archived coordinate-shadow auditor's computed local ledgers:
they are identical. That historical auditor subsequently raises division by
zero during defective normalization; I did not interpret it as a passing
historical audit. The corrected reconstruction reproduces the retained default
eta-one replay. The same bound application library is used throughout; this
increment changes input scaling and audits, not the finite constitutive law.
The pending longer eta-hundredth run supplies no accepted evidence here.

## Optional notes

**NUM-O1 — Preserve the present scope qualifications in later reuse.**
Location: `sections/two_phase_hydraulic_limit_checks.tex:56–58,70–81`.
The observations support a short startup scaling comparison. Developed crack
profiles, propagation, spatial convergence, physical-opening resolution and
gas–water fracture require their separate evidence. The current text already
states these limits; no change is requested for this snapshot.

ACCEPT
