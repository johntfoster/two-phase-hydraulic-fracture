# EG injection trace audit

The centered point source in the full 6-by-6 fracture fixture lies at a shared
vertex. The named `legacy_single_owner` trace selects the smallest containing
element identifier and places the entire enrichment load in that cell. The
same choice in the entropy detector conserves mass, while the discrete source
functional breaks reflection symmetry. The active default is now the
arithmetic containing-cell trace derived in `eq:active-eg-point-source`.

Four fresh same-library cases at t=0.04 are bound in
`validation/evidence/reference-model/injection-source-symmetry-diagnostic.json`.
The relative displacement reflection defects reach 0.9923 for water and
0.8989 for gas–water with the single-owner point source. With a symmetric
finite-size source, the displacement defects are below 4.9e-13 and total
cell-center pressure defects below 1.9e-12. The source supports differ;
these comparisons do not isolate the DG trace from source regularity and do
not prove propagation convergence.

The full-domain 16- and 32-cell failures also approach zero pore volume on
faces near the injection site. The current evidence does not establish that
the trace choice alone causes those failures. Finite-size-source mesh studies
are reported separately. The quarter-domain KGD source lies in one corner
element; the four-cell trace ambiguity does not explain its discrepancies.

## Arithmetic point-source trace

For a point shared by m active reference cells, the arithmetic trace
evaluate a discontinuous test as the mean of its m traces. Its mass residual
is `-Q sum_E omega_E v|E(X*)`, with nonnegative `omega_E` summing to one.
The same detector source is `omega_E Q / |E|`. Continuous tests retain their
original point value, and the sum of constant enrichment loads is exactly Q.
Equal incidence weights preserve reflection symmetry on the Cartesian patch
and are independent of element numbering.

Both Dirac kernels and the detector now use the same weights. Twenty 2D
source tests and four 3D tests pass on one/two MPI ranks, including independent
cell inventories and source-detector reconstruction. Renumbering defects
are below 7.2e-15 for the arithmetic trace and 9.6 in the preserved legacy
storage fixture. These are numerical storage tests, not fracture convergence.

The new same-point coupled comparison in `point-source-trace-correction.json`
holds all other input bytes and the library fixed. Arithmetic water and
gas–water fields have reflection defects below 3e-12, while the legacy
asymmetry persists. All four cases pass separate phase-mass ledgers.
`arithmetic-volume-point-source.json` verifies nonuniform density traces,
the AD density tangent and the discrete pressure-test source work. It reports
chemical source power separately and does not assert an exact backward-Euler
free-energy balance. The earlier high-rate no-flow storage challenge, where
the legacy fixture loses positive density, remains archived separately.

Longer corrected point-source studies are running; the short tests do not
show that all late-time face-admissibility limits are resolved. Full source
work, mesh/time convergence and final scientific acceptance remain open.
Equal incidence weights on general irregular patches specify the arithmetic
trace convention; they are not geometric solid-angle weights.
