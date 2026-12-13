# Figure 5 pressure and length normalization

Source: the preserved final-journal Wilson–Landis paper,
`references/pdfs/wilson-landis-2016-phase-field-modeling-hydraulic-fracture-journal.pdf`,
PDF page19, printed page282, Section4.3 and Eq.(4.10). The original rendered
page was inspected on7 December2026; the source check is local, with no new
reference download.

The source defines sigma_0=sqrt(E' G_c/ell_0) and
p_c/sigma_0=sqrt(ell_0/(pi a)), where E'=E/(1-nu^2) and a is the initial
center crack's half-length. Thus the dimensional critical pressure is
sqrt(E' G_c/(pi a)). Use E', not E, in the stress normalization. The Figure5
caption separately gives sqrt(G_c/(E ell_0))=0.001, nu=0.25 and local element
size h_e=ell_0/5. These are compatible definitions with different purposes.

The source raises uniform pressure over the entire mesh. It represents the
infinite exterior with a circular Dirichlet-to-Neumann map. Its Figure5
caption does not specify an intact Biot coefficient or initial porosity;
impermeability alone does not determine those quantities. Preserve the
explicit values used by each finite-material comparison.

The current circular fixture uses G=0.375, K=0.625, hence E=0.9375,
nu=0.25 and E'=1. Its ell_s=2 corresponds to ell_0=1. At opening scale0.01,
the reference-volume mixture toughness G_c=9.375e-11 gives
sigma_0=9.6824583655e-6 and, for a=5, p_c=2.4430125595e-6.
The caption's strain scale0.001 is multiplied by the fixture's opening
scale, giving0.00001 in this controlled small-opening calculation.
Use the mixture reference toughness, not the mineral-specific toughness
divided by the reference solid fraction, in this comparison.

The current a=5, h=0.5, radius30, four-mode calculation is a coarse
mechanical continuation. The retained published markers begin near a=10;
there is no digitized source marker at a=5. A sampled pressure reversal
with damage growth is a numerical onset diagnostic. Full Figure5 recovery
still requires the remaining crack lengths, matched load, mesh, quadrature
and exterior checks. No fluid transport is solved in this fixture, so its
control displacement is not injected volume.
