# Physical water: current scalar-last early history

The immutable history `physical-water-scalar-last-n24-early-snapshot-r1`
contains 31 saved states from nondimensional time 0.1 to 1.6, or 0.001 to
0.016 s. Its source is the current scalar-last continuation from the fully
audited native checkpoint. Both live MPI ranks were verified against the
current C3 library before and after capture. The snapshot is closed data;
the source solve remains live, and the snapshot is not a native restart.

These runs use physical mineral compliance, beta_s = 1/K_s with K_s = 30 GPa,
and physical water viscosity. The zero-compliance endpoint and published
viscosity correction remain the matched Wilson--Landis choices in the same
finite material.

The complete early history passes the independent sampled-domain, centered
EG phase-mass, raw mechanical-work and essential-boundary-work checks.
The minimum sampled pore fraction is 0.19999997087459964. Sampling covers
volume, facet and corner points; it is not a polynomial positivity proof.
The maximum local water-mass defect is 9.228827552131529e-15 against the
unchanged 3e-8 gate. Maximum relative mechanical-work defect is
5.501703304991733e-12 against 2e-6.

The separately assembled nodal damage ledger passes all 30 intervals with
maximum relative normal-cone equation defect 1.4999758200455264e-12 against
2e-6. No new upper-bound damage node occurs in this early history. Thus these
results do not verify the finite-step work at a first arrival at full damage.
The fluid-energy audit is a separate required check; its process and status
are recorded in the checkpoint.

## Older growing-history reader comparison

The original scalar mechanical auditor has completed all 200 intervals of
`physical-water-n24-growth-accepted-snapshot-r1`. Both readers retain exactly
the same physical failures at intervals 169, 176, 180 and 188, including the
same new-upper-node counts. Neither reader establishes physical acceptance
of that history.

`physical-water-growth-complete-mechanical-reader-comparison-r1.json` records
a failed numerical comparison: maximum normalized power difference
2.214881154022611e-10 exceeds its 1e-10 comparison gate. The largest
relative-work difference is at interval 192, where the scalar and batch
absolute weak defects are -1.9862566925449945e-17 and
-1.483189101355762e-17, respectively, on a 2.2713073804234318e-8 work scale.
The discrepancy is much smaller than the physical 2e-6 work gate, but the
separate reader-comparison gate remains failed. Preserve both raw histories
and the failed receipt. The earlier six short-history qualification receipts
retain their original scope.

## Remaining propagation checks

Continue the current scalar-last physical-water history through crack growth.
Repeat the complete conservation, nodal constraint, boundary and fluid-work
checks, retaining finite-step constraint work separately from physical heat.
Time refinement must use a consistent scalar-last native system. The older
scalar-first event-refinement inputs are diagnostic templates.

The refined physical-water solve remains a separate item-9 test. An early
coarse history cannot establish approximately eight elements across a measured
current opening, finer-grid agreement, an admissible physical opening range,
or a near-tip resolution limit. Capillary gas--water propagation follows the
single-water checks. Item 10 remains outstanding.
