# Published KGD parameters and starter-crack audit

Source: `references/pdfs/wilson-landis-2016-phase-field-modeling-hydraulic-fracture-journal.pdf`.
Rechecked the original journal PDF on 5 December 2026. Journal pages 282--284
(PDF pages 19--21) contain Section 4.4 and Figures 6--7. The extracted reading
copy is `.agent-runtime/wl-kgd-source-recheck-20261205.txt`; it is not authority
over the PDF, especially for radicals in captions.

## Confirmed comparison data

Section 4.4 specifies a plane-strain KGD crack in an infinite elastic medium,
constant injection of incompressible Newtonian fluid at the crack center,
an initial half-length of five regularization lengths, a circular exterior
Dirichlet-to-Neumann map and zero normal fluid flux on the finite-domain
boundary. Figure 6 compares the toughness and viscosity regimes and Darcy
weights `g_D(mu)=mu^4, mu^6, mu^8`. Figure 7 uses `mu^8` for both regimes.
The source's intact/damage field is `mu=1-d` in the input notation, so these
are `(1-d)^m`, not `d^m`.

Figure 6 records `h_e=ell_0/5`, Poisson ratio 0.25 and
`ell_0^2/kappa=10^12`. Thus the benchmark retains a finite small permeability;
the ideal impermeable-rock description does not authorize replacing that
printed numerical permeability by zero. Retain the existing rendered-caption
normalization correction and recorded toughness-group ambiguity. Do not
reinterpret a missing radical in `pdftotext` or refit viscosity to the plotted
curves.

## Current driver and required variants

`circular_kgd.py` previously inherited exponent 8 from `kgd.generate` and did
not expose the other two choices. It now accepts `--darcy-exponent 4|6|8`,
with default 8. The default input, preparation, mesh and parameters remain
unchanged. The `m4` in existing circular run names refers to four exterior
modes; it does not describe the Darcy exponent. Read structured metadata.

The mechanical preparation is independent of this Darcy choice and can be
reused after its existing mesh/material/library checks. A native coupled
restart must keep the exponent: its existing physics guard rejects a change
before launching the application. All variants use the same active finite
solid, named published-flow specialization and apparent-viscosity correction.
They do not verify the active intrinsic closure's physical-opening range.

## Starter geometry remains a comparison assumption

Section 4.1 explicitly describes a strip test with a line of fully damaged
elements. Section 4.3 imposes a crack along a selected length of elements.
Section 4.4 gives the KGD initial half-length but does not, in these passages,
specify a transverse starter-band width or establish that the strip's
one-element construction is reused unchanged. Therefore neither a fully
broken transverse cell nor a zero-width damaged-node line can be asserted to
be the uniquely published KGD initialization from these passages alone.

The current circular input uses a zero-width damaged line and equilibrated
finite-solid preparation. Preserve that record. A finite starter-band test
would be a controlled geometry/initialization sensitivity, not an established
source correction. Source matching also still requires the actual mesh,
exterior radius/modes, loading and aperture/profile definitions to be checked.

The current positive porosity and Biot regularization must stay explicit.
For porosity 0.001, B_0=0.01 and K=0.625, the limiting mineral storage is
`1/N=(B_0-porosity)*(1-B_0)/K=0.014256`. The Figure 6 caption does not supply
these two regularization values. Constitutive convergence at those fixed
values establishes the stated poroelastic limit, not numerical identity to
an unspecified ideal KGD parameter specialization. Quantitative sensitivity
or further source evidence is required; no curve agreement is inferred here.
