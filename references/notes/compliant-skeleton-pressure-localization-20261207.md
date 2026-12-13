# Qualified short water loading and pressure localization

The first two-step water history completes at0.1s and passes transfer, sampled
domain, mass, nodal-force, lifted mechanical-work and fluid-work checks. The raw
exact homogeneous-boundary check records a1.58e-28 displacement increment; the
explicit boundary-test lift accounts for its work without changing the gates.
Pressure distribution is nearly uniform: mean118127.68Pa, standard deviation
35.32Pa and source-weighted mean118253.50Pa. The independent pressure integration
agrees with the named mean-pressure postprocessor and passes affine moment checks.
Proof: `provenance/compliant-skeleton-short-water-qualified-20261207-r1.json`.

The next controlled case changes only physical matrix permeability from1e-14
to1e-18m2, retaining the same stiffness, grain compliance, fluids, mesh and loading.
Its data are in `cases/physical-compliant-skeleton-water-low-permeability-r1.json`
under `validation/reference_model/`. It has a fresh mechanical preparation and
requires its own equilibrium/domain and complete short-flow gates. Compare the
loaded pressure distribution before choosing a longer propagation history.
This comparison tests pressure localization; it does not establish its cause,
crack growth, resolved aperture or a physical-viscosity opening range by itself.
