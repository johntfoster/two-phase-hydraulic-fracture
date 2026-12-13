# Cost control for the first KGD profile

The current fine mesh has 26,880 bulk cells and 108,809 nodes. Its uniform
Cartesian core extends to X=120 inside the quarter disk of radius 160.
The first profile target has half-length 25. A candidate core ending at X=40
retains the radius, height 4, local spacing, finite material, source, modal
exterior, quadrature and solver settings. Only the mesh file changes in the
mechanical preparation input. The Cartesian Q2 cells common to the two
meshes match exactly. Part of the outer mesh becomes coarser and requires
its own solution comparison.

| Core spacing | Existing bulk cells | Candidate bulk cells | Existing nodes | Candidate nodes |
| --- | ---: | ---: | ---: | ---: |
| 0.5 | 7,872 | 2,752 | 32,033 | 11,233 |
| 0.2 | 26,880 | 9,280 | 108,809 | 37,609 |

The estimated loading degree-of-freedom ratios are 0.351 and 0.346.
These counts do not measure a runtime speedup. Both meshes pass positive
sampled Jacobian, boundary coverage, conforming midside and circle-geometry
checks. Both inputs pass MOOSE parameter checks with the original f79
library. Inputs and evidence are
`validation/evidence/reference-model/KGD-target25-core40-h0p5-geometry-plan-r1-input.json`,
the corresponding h0p2 record, and
`KGD-target25-core40-MOOSE-input-check-r1.json` in that directory.

The published horizontal profile extent remains X=0 through 100.
`quad9_reference_lookup.py` retains the original Cartesian lookup and uses
Bernstein control bounds plus the qualified conditioned inverse in curved
cells. Its trace selector preserves one cell's pressure enrichment at a
facet; it never averages the two values. Curved-region ties use the highest
cell-center y, then x. The Cartesian region keeps its existing right/above
and final-boundary conventions.

`quad9-extended-reference-lookup-controls-r1.json` verifies generated candidate
geometry over the full extent, curved inverses, an extremum outside the nodal
bounding box, selected unaveraged cell traces and rejected outside queries.
On the accepted long-core fields, forcing the general lookup beyond X=40
changes normalized displacement traces by at most 2.11e-17.
`extract_extended_circular_kgd_profiles.py` keeps the original field arithmetic
and target-state selection while extending sampling through curved cells.
`extended-profile-reader-compatibility-r1.json` reproduces the original
qualified profile and endpoint records exactly. Original figures and records
remain unchanged.

Before using this candidate in verification:

1. Solve its own same-library mechanical preparation and pass the original
   equilibrium and domain checks. Do not transfer a longer-core solution.
2. Construct loading with the qualified prescribed-seed initialization and
   verify every retained initial field against that preparation.
3. Reproduce the comparison history's accepted times and source settings.
   Pass all six original physical checks before comparing fields.
4. At the same spacing, compare startup and a growth stage with the existing
   longer-core results. Integrate on a declared common Cartesian region and
   retain each run's actual mesh metadata. Record the changed outer mesh.
5. Measure solver cost on the qualified histories before any promotion.
   Use the extended reader to retain the full published profile extent.

The candidate is prepared for target 25 only. Targets 50 and 75 and the complete
verification goal remain active. Existing producers retain their original
inputs and ownership. These benchmark inputs keep explicit beta_s=0 and
the published apparent-viscosity correction. The physical-compliance,
physical-viscosity opening study remains its separate completion gate.

`materialize_core_extent_preparations.py` gives the two mechanical runs their
own identities while retaining the MOOSE-checked input bytes. The detached
owner `KGD-core40-own-preparations-r2` waits for the existing smaller-opening
control and actual release of CPU5. It then runs each preparation with
`run_kgd_spatial_preparation_r2.py`, followed by the unchanged
`verify_circular_preparation_equilibrium.py` and
`verify_circular_preparation_admissibility.py` checks. Its completion verifies
the preparations only. Loading, outer-mesh comparisons and measured cost
remain required before promotion.

The successor `KGD-core40-matched-loading-r2` waits for those audited
preparations and actual release of CPU5. For each spacing it constructs a
loading input with `prepare_kgd_extent_loading_r2.py`, retaining the completed
same-spacing startup recipe and using its own prepared fields and modal
amplitudes. The input metadata records the actual shorter core. The original
loading controls, initial-transfer checker and six-check constraint-accounted
audit then run without changed physical tolerances. The loading runner is
`run_kgd_spatial_loading_r2.py`. A failed predecessor,
loading solve or audit stops this owner for inspection.

`compare_kgd_common_region.py` integrates over the actual common rectangle
X=0 through 40, Y=0 through 4. Its explicit same-spacing extent control
requires independently prepared states, identical complete saved time
histories and matching physical equation sections. It retains the two actual
core widths. Other mesh comparisons can still select matched saved times.
No fields are interpolated between meshes.

`KGD-core40-comparison-and-loading-tools-r1.json` qualifies the same-field
zero difference, polynomial quadrature, rejected invalid regions and the
byte-identical loading deck when the same preparation is supplied. Its
authoritative recipe control is revision 2; revision 1 preceded the added
same-spacing guard and direct source-field binding. These are input and
reader checks. The queued startup comparisons will measure the outer-mesh
effect at the first increment; a subsequent growth-stage comparison and
measured cost remain necessary before promotion.

Revision 2 measures element and node counts directly from each QUAD9 mesh
and checks the declared core edges. The earlier plans inherited a
`bulk_cells` value of 7872 even when the mesh differed. Their geometry
records contain the correct counts. The two candidate meshes have 2752
and 9280 bulk elements; the original fine baseline has 26880.
`kgd_actual_mesh_metadata.py` supplies measured counts to the preparation
run record and the loading input. It also checks the prepared Exodus sizes
before loading. The loading runner writes an input-control record with
the measured metadata for progress monitoring.

`KGD-core40-actual-mesh-metadata-controls-r1.json` checks all four meshes,
rejects inconsistent core extents and verifies a byte-identical loading
deck with corrected metadata. No physical input, equation or tolerance
changes. The two revision-1 controllers were verified idle, archived and
retired before these replacements started. No MOOSE solve was interrupted.
Original plans, decks and historical metadata remain preserved.
