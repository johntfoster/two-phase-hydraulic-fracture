# Independent derivation review

I verified the manifest digest 79ac9ac19a76c0dfd3a3a96b14d86c8c5d19f682cf566d7c03ca9a83158fcf71
and rehashed all 57 listed payloads. There were no mismatches or missing
files. I checked the source repository revision
9e469c871ccf833287771e447b90761cc5c5ab03 and verified the Biot manuscript
section digest 95d84b7a27bc9d151f384e059dd4dd52a4bedb467b42b106165ba5f38d922bce.

## Required findings

None.

## Checked derivation

- BD-D01. The constitutive density derivative at fixed common deformation,
  phase field, and reference gradient in coupled_theory.tex:141 and :634
  varies both the distension ratio and intrinsic mineral volume. The
  scalar-distension identity at :311 follows from the common deformation
  dependence at fixed intrinsic density. This respects the separate
  volumetric kinematics and scalar trace condition in frozen parent
  multicomponent_solids.tex:223 and :5910. The phase-specific pressure
  residual at :638 has the pressure and crack-energy shift with the same
  sign. Its increasing branch and grain-stiffness bounds agree with the
  source elastic branch.
- BD-D02. The phase-volume-weighted stress and the pressure tangent agree
  with differentiation of the same energy. At fixed reference phase-field
  gradient, the variation of the spatial gradient gives the negative
  tensor product in the stress. Implicit differentiation of the pressure
  equation then gives the positive gradient contribution in the
  specific-volume tangent at :855. At fixed reference solid masses, the
  pressure transform at :872 gives the negative referential pore volume
  upon pressure differentiation. Its mixed derivative gives the stated
  spatial stress tangent with the appropriate volume factors. This is
  consistent with the parent conjugacy at multicomponent_solids.tex:4608
  and the Biot source's deformation and pressure derivatives at
  finite_deformation_biot.tex:96 and :194.
- BD-D03. The harmonic combination giving the drained modulus at
  coupled_theory.tex:895 converts a reference mineral volume coefficient
  to the source's reference mixture volume coefficient. In the intact,
  nonreacting solid-water limit, rescaling the residual reproduces
  finite_deformation_biot.tex:643. The tangent then agrees with that
  manuscript's finite Biot coefficient at :720 and zero-pressure value
  at :759. The separate capillary pressure accounting and reaction mass
  conventions are preserved in the full four-phase system.
- BD-D04. I reran the frozen check_matched_biot.py successfully. Its
  finite differences exercise the new coupled energy in both phases,
  including a nonuniform phase field and a pressure increment at fixed
  deformation and solid masses. I independently verified the scalar
  pressure residual, volumetric and gradient tangent factors, and source
  normalization with symbolic differentiation. The older compiled and
  spatial results are correctly attributed to the separable energy in
  verification.tex:33.

## Optional observations

- BD-O01. A short bridge to the source's double-prime stress convention
  could make the fixed-pressure comparison faster to read. The
  pressure-weighted stress correction is the right-hand side of
  ct-tensor-pressure-path multiplied by equivalent pore pressure. The
  existing transform and pressure tangent already give the necessary
  constitutive content.

ACCEPT
