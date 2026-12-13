# Compressible-water undrained moduli in merger metadata

The merger generator inherited the incompressible-water undrained moduli from
the KGD generator, then selected a finite water bulk modulus without updating
those derived values. The actual material input already contained the selected
water EOS. The correction changes reported metadata only. Regenerated inputs
for both compressibility conventions are byte-identical to the archived
inputs. Frozen running cohorts and old receipts remain unchanged.

Wilson and Landis, journal Section2.6, Eq.(2.53), gives

\[
\frac1N=\frac{(\alpha-\varphi_0)(1-\alpha)}K.
\]

At the intact reference state of the active single-solid specialization,
\(\alpha=B_0=1-K/K_s\) and \(\varphi_0=1-\phi_{s0}\). Thus the mineral
storage is \(1/N=(\phi_{s0}-K/K_s)/K_s\). Linearizing the accepted mineral
law (`eq:ct-mineral-pressure-residual`) gives

\[
\delta(J\phi_w)=B_0\operatorname{tr}\boldsymbol\varepsilon+\frac{\delta p}{N}.
\]

The journal's Eq.(2.65), \(\rho_f=\rho_{f0}+c_f p\), is the active fluid
EOS (`eq:ct-fluid-eos`) with \(c_f/\rho_{f0}=1/K_w\). With zero capillarity,
zero reference pressure and fixed water reference mass, its linearization gives

\[
0=B_0\operatorname{tr}\boldsymbol\varepsilon+\left(\frac1N+\frac{\varphi_0}{K_w}\right)\delta p.
\]

Combining this expression with the intact stress tangent gives

\[
K_u=K+\frac{B_0^2}{1/N+\varphi_0/K_w},\qquad \nu_u=\frac{3K_u-2G}{2(3K_u+G)},\qquad E_u=\frac{9K_uG}{3K_u+G},\qquad E'_u=\frac{E_u}{1-\nu_u^2}.
\]

These are derived reference-state moduli, not additional material inputs.
The metadata key `reference_storage` continues to mean mineral storage
\(1/N\); `fluid_reference_storage` and `total_reference_storage` identify
the added EOS contribution and their sum. The implementation's `water_bulk=0`
sentinel denotes the incompressible limit, whose fluid storage contribution
is zero.

For the merger calibration, \(G=0.375\), \(K=0.625\), \(B_0=0.45\),
\(\varphi_0=0.1\) and \(1/N=0.308\). The caption's inverse-stress
compressibility still has two explicitly recorded unit conventions; this
correction does not resolve that source ambiguity.

| Water convention | Fluid storage | Total storage | \(K_u\) | \(\nu_u\) | \(E'_u\) |
| --- | ---: | ---: | ---: | ---: | ---: |
| \(E'\) unit | 0.001364 | 0.309364 | 1.2795687281 | 0.3665070664 | 1.1839121799 |
| \(\sigma_0\) unit | 1.4087331425 | 1.7167331425 | 0.7429565973 | 0.2839753732 | 1.0474500065 |
| Incompressible control | 0 | 0.308 | 1.2824675325 | 0.3667820069 | 1.1844262295 |

The earlier compressible-water receipts reported the incompressible control's
moduli for both conventions. No generated merger residual or boundary
condition consumes these three derived moduli. KGD remains incompressible
and its existing metadata is correct.

`verify_merger_undrained_metadata.py` solves the finite scalar mineral/EOS
problem at fixed water mass for positive and negative volumetric strains
of magnitude1e-5. Six compiled HEX27 material probes reconstruct mean Cauchy
stress from the Piola components and compare its central tangent against
the expression above. Maximum relative bulk-modulus defect is1.71e-10;
maximum water-mass defect is9.72e-16. Independent scalar-energy properties
agree within5.10e-13. Actual process maps bind every probe to the frozen e1
application library.

The receipt `validation/evidence/reference-model/merger-fluid-storage-metadata-r1.json`
records the byte-identity checks, all probes and correction sidecars for22
historical merger receipts. Each sidecar identifies the original receipt
by hash and records its old and corrected values. This is an analytical and
material implementation check. It does not establish hydraulic propagation,
mesh/time convergence or published-figure agreement.
