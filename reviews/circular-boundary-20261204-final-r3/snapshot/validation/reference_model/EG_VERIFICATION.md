# Parent EG transport and intrinsic Brinkman extension

Pressure and gas saturation use continuous linear fields plus elementwise
constant enrichment. Displacement and intrinsic fluid velocity are continuous
quadratic fields. The parent centered physical phase-mass flux, pressure
penalty, full entropy SIPG form, cell/facet detector and next-step coefficient
freeze are pinned by `provenance/four-phase-eg-entropy-viscosity-20261203.json`.
The sole active finite solid law is unchanged.

The new numerical pressure scale uses the frozen intrinsic Brinkman principal
symbol in `sections/eg_discretization.tex`. It recovers the parent Darcy weight
at zero shear and stays finite at zero drag. Its accepted-state transport scale
uses the same physical relative-velocity response. This is a local numerical
scale, with no claimed uniform stability theorem or discrete maximum principle.
Artificial pressure and entropy flux work is distinct from physical heating.

The gas artificial mass flux appears in both total-fluid and gas rows. Their
difference preserves the water row. Physical point sources share one reference
element and rate in all rows containing that phase. The entropy detector
subtracts the same source's element mean; the physical source remains a point
load. Interface and vertex source ownership is deterministic and MPI consistent.

Run from the repository root after `moose_app/build.sh`:

```sh
python3 validation/reference_model/verify_brinkman_transport.py
python3 validation/reference_model/verify_brinkman_eg_mms.py
python3 validation/reference_model/verify_entropy_detector.py
python3 validation/reference_model/verify_point_mass_source.py
python3 validation/reference_model/verify_core_flood.py
python3 validation/reference_model/verify_eg_transport_jacobian.py
python3 validation/reference_model/fracture_injection.py --name fracture-eg-ev-water-smoke --gas 0 --end .2 --condense-solid-velocity
python3 validation/reference_model/fracture_injection.py --name fracture-eg-ev-gas-water-smoke --gas .1 --end .2 --condense-solid-velocity
python3 validation/reference_model/verify_fracture_transport.py
```

Numerical operator checks independently reconstruct the Fourier-rate Hessian,
tensor mobility and held-gradient saturation derivative in deformed, rotated,
pure Darcy, open and dilute states. Mixed manufactured solutions check pressure
and velocity convergence through both limiting operators. Their independent
mass and power ledgers include the numerical pressure penalty. Point-source
checks include an omitted-detector-source negative control and one/two MPI
ranks. The coupled Jacobian fixture uses strictly tensile initial strain to
avoid the constitutive split's switch at zero strain; damage is held fixed.

Core-flood error, breakthrough and mass/viscosity reconstruction are recorded
in `validation/evidence/reference-model/core-flood-eg-ev.json`. Raw saturation
ranges remain in [0,1] but exceed the initial/injected interval [0.1,0.9]. The
short fracture checks reconstruct actual finite-deformation masses independently
and include physical, pressure-penalty and entropy face fluxes in each phase's
element ledger. These smoke cases establish neither propagation convergence
nor agreement with Wilson–Landis figures.

The named Wilson–Landis shear comparison uses the same centered EG mass flux
with a separate pressure weight derived from its actual drag and apparent
viscosity coefficients. `verify_legacy_eg_transport.py` checks fourteen
operator cases, and `verify_eg_transport_jacobian.py --legacy` checks its coupled
Jacobian. `fracture_injection.py --matched --gas 0` admits this single-fluid
comparison. Matched mobile-gas transport remains disabled.

Longer gas loading and transport refinement remain open. The requested
eight-time-unit pure-water injection into an initial gas–water mixture stopped
at time 2.0053125 as the minimum raw gas saturation approached zero. Its accepted
202-step prefix passes independent global and elemental phase-mass audits;
`fracture-eg-ev-t8-prefix-audit.json` explicitly records the failed-run status.
This case does not establish depletion handling or a completed long-time run.
A separate gas–water co-injection case and a water-only case each completed
800 steps to time8. Their maximum global phase-mass defects are below4e-11
and element mass-rate defects below1.6e-9; see
`fracture-eg-ev-t8-coinjection-water-mass.json`. These cases retain gas through
co-injection and do not establish depletion handling. The n16,dt.005 water-only
refinement stopped at time2.9790625 after negative pore-volume Newton trials;
its accepted prefix is being audited separately. The corresponding gas–water
refinement remains live. All-figure comparisons and final review gates remain open.

Frozen review replays use `replay_frozen.py`: it verifies every manifest file,
preloads the archived app library despite the executable's embedded DT_RPATH,
and checks the actual dynamic-loader initialization path. The frozen payload
includes `share/moose/data`. Outputs and loader logs must remain outside the
immutable snapshot. `LD_LIBRARY_PATH` alone does not override this executable's
embedded app-library path.

The homogeneous compression-box driver also uses these parent EG/EV operators.
Condensed intrinsic and relative-flux configurations preserve both fixed phase
masses to 3.8e-15 and aggregate power to 1.35e-12; coupled Jacobian defects are
below 5.8e-8. This homogeneous test does not establish nonuniform relative-flux
validity for discontinuous fractions; production intrinsic velocity remains
continuous quadratic.

Fresh explicit-surface consolidation uses the centered phase mass flux and
reservoir pressure penalty, with global mass ledgers. Its new receipts are
`consolidation-eg-explicit-*` and labeled plot is
`build/reference-model/wilson-landis/figure-04-eg-explicit-labeled.pdf`.
Baseline plots and receipts are retained separately.
