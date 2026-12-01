# Independent exposition, notation, and claims review

Simulated AI peer review of snapshot `b0fdc3c5d6fcadc3d55fee9f8a64f85adc4a5c8d7d35dbfa0c53f725cb892493`. I verified the SHA-256 digest of its manifest and all 61 listed files. All 18 parent-source hashes match provenance for revision `b0610a4f520de54bd164d345e6654a8b206ba376`. I followed the manuscript includes and independently compared the original live baseline and the candidate. All 66 numbered equation and align environments, 72 equation labels, and 13 citation commands match as multisets.

## Required revisions

- PE-01, `main.tex:19`. Attribute the balances and reversible restrictions to stationarity and the entropy inequality. Attribute irreversible crack evolution to adopting the admissible normal-cone and optional viscous closure. The current sentence reads as if the two principles themselves select this constitutive law. The distinction is correctly made in `sections/coupled_theory.tex:330` and should be consistent in the abstract.
- PE-02, `sections/coupled_theory.tex:215`, `sections/coupled_theory.tex:280`, and `sections/coupled_theory.tex:313`. Moving the action details leaves symbols at the main-text front of the paper that readers have to infer or find in an appendix. Identify the volume-constraint multiplier, body acceleration and interphase interaction force (with zero aggregate), the outward reference normal, and the reference and current microtractions beside the governing equations. The definitions require only prose and existing notation.

## Optional polish

- PE-03, `sections/verification.tex:28`. Explain briefly what is separable in the earlier drag-only example, or point the reader directly to its constitutive definition in the source materials. The candidate already gives a clear limit to what that implementation evidence verifies.

The main text now takes the reader from changing constituent volumes through stored energy to pressure, stress, and crack evolution before deriving the pressure tangent and discussing fluid resistance. Moving action, power collection, and reference residuals to appendices improves that progression. I checked phase-pressure conventions against the parent's `MC_phase_pressure_definitions` and `equivalent_pore_pressure_capillary_relation`, and the insertion offset and normalization against `MC_transfer_work_full_recovery` and `MC_transfer_work_reference_normalization`. The reference mass statements retain the distinction between phase-attached material mass and fluid mass pulled back to the solid mesh. The introduction and conclusions foreground the pressure term and crack-gradient stress without introducing an effective toughness law. The candidate distinguishes local logarithmic derivative checks, numerical results for the separable drag-only model, and the analytic channel-flow limit.

MINOR REVISION
