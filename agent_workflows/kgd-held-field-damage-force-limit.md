# Damage-force limit on computed KGD fields

The held-field comparison checks whether finite constitutive corrections are
large on the actual computed crack fields. It supplements the fixed-state
reduction tests and the measured kinematics. It is not a second coupled solve
or a bound on propagation or pressure errors.

The finite reference damage row in `ADFractureWeakBalance` integrates
Y times the Q1 test plus Xi dotted with its reference gradient. For the
single-water, zero damaged-grain-compliance specialization, the material's
coefficients are reconstructed as follows. Write chi=g_m(1-d),
C0=(phi_s0-K/K_s)/K_s, r=bar J and Pvol=(p+h_s)r. The four local terms are

    degraded finite elastic derivative,
    -Pvol (K/K_s) chi_d log J,
    +Pvol^2 C0 chi_d/2,
    +phi_s0 r G_cs d/ell_s.

The reference microstress is
phi_s0 r G_cs ell_s F^-1 F^-T grad_X d. Its factor phi_s0 r is J phi_s;
no additional J multiplies this reference coefficient.
The limiting local terms use the infinitesimal spectral energy, p in place
of Pvol, tr(sym(F-I)) in place of log J, and r=1. The limiting microstress
is phi_s0 G_cs ell_s grad_X d. These formulas trace to
`eq:ct-native-wl-limit-damage`, `eq:ct-damage-force` and the implemented
`ADReferenceDamageEnergy` damage and microstress properties.

The script samples all7872 bulk cells at3-by-3 Gauss points at each endpoint.
It reconstructs the four local components and microstress and assembles both
Q1 weak vectors using the same saved fields. The finite local derivative is
also checked against centered differences of the independently relaxed
pressure potential at32 interior-damage samples per endpoint. The largest
normalized derivative discrepancy is5.34e-8. The finite difference step is
1e-4; its error is a derivative-control diagnostic, not a solver tolerance.

| Case | Volume | Local coefficient difference | Microstress difference | Q1 weak-vector difference |
| --- | ---: | ---: | ---: | ---: |
| Opening parameter0.01 |0.51002|0.0113551%|0.00206006%|0.0169043%|
| Opening parameter0.005 |0.51002|0.00567793%|0.00103009%|0.00845276%|
| Opening parameter0.01, later stage |2.51002|0.0195361%|0.00146157%|0.0278034%|

The local difference is the sum of the four component L2 difference norms
divided by the sum of the four limiting component norms. The microstress
uses its limiting L2 norm. The assembled weak-vector difference uses the
limiting full vector's Euclidean norm. All supported damage nodes are
included, including constrained or active reaction nodes. These metrics
are not inactive-set convergence norms or estimates of solution error.
The two earlier-stage cases follow the joint material limiting path, with
porosity, storage and aperture cutoff changing together.

The measured finite corrections are small on these sampled states and
approximately halve along the tested limiting path. They establish no
pressure-error bound: nonlinear sensitivity and active-set changes can
amplify residual perturbations. There is no newly identified coupling-sign
error in this reconstruction. The exact-history mesh comparison remains the
next discriminating check for the loaded-width hypothesis; later matched
stages and computational recovery of Wilson--Landis are still required.

Evidence:
`validation/evidence/reference-model/KGD-held-field-damage-force-limit-r1.json`.
This is an independent reconstruction of the displayed material formulas,
with a relaxed-potential derivative control; it is not a new direct probe of
the compiled material. No production code, physical parameter, nonlinear or
physical acceptance gate, canonical figure or manuscript was changed.
