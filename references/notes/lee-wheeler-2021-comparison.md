# Lee & Wheeler (2021), Comput. Geosci. 25:731–755 — comparison assessment

Source: `references/pdfs/lee-wheeler-2021-two-phase-fracture-compgeo.pdf`
(bib key in `references.bib`, DOI 10.1007/s10596-020-09975-0). Ingested
2026-12-15 into `.agent-runtime/research/`.

## Model (Sections 3–4)
- Small-strain Biot, AT2-type phase field with volumetric tension/compression
  split (Eqs. 9–12), irreversibility by primal–dual active set (semismooth
  Newton), fixed-stress coupling, IMPES flow, EG pressure and saturation.
- Two-phase flow only inside the crack; reservoir single-phase slightly
  compressible liquid. Crack/reservoir switched by indicator ramp of width
  2D_ε, D_ε = 0.1 (Eq. 27–28). Crack permeability w²/12 (Eq. 30).
- Slit relative permeabilities k_res = ½(1−s)²(2+s), k_inj = s³ + 3s(1−s²)/2
  (Eq. 24) and Babchin–Faybishenko capillary pressure (Eq. 25) — the same
  relative permeabilities as our layered slit flow.

## Examples and data (Section 5.1.1, p. 747–748)
Domain (0,4 m)², initial crack half-length l0 = 0.2 m centred at (2,2),
h_min = 0.0056 m, ε = 2h_min, κ = 1e−10 h_min, δt = 0.01, α = 1,
"q_F = 10 m³/s", M = 1e8 Pa, c_F = 1e−8 /Pa, viscosities 1e−3 Pa s (both),
K_R = 1 d, ρ = 1 kg/m³, G_c = 10 N/m, E = 1e8 Pa, ν = 0.2, clamped boundary.
- Ex. 1 (Figs. 7–15): HF with 0, 1 or 2 orthogonal natural fractures
  (pre-set φ = 0 bands); max-pressure history Fig. 14 (peak 7.2–7.5e4 Pa at
  n ≈ 13–15, drop at joining, rebuild, branching from NF tips).
- Ex. 2 (Figs. 16–23): inclined NFs; Fig. 23 pressure histories.
- Ex. 3–4 (Figs. 24–29): 25 NFs, l0 = 4 m in 40 m box, flowback.
- Ex. 5 (Figs. 30–31): production on the frozen permeability; not relevant.

## Consistency checks (LEFM, plane strain, E' = E/(1−ν²) = 1.04e8 Pa)
- K_Ic = √(E'G_c) = 3.23e4 Pa√m; breakdown p = K_Ic/√(π l0) = 4.1e4 Pa.
  Reported peak 7.2–7.5e4 Pa is 1.8× LEFM; the AT2 effective-toughness
  factor 1+h/(2ε) = 1.25 explains only ~12% in pressure.
- Opening at that pressure: w = 4 p l0/E' ≈ 5e−4 m. Reported widths
  (Fig. 21) are 2–5e−6 m, ~100× smaller.
- Injection rate "10 m³/s" in 2D over 1.2 s is ~10⁶ crack volumes; units
  of the source are not recoverable from the text.
Conclusion: pressures, widths and rate cannot all be reproduced from the
stated data; only trends (peak → drop on joining → rebuild → branching,
and the ordering of cases) are usable.
