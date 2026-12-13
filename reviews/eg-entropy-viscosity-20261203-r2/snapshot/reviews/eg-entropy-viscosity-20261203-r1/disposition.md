# Disposition of simulated numerical-method review, round 1

Snapshot b97bdaa2a3fd5133dee485992da7680e71d51b51a192dc485d07b3757c4603b6
and all three reports remain immutable. Verdicts were one ACCEPT and two MINOR
REVISION; no combined acceptance is claimed and no vote carries forward.

- EX-01: the core driver now integrates the absolute error of the raw enriched
  linear field against the independent entropy solution, with explicit fan and
  shock breakpoints. The field L1 values are
  0.05376361773238493/0.030279542467287267/0.01701105883001433. The old
  cell-average difference remains separately named in the receipt. Updated
  manuscript, plot and matrix use the full field norm. Re-audited the existing
  numerical outputs; no PDE change or rerun was required for this correction.
- EX-02: stated the isotropic specialization of the physical permeability
  tensor, defined positive absolute and relative permeabilities, used
  mu_f^visc consistently, and qualified exact Darcy recovery accordingly.
- EX-03: defined the relative volume flux at first use and identified the
  quadrature-weighted element-mean projection explicitly.
- EX-04: the equation map now distinguishes the migrated intrinsic fracture
  deck from remaining intermediate fixtures and matched-flow transport.
- NUM-R1: DT_RPATH prevents LD_LIBRARY_PATH from selecting the archived app
  library. Added replay_frozen.py, which verifies the complete manifest,
  preloads the archived SONAME on the actual executable and verifies its
  LD_DEBUG initialization path. The next payload includes share/moose/data.
  A private vertex-source replay passed with the current archived library.
  LD_PRELOAD is not applied to the ldd shell script.
- D-N01: retained intermediate scope, local-scale qualification, raw-bound
  statements, and the absence of a uniform stability or maximum-principle claim.

The longer t=1 gas case has complete application output and passed the same
independent mass/face audit. Its execution wrapper terminated before writing a
receipt; recovered metadata preserves wrapper status143, unknown application
exit status, and the completed-log/final-time witnesses. This supplemental
case is explicit and does not replace the cleanly terminated twenty-step cases.
The detached t=8 run remains outside the next review scope.
