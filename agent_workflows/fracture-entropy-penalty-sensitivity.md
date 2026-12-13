# Fracture entropy-penalty sensitivity

The user's 7 December steering fixes the phase-pressure face penalty at 4.
The saturation entropy-diffusion face penalties are 4, 100 and 1000. Use the
same entropy penalty on the gas and total-fluid rows, including their
enrichment tests. Keep the one enriched gas saturation and its water
complement, both phase detectors, shared accepted-state viscosity and each
phase's own density weight.

The reproducible unconstrained unit-density core comparison is
`validation/evidence/reference-model/lee-wheeler-core-flood-finite-penalties-r1.json`.
At 16 cells and time 0.5, the maximum raw saturation jumps are 0.022453764,
0.001056119 and 0.000114290, respectively. Every case has the same maximum
startup jump, 0.090523995, when the frozen entropy viscosity is zero. Raising
its penalty cannot change a zero diffusion operator. The constrained core
uses pressure/entropy penalties 4/4; its separate conservative trace
constraint produces exact zero jumps.

The fracture sensitivity input adapter is
`validation/reference_model/fracture_entropy_penalty_input.py`. For a freshly
generated unconstrained gas--water fracture deck, use:

```sh
python3 validation/reference_model/fracture_entropy_penalty_input.py fresh-flow.i --entropy-penalty 100 --output fresh-flow-entropy100.i
```

The adapter requires all four entropy face tests and all three physical
phase-pressure face rows. It checks the paired density weights and common
viscosity before changing only the four entropy coefficients. It rejects
unequal paired penalties, missing enrichment tests, gas-only viscosity and
changed pressure penalties. Its input controls and the original core record
bindings are checked in
`validation/evidence/reference-model/fracture-entropy-penalty-input-controls-r1.json`.
Those prepared decks are wiring fixtures with inherited output paths; they
are not separate simulation inputs ready for launch.

Before solving a sensitivity case, assign fresh run/output paths and retain
the baseline equilibrium, physical parameters, loading, mesh, time steps,
solver and tolerances. Bind the actual input and executable. The existing
`audit_both_phase_compliant_mass.py` and
`_both_phase_fluid_work_assembly.py` independently reconstruct entropy face
penalties of 4. Their input-aware adapter is
`validation/reference_model/audit_penalty_aware_fracture.py`. It checks the
solved input hash and all four paired face coefficients, then replaces only
the entropy coefficient in a fresh generated reader. It preserves the old
readers and their qualified receipts. The physical pressure coefficient
remains 4. At the original penalty 4, all 19 mass and 89 fluid-work numbers
agree exactly with the qualified four-step unequal-density fracture records.
Fixed-state controls at 4, 100 and 1000 check phase fluxes, work, conservative
facet reversal, phase exchange, equal-density cancellation, zero viscosity
and constant saturation. Their receipt is
`validation/evidence/reference-model/fracture-input-penalty-readers-qualified-r1.json`.
These controls qualify the reader adaptation; PDE verification at 100 and
1000 requires new solves. Audit both cell masses, their
pressure-row sum, fluid work, detector reconstruction, admissibility and
complete mechanical work. Report convergence, iteration counts, time cuts,
raw jumps and phase-flux changes at matched states.

For a matched sensitivity, use
`validation/reference_model/prepared_fracture_entropy_penalty.py` with the
qualified frozen generator source and its manifest. It reuses the baseline
preparation and requires exact loading-input equality apart from the four
entropy coefficients before launching the application. Record the original
generator, baseline receipt, actual executable and new entry point. The
penalty-100 four-step control is
`both-phase-ev-gas-water-n24-entropy100-r1`; its separate audit pipeline
retains the baseline transfer, domain, nodal, constrained mechanical-work
and fluid-constraint-work gates, with input-aware mass and fluid-work readers.

No fracture mass/work or convergence result for 100 or 1000 is established
by the core comparison or the input controls. The existing physical-water
opening studies have constant saturation and supply no test of this
entropy-penalty sensitivity. Their production inputs remain unchanged.
