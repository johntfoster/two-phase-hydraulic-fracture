# Separate-solid fracture revision

The manuscript retains two separate solid phases A and B, separate fracture toughnesses G_cA and G_cB, one shared solid motion and one damage field. Gas and water remain separate compressible fluid phases. The composition-dependent common-solid alternative has been removed from current manuscript claims.

All 119 applicable constitutive checks pass (82 constituent and 37 shared). Existing Model I numerical operators and raw results are unchanged. The PDF builds cleanly with 16 pages. Verification is limited to local constitutive checks, the homogeneous reference, and recorded one-dimensional compiled operators; no new compiled PDE simulations or physical calibration are claimed for this revision.

Three independent simulated AI reviewers accepted snapshot 1708fe96a5e171840f77b4db5cd308efc985ffe10c852a818a0e1e08ff06da2c. Three subsequent engineering/prose/narrative passes made no changes; all 134 payload hashes still match. The shared no-change rule preserves acceptance of this exact artifact without another identical round.

The source archive contains the manuscript, exact controlling parent TeX, implementation, inputs, recorded results, requirements, licenses and its payload manifest. Historical Model II sources/results remain clearly identified as archival, not current paper claims.

Review discovered two reporting issues, now corrected: the integrated energy-identity defect is an endpoint statistic, and the constitutive example has zero density–strain coupling, not zero volumetric stiffness. Numerical values and equations are unchanged by those corrections.
