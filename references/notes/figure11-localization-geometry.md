# Figure11 prescribed-localization geometry

The current finite-reservoir EG counterparts retain an unresolved difference
from the published orientation results at opening0.01024. The existing
printed-stress periodic Q2/Q1 reference gives approximately-27.63% for26.57°
and+10.83% for45° relative to its aligned case. Published markers are-13.38%
and+0.845%. Removing reservoir ends changes the oblique reference flows by
less than0.9%, so that comparison alone does not explain the remaining gap.
The production discretization remains EG; the Q2/Q1 calculation is independent
diagnostic evidence, not an application alternative.

Wilson–Landis Section4.1 imposes a fully damaged line of elements. AppendixB
(journal287–288, PDF24–25) describes element-level localization, Q1 displacement,
Q2 flux and the empirical average/maximum Jacobian correction. Its Figure11
repeats the Figure3 strip calculation for two rotated meshes. These sections
do not specify the nodal opening values at a crack passing through vertices.
The preserved preprint insets are665×383 raster images; they do not supply
those nodal displacements or an authoritative mesh file. These source limits
prevent identifying one prescribed geometry as the authors' actual setup.

The new controlled study compares two discrete opening/damage patterns at the
same angle, nominal mesh spacing, domain settings and total opening volume.
The existing pattern places the crack between node levels, assigning opposite
half-openings to nodes on opposite sides. The second places a node line at the
crack and assigns zero opening there, with symmetric opposite half-openings
away from it. Every element touching that line belongs to the fully damaged
band. This changes both opening localization and prescribed damage support;
it does not isolate a rigid translation of a fixed damage field.
The mesh is selected by cell centers within a nominal half-width4, so shifting
its node levels also changes the discrete outer truncation. For example, the
aligned reference extent is7.75 versus8.0. Bounds for all six meshes are
recorded in `orientation-localization-domain-audit.json`. Flow changes therefore
combine localization, damage support and discrete boundary placement; they
cannot be attributed to the nodal opening prescription alone.

| Angle | Existing fully damaged band | Node-centered fully damaged band |
| --- | --- | --- |
|0°|[-0.125,0.125]|[-0.25,0.25]|
|26.57°|[-0.2795085,0.2795085]|[-0.3354102,0.3354102]|
|45°|[-0.2651650,0.2651650]|[-0.3535534,0.3535534]|

Each Q1 nodal opening is embedded exactly in Q2 displacement. The divergence
theorem gives opening volume per reference channel length equal to0.01024
for both patterns; direct mesh integration agrees within3.30e-17, including
when the integral is restricted to the fully damaged band. All six earlier
default input and mesh files remain byte-identical. See
`orientation-localization-volume-verification.json` and
`orientation-node-localization-staging.json`.

Fresh paired MOOSE solves use the same frozen wide-storage library,
`ADReferenceDamageEnergy`, centered EG pressure, Q2 flux/displacement, printed
one-third benchmark stress, the unchanged0.7/0.3 corner estimator, and the
same cutoff1.0001. They require actual loader bindings, complete cell/work
audits and opening volume reconstructed from the saved Q2 fields. The aligned
pair supplies a Poiseuille control. Results at one aperture do not reproduce
the full Figure11 sweep, identify the source geometry, or verify the active
intrinsic shear closure. The source's200ℓ0 strip specification and the
recorded finite-domain width/length also remain separate matching questions.

The first aligned solve completed, but the v1 controller used an underscore
instead of a hyphen in its loader-monitor output path. Its result is preserved
as unbound execution evidence. A corrected v2 frozen controller repeats all
six cases under distinct names. The original source snapshot and result are
not rewritten. The monitoring failure and replacement are recorded in
`provenance/revision-20261203/orientation-localization-v1-loader-monitor-failure.json`.

The v2 aligned pair now completes with actual library bindings and full
cell/work and saved-opening-volume audits. The between-node flow reproduces
the earlier frozen-law result exactly. Its conductance relative to the ideal
Poiseuille value is1.000043514; the node-centered value is1.003125365,
a0.30817% relative change between patterns. Both retain the nominal opening
in the fully damaged band. The small conductance change remains part of
this finite-domain prescribed-geometry comparison; it is not assigned to
one cause or removed by retuning a viscosity constant.

All six v2 cases now pass actual-loader, complete cell/work and saved-Q2
opening-volume audits. The labeled comparison is
`figure-11-localization-comparison-labeled.pdf`. Relative to each pattern's
aligned flow, the results are:

| Angle | Between-node change | Node-centered change | Published marker |
| --- | --- | --- | --- |
|26.57°|-27.276%|-25.459%|-13.380%|
|45°|+11.376%|-26.547%|+0.845%|

Maximum cell-rate defect is9.33e-20 and maximum relative work defect
is7.92e-13. The node-centered pattern reverses the45° trend while retaining
the same total opening volume. Neither pattern recovers both published
markers. These results demonstrate sensitivity to the combined prescribed
geometry changes; they do not identify the authors' geometry, isolate node
placement, or attribute the difference to the finite solid law. The two-panel
plot and updated44-page dossier cover were visually inspected. Previous
dossiers, including the first cover with insufficient footer spacing, remain
archived. The final cover displays its complete limitations paragraph.

A separate full-range finite-strip counterpart is staged in
`orientation-fullrange-v1-staging.json`:26 aperture values from2e-5
through671.08864 in sourceℓ0 units, each at0°,26.57° and45°.
It uses the recorded between-node pattern, printed benchmark stress,
unchanged finite law and the same frozen application library. The serial
controller passed the six-case localization prerequisite and began the first
full-range solve. It requires actual
loader bindings, zero exit, the scalar-regressed batched cell/work audit and
the saved-Q2 opening-volume check for every case. It stops on the first
failed gate and preserves the prefix. Covering the source aperture range
will not establish equivalence of the source mesh, outer domain or crack
prescription. The active intrinsic shear closure retains separate evidence.
