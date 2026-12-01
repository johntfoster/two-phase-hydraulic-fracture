# Independent source and evidence review

Scientific snapshot b3b343d5c8e25e78698250294e490338a9ad44388bb7856c14d6a596b5be6bba. I rehashed the manifest and all 56 payloads and compared the manifest inventory with the frozen directory. No missing, extra, or changed payload was found. I also rehashed the separately pinned Wilson–Landis journal PDF and obtained its declared SHA-256, c09f70bfe707a969e22cabc0fbe376154824f3523e86d92400dc50d152580d6a.

I read Wilson–Landis journal pp. 275–276, equations (2.60)–(2.65), and the parent contexts for phase momentum and traction, relative mass flux and drag, and heating from interphase mechanical interaction. The candidate's viscous rate is the relative volume flux gradient plus the partial-volume-weighted skeleton gradient, the kinematic construction in Wilson–Landis. The added fraction-gradient force preserves the conjugate viscous power. The parent material measure, drag normalization, actual pressure gradient, and mass-insertion momentum are preserved. Defining the drag and viscous weights through the remaining and lost shear stiffness specifies a new constitutive relation, clearly identified as such in the candidate. I independently checked the simple-shear energy curvature, frame-indifference of the projected viscous rate, the channel integration constant, and the finite barotropic pressure tangent with SymPy. The verification section correctly confines the reported numerical results to the drag-only system.

## Required

- **SRC-01** — In snapshot sections/crack_flow.tex:202–216, the proposed incompressible specialization needs a constitutive limit. The manuscript's finite barotropic EOS gives a constant pressure whenever intrinsic density is spatially constant. Its incompressible Stokes limit with a nonzero pressure gradient requires taking the intrinsic fluid modulus to infinity at bounded pressure, retaining pressure as a constraint multiplier. State the limit explicitly. For the parallel-plate reduction also assume zero axial gravity, or include the axial gravity term in the driving gradient. The resulting cubic coefficient otherwise follows from the displayed channel balance and no-slip walls.

## Optional

- **SRC-02** — Briefly identify which ingredients are borrowed from the source. Wilson–Landis prescribe their own separate weight functions in equation (2.62) using the intact variable orientation, and the trace coefficient in the source's printed stress differs from the candidate's zero-bulk-viscosity deviatoric projection. The manuscript's existing wording already says that it follows the flux-gradient construction and states its own Newtonian choice, so the equation provenance is adequate.
- **SRC-03** — For the asymptotic Stokes reduction, stating that the one-fluid region is uniform in phase fraction in the limiting equations makes clear that the viscous divergence also loses its higher fraction derivatives. The active four-phase constitutive equations require positive phase fractions, so this is a formal limiting balance.

MINOR REVISION
