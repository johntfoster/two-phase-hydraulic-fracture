# Disposition of simulated numerical-method review, round 2

All reports and snapshot4aa978e3cb3969330482aeb4a0daf4a59208a2a2a6d18d369145ff5ca963300e
remain unchanged. The intermediate round is not accepted; required notation
corrections are resolved in the next independent snapshot. No prior verdict
carries forward.

- EXP-R2-01: the pressure/resistance minimum-edge length is now h_{E,p},
  defined at first use. The shared face length h_e is the smaller adjoining
  pressure length. The reservoir penalty, Brinkman wave vectors and limiting
  scales use h_{E,p}. The entropy coefficient retains its separate directional
  extent h_E. The reservoir formula now unambiguously matches hmin() in code.
- EXP-R2-02: gamma_nu is explicitly the positive entropy diffusion penalty.
  Reported verification uses gamma_p=gamma_nu=4. The entropy spread floor
  N_min=1e-8 is stated as well.
- The full-field L1 norm, explicit isotropic permeability/viscosity definitions,
  local flux/projection definitions and archived-runtime loader corrections
  from the preceding round remain in place. No numerical or physical method
  changed in this round's notation corrections; no new PDE executions were
  required for them.

The canonical manuscript build passed and the corrected numerical pages were
rendered and inspected. Fresh independent review is required on the new bytes.
The t=8 gas run and newly migrated consolidation benchmark are ongoing work
outside this intermediate snapshot's acceptance scope.
