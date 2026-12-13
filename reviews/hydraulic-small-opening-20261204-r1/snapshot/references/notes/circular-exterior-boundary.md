# Circular mechanical exterior for benchmark boundary verification

The journal Wilson–Landis source uses a circular Dirichlet-to-Neumann (DtN)
boundary for Figures5–7; see Sections4.3–4.4, journal pages282–284. Our
current KGD cases use finite quarter squares with clamped outer displacement.
The prescribed-pressure crack family has also used stationary analytic
displacement data or clamping under opening control. Neither is the stated
source boundary for an evolving crack.

The publisher's preview of Carka, Mear and Landis (2011),
[DOI10.1016/j.cma.2010.10.016](https://doi.org/10.1016/j.cma.2010.10.016),
describes coupling an analytical exterior to an interior FE region. Its full
algorithm was not retrieved. The calculation below is an independent
derivation for an uncracked circular exterior enclosing the entire crack.
It is not a reconstruction of that paper's crack-tip map or of the source
authors' implementation.

The active finite-deformation constituent law remains the interior law.
Only the intact far field is linearized about its reference state, where the
manuscript's intact tangent has shear modulus \(G\) and bulk modulus \(K\).
For a drained exterior set \(\lambda=K-2G/3\). For a locally sealed
single-solid/single-water exterior, eliminating the pressure increment gives
\(\lambda=K_u-2G/3\), with \(K_u\) derived in
[the compressible-water tangent note](merger-undrained-metadata.md).
The circular calculation accepts either Lamé parameter explicitly. No exterior
state is selected as a source match here. An impermeable truncation surface
alone does not establish a pointwise sealed response throughout an exterior.

Consider an exterior \(r\ge R\) with no remote load and displacement tending
to zero. For even \(n\ge2\), quarter symmetry admits

\[
u_r=A(r/R)^s\cos(n\theta),\qquad u_\theta=B(r/R)^s\sin(n\theta).
\]

The strain amplitudes, after removing the factor \((r/R)^s/r\), are

\[
\varepsilon_{rr}=sA,\qquad\varepsilon_{\theta\theta}=A+nB,\qquad\varepsilon_{r\theta}=\tfrac12[(s-1)B-nA].
\]

Use \(\sigma=\lambda\operatorname{tr}(\varepsilon)I+2G\varepsilon\),
with zero out-of-plane strain. The radial and shear traction amplitudes are

\[
T_{rr}=2GsA+\lambda[(s+1)A+nB],\qquad T_{r\theta}=G[(s-1)B-nA].
\]

The decaying Navier solutions have powers \(s=1-n,-1-n\) and respective
amplitude columns

\[
\begin{pmatrix}(\lambda+G)n+2G\\(\lambda+G)n-2\lambda-4G\end{pmatrix},\qquad\begin{pmatrix}1\\1\end{pmatrix}.
\]

Eliminating their two coefficients at \(r=R\) gives a positive restoring
operator for boundary amplitudes \(b=(U,V)^T\):

\[
D_n=\frac GR\begin{pmatrix}(n+1)+(n-1)/\kappa&(n+1)-(n-1)/\kappa\\(n+1)-(n-1)/\kappa&(n+1)+(n-1)/\kappa\end{pmatrix},\qquad\kappa=\frac{\lambda+3G}{\lambda+G}.
\]

The exterior traction acting on the interior is \(-D_nb\) with the indicated
cosine/sine factors. The eigenvalues are \(2G(n+1)/R\) and
\(2G(n-1)/(\kappa R)\), both positive for admissible isotropic moduli.
The radial axisymmetric mode \(u_r=UR/r\) gives \(D_0=2G/R\).
Quarter symmetry excludes rigid translations and rotation. Those modes need
a separate treatment if the domain or loading loses this symmetry.

For quarter-circle mode norm \(L_n=\pi R/4\), the exterior energy is
\(E_n=L_n b^TD_nb/2\). The radial mode has norm \(L_0=\pi R/2\).
An implementation must retain the off-diagonal modal coupling and its
Jacobian. A possible conservative scalar formulation uses modal amplitudes
\(q\), boundary moments \(b_\Gamma=\int_\Gamma B^Tu\,ds\), and stationary
functional \(q^TD_nb_\Gamma-L_nq^TD_nq/2\). Stationarity in \(q\) gives
\(q=b_\Gamma/L_n\); eliminating it recovers positive exterior energy.
This functional is now stated in the active manuscript's
`sec:active-circular-exterior` and implemented by the shared exterior data,
paired displacement boundary objects and modal scalar kernel described in
`validation/reference_model/wilson_landis/CIRCULAR_BOUNDARY.md`.

`verify_circular_exterior.py` symbolically checks equilibrium of both decaying
and both growing radial basis solutions and the exact traction matrix.
Numerical integration of strain energy over the complete exterior agrees
with boundary work within7.58e-14 across72 mode/material/radius/amplitude
checks. Dropping modal cross-coupling produces at least4.97% work error and
is rejected. Another144 checks solve finite clamped annuli independently
from all four radial solutions. Their operators are symmetric, stiffer than
the infinite exterior, and converge to it with increasing outer radius.
For the drained n2 mode, relative operator errors fall from28.61% at radius
ratio2 to0.0211% at ratio64. These are circular annulus results; they do not
estimate error in the existing nonlinear square-domain crack trajectories.

Evidence is `validation/evidence/reference-model/circular-exterior-reference-r1.json`.
The analytical reference alone does not satisfy a coupled or source-figure
gate. The traced boundary residual/Jacobian now passes independent discrete
matrix, work, serial/two-rank and finite-material mechanical checks. Before
hydraulic adoption, resolve exterior pressure/prestress and remote loading,
verify circular no-normal-flow constraints and demonstrate convergence in
mode count and boundary radius with the same finite interior material.
Pressure, phase ledgers, entropy viscosity and damage irreversibility must
retain their existing definitions throughout that comparison.

## Mesh prerequisite

`circular_mesh.py` generates one conforming quarter disk from a Cartesian
inner square and a graded surrounding ring, with QUAD9 elements throughout.
The outer vertices and midside nodes lie on the selected circle. Between
those nodes the Q2 geometry approximates the circle; the boundary integrals
must account for this approximation and demonstrate geometric convergence.
Boundary groups are `symmetry_y`, `symmetry_x` and `outer`. There is no
separate fracture mesh or imported solid model.

`verify_circular_mesh.py` tests core subdivisions4,8,16 with twice as many
radial layers, inner square half-width4 and circle radius16. These meshes
have80,320,1280 elements. All shared edges have one common midside node,
every exterior edge belongs to exactly one named boundary, and all sampled
isoparametric Jacobians are positive. Relative quarter-circle area errors
are1.4873e-5,9.3826e-7,5.8779e-8. Maximum sampled radial errors between
outer nodes are0.003095,0.000394,0.000049, respectively.

The two smaller meshes also pass compiled constant-deformation four-phase
material probes with the frozen e1 library. MOOSE volumes match independent
Q2 geometric integration within1.47e-14 relative error. Maximum scalar-energy
property defect is1.51e-7, below the existing2e-6 material-probe tolerance.
The16-subdivision case is a geometry check only. All compiled cases record
actual library maps and complete input/output hashes in
`validation/evidence/reference-model/circular-mesh-material-r1.json`.
These tests establish mesh conformity and material-read compatibility;
neither the boundary operator nor a coupled fracture solve is implemented
by this mesh prerequisite.

## Implemented boundary gates

The corrected frozen cf1 library implements the conservative amplitude
formulation. Four independent compiled saddle-system comparisons have maximum
solution defect2.54e-14 and boundary-work defect1.89e-14. Full finite-difference
Jacobian defects are at most1.65e-8. A two-rank replay agrees with the serial
solution within1.78e-15 and has Jacobian defect1.47e-8.

Four pressure-controlled mechanical patches use the actual finite law, with
fixed pore pressure and damage, A/water and A/B/gas/water sharing aggregate
drained G/K. Independent finite stored energy, deformed volume, modal moments
and virtual work pass. Maximum relative work defect is9.48e-12. The normalized
affine displacement error falls from1.8181e-4 to2.3613e-5 with refinement.
These checks leave transport, growing fracture and source matching open.

The initial 48d candidate had an unsigned-sign defect in modal cross-coupling;
the nonzero-mode test failed and that candidate was retired before any figure
run selected it. Its source and outputs remain preserved. Current receipts
are `circular-boundary-discrete-r2.json`, `circular-finite-solid-r1.json` and
`circular-boundary-mpi2-r1.json`. Their meanings and reproduction commands are
recorded in `CIRCULAR_BOUNDARY.md`.
