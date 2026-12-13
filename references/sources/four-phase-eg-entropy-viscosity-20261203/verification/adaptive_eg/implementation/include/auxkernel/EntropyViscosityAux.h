// EntropyViscosityAux.h
// Four-phase manuscript, Section 8: eq:char_speed, eq:entropy_residual,
// eq:nu_ent, eq:nu_lin and eq:nu_h.
//   nu_h = min(lambda_lin h |a|, lambda_ent h^2 R_E / N)
//   a = (dQ/dS_hat)/(J_s phi), Q = W/rho_f
// The default speed comes from the production AD mobility graph, including the
// selected reaction law. residual_type=gas_balance uses the consistent trapped-
// gas residual. Evaluate on INITIAL/TIMESTEP_END; the resulting Real viscosity
// is lagged and frozen during Newton. wave_speed='' is an explicit legacy mode.
#pragma once

#include "AuxKernel.h"
#include "Function.h"
#include "EGFluxJumpIndicator.h"

class EntropyViscosityAux : public AuxKernel
{
public:
  static InputParameters validParams();
  EntropyViscosityAux(const InputParameters & parameters);

protected:
  virtual Real computeValue() override;

  // Saturation and its time/space derivatives (previous converged step).
  const VariableValue & _S;
  const VariableValue & _S_dot;
  const VariableGradient & _grad_S;

  /// P0 saturation enrichment; must match the S_hat the flux material used.
  const VariableValue * _S_enr;
  const VariableValue * _S_enr_dot;
  /// Porosity for the residual and for the explicit legacy speed approximation.
  const VariableValue * _phi;
  /// Liquid mass source c_f^+, for the reaction term of the entropy residual.
  const ADMaterialProperty<Real> * _cf_plus;

  // Liquid mass flux W and intrinsic density rho_f (AD material props).
  const ADMaterialProperty<RealVectorValue> & _W;
  const ADMaterialProperty<Real> & _rho_f;

  // Domain entropy spread, N = max(E_max - E_min, floor).
  const PostprocessorValue * _direct_spread;
  const PostprocessorValue & _E_max;
  const PostprocessorValue & _E_min;

  const Real _lambda_ent;
  const Real _lambda_lin;
  const Real _eps_E;
  const Real _norm_floor;
  // Corey parameters -- MUST match RelativeMassFluxCapillaryMaterial.
  const Real _S_r;
  const Real _S_nr;
  const Real _kr_eps;
  const Real _kr_exp;
  const Real _phi_floor;
  /// Optional exact characteristic speed a = (dq/dS)/(J phi) from the flux material.
  /// When present it replaces the q*k_rel'/(k_rel*phi) factorisation (which omits the
  /// 1/phi_f dependence of the c_f^+ grad(tau) part of q).
  const MaterialProperty<RealVectorValue> * _wave_speed;
  /// Which quantity this instance writes (mu_stab for production; others diagnostic).
  const enum class Out { MU_STAB, MU_ENT, MU_LIN, R_T, WAVE_SPEED, H } _out;
  /// Startup floor on mu_Stab (see mu_lin_floor_end_time). Zero disables it.
  const Real _floor_end_time;
  const Real _floor_fraction;

  // --- residual_type = gas_balance ------------------------------------------
  // Strong residual of (OverallMassBalance) - rho_f * (SaturationMassBalance),
  // i.e. the trapped-gas mass balance, in which div(W) cancels exactly.
  const EGFluxJumpIndicator * _jumps;
  const bool _liquid_balance;
  const bool _axisymmetric;
  const ADMaterialProperty<Real> * _liquid_inventory;
  const MaterialProperty<Real> * _liquid_inventory_old;
  const Function * _liquid_source;
  const bool _gas_balance;
  const bool _conservative; // residual for (1/rho_f) Div W (conservative_liquid_flux)
  const VariableValue * _p_dot;
  const VariableValue * _p_enr_dot;
  const VariableValue * _rho_f_var;
  const VariableGradient * _grad_rho_f;
  const ADMaterialProperty<Real> * _rho_g;
  const ADMaterialProperty<Real> * _dp_c_dS;
  const ADMaterialProperty<Real> * _phi_f;
  const ADMaterialProperty<Real> * _cA_plus;
  const ADMaterialProperty<Real> * _cB_plus;
  const ADMaterialProperty<Real> * _rho_A;
  const ADMaterialProperty<Real> * _rho_B;
  const ADMaterialProperty<Real> * _trace_L;
  const ADMaterialProperty<Real> * _J;
  const Real _K_f;
  const Real _RT;
  /// Optional manufactured sources of the overall and saturation rows (MMS only).
  const Function * _f_p;
  const Function * _f_s;
};
