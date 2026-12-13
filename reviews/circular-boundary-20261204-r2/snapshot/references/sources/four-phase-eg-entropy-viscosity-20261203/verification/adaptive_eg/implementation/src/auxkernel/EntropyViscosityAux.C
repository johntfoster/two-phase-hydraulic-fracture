// EntropyViscosityAux.C
#include "EntropyViscosityAux.h"
#include "metaphysicl/raw_type.h"
#include <algorithm>
#include <cmath>
#include <limits>
#include "libmesh/dense_matrix.h"
#include "libmesh/dense_vector.h"

registerMooseObject("ReactingMixturePenaltyApp", EntropyViscosityAux);

InputParameters
EntropyViscosityAux::validParams()
{
  InputParameters params = AuxKernel::validParams();
  params.addClassDescription(
      "Element-wise entropy viscosity mu_Stab = min(mu_Lin, mu_Ent) for the "
      "saturation balance (Sec. 3.3). Evaluate on a MONOMIAL CONSTANT variable, "
      "execute_on = 'INITIAL TIMESTEP_END' (lagged/staggered).");
  params.addRequiredCoupledVar("S_f", "Liquid saturation S_f.");
  params.addParam<MaterialPropertyName>("W", "rel_mass_flux_ref",
      "Reference liquid mass flux W (declared by the flux material).");
  params.addParam<MaterialPropertyName>("rho_f_bar", "rho_f_bar",
      "Intrinsic liquid density.");
  params.addRequiredParam<PostprocessorName>("E_max", "Domain max of E(s).");
  params.addRequiredParam<PostprocessorName>("E_min", "Domain min of E(s).");
  params.addParam<Real>("lambda_ent", 0.1, "Entropy viscosity coefficient (Table).");
  params.addParam<Real>("lambda_lin", 0.5, "Linear (first-order) viscosity coefficient.");
  params.addParam<Real>("eps_E", 1e-4, "Entropy regularization eps_E (Table).");
  params.addParam<Real>("norm_floor", 1e-8, "Floor on the entropy normalization N.");
  params.addCoupledVar("S_f_enr", "P0 saturation enrichment; supply whenever the flux "
      "material evaluates k_rel on S_hat, so the k_rel used here matches the one in q.");
  params.addCoupledVar("phi", "Total porosity. When supplied, the characteristic velocity "
      "a = (1/(J phi)) dQ/dS is used for R_T and mu_Lin instead of the reference flux Q. Optional: "
      "omitted reproduces the previous |q|-based behaviour exactly.");
  params.addParam<MaterialPropertyName>("cf_plus", "",
      "Optional liquid mass source c_f^+. When supplied, its contribution -c_f/(rho_f phi) "
      "is included in the cell entropy residual so R_T does not report spurious residual "
      "(and hence spurious viscosity) in smooth but chemically active regions.");
  params.addParam<Real>("S_r", 0.15, "Residual liquid saturation (match the flux material).");
  params.addParam<Real>("S_nr", 0.0, "Residual nonwetting saturation (match the flux material).");
  params.addParam<Real>("kr_eps", 1e-6, "Effective-saturation floor (match the flux material).");
  params.addParam<Real>("kr_exponent", 3.0, "Corey exponent (match the flux material).");
  params.addParam<Real>("phi_floor", 1e-3, "Floor on porosity in the 1/phi factor.");
  params.addParam<MaterialPropertyName>("wave_speed", "saturation_wave_speed",
      "Material property (RealVectorValue) holding the full AD transport speed "
      "a = (dQ/dS)/(J phi), including reaction dependence. Empty explicitly selects "
      "the legacy Corey approximation, which is not valid for general gated reactions.");
  MooseEnum outq("mu_stab mu_ent mu_lin R_T wave_speed h", "mu_stab");
  params.addParam<MooseEnum>("output_quantity", outq,
      "Quantity written to the variable. mu_stab is the production coefficient; the others "
      "are diagnostics (entropy viscosity, linear viscosity, entropy residual, |a|, h_T).");
  // ---- Startup floor -------------------------------------------------------
  // The min-selector (21) is evaluated on the LAGGED state. When the run starts
  // from a uniform S the cell entropy residual R_T is ~0, so mu_Ent ~ 0 and the
  // min returns ~0 -- even though the inlet ramp has already switched on the
  // flux and mu_Lin is large. The result is zero stabilization during exactly
  // the steps in which the ramp is building the sharpest front of the run.
  //
  // These parameters floor mu_Stab at a fraction of mu_Lin for an initial
  // window. mu_Lin is the scheme's own designed upper bound (21) -- the value
  // the min already selects at a developed front -- so this never exceeds the
  // formulation's envelope. It is O(h) though, i.e. first-order artificial
  // diffusion wherever a gradient exists, so it is deliberately time-limited
  // rather than permanent. Default 0.0 disables it and reproduces the previous
  // behaviour exactly.
  params.addParam<Real>("mu_lin_floor_end_time", 0.0,
      "Floor mu_Stab at mu_lin_floor_fraction*mu_Lin while t <= this value. "
      "0.0 (default) disables the floor entirely.");
  params.addParam<Real>("mu_lin_floor_fraction", 1.0,
      "Fraction of mu_Lin used as the startup floor. 1.0 is the fully monotone "
      "first-order viscosity; smaller values stabilize less aggressively.");

  // ---- Consistent cell residual ----------------------------------------------
  // advective (legacy): R = s_dot + a.grad s - c_f/(rho_f phi). This keeps only the
  // S-dependent part of div(q); the S-independent part of div(q), liquid
  // compressibility, solid dilation and the reaction-porosity term are all missing,
  // so R stays O(1) on a perfectly smooth solution and mu_Ent never drops below
  // mu_Lin (measured: the full-system MMS sits on the first-order branch everywhere).
  //
  // gas_balance: with trapped gas, OverallMassBalance - rho_f * SaturationMassBalance
  // is the gas mass balance, in which div(W) cancels exactly (up to the q.grad(rho_f)
  // left by moving rho_f inside the divergence). Every remaining term is a pointwise
  // value, so the strong residual of the actual discretized equations is computable
  // at a quadrature point and is O(truncation) where the solution is resolved. It is
  // reported in s_dot units (divided by J |C_s - rho_f phi|, its s_dot coefficient).
  MooseEnum rtype("advective gas_balance liquid_balance", "advective");
  params.addParam<PostprocessorName>("entropy_spread", "", "Direct raw-field entropy spread, evaluated before viscosity on the same state.");
  params.addParam<UserObjectName>("flux_jump_indicator", "", "Optional facet liquid residual indicator.");
  params.addParam<bool>("axisymmetric", false, "Include cylindrical W_r/r in the complete liquid residual.");
  params.addParam<FunctionName>("liquid_mass_source", "", "Manufactured liquid mass forcing, including BE source correction.");
  params.addParam<MaterialPropertyName>("liquid_inventory", "raw_liquid_reference_density", "Raw reference liquid mass.");
  params.addParam<MooseEnum>("residual_type", rtype,
      "Cell residual used for mu_Ent. advective (default, legacy) or gas_balance.");
  params.addParam<bool>("conservative_liquid_flux", false,
      "gas_balance only: set true when SaturationMassBalance uses conservative_liquid_flux "
      "((1/rho_f) Div W). Overall - rho_f x saturation then cancels Div W exactly, so the "
      "q.grad(rho_f) term of the legacy Div(W/rho_f) form is not part of the residual.");
  params.addCoupledVar("p_f", "Liquid pressure (gas_balance).");
  params.addCoupledVar("p_f_enr", "P0 pressure enrichment (gas_balance, optional).");
  params.addCoupledVar("rho_f_var", "Intrinsic liquid density VARIABLE, for grad(rho_f) "
      "(gas_balance; the same variable OverallMassBalance couples as rho_f_bar).");
  params.addParam<MaterialPropertyName>("rho_g_bar", "rho_g_bar", "Gas density (gas_balance).");
  params.addParam<MaterialPropertyName>("dp_c_dS", "dp_c_dS", "dp_c/dS (gas_balance).");
  params.addParam<MaterialPropertyName>("phi_f", "phi_f", "Liquid volume fraction (gas_balance).");
  params.addParam<MaterialPropertyName>("cA_plus", "cA_plus", "c_A^+ (gas_balance).");
  params.addParam<MaterialPropertyName>("cB_plus", "cB_plus", "c_B^+ (gas_balance).");
  params.addParam<MaterialPropertyName>("rho_A", "rho_A", "Reactant density (gas_balance).");
  params.addParam<MaterialPropertyName>("rho_B", "rho_B", "Product density (gas_balance).");
  params.addParam<MaterialPropertyName>("trace_velocity_gradient", "trace_velocity_gradient",
      "tr(L) (gas_balance).");
  params.addParam<MaterialPropertyName>("jacobian", "jacobian", "J_s (gas_balance).");
  params.addParam<Real>("K_f", 2.2e9, "Liquid bulk modulus; match OverallMassBalance.");
  params.addParam<Real>("R_specific", 4124.0, "Gas constant; match OverallMassBalance.");
  params.addParam<Real>("temperature", 473.15, "Temperature; match OverallMassBalance.");
  params.addParam<FunctionName>("overall_source", "",
      "MMS only: the BodyForce function on the overall (p_f) row.");
  params.addParam<FunctionName>("saturation_source", "",
      "MMS only: the BodyForce function on the saturation (S_f) row.");
  return params;
}

EntropyViscosityAux::EntropyViscosityAux(const InputParameters & parameters)
  : AuxKernel(parameters),
    _S(coupledValue("S_f")),
    _S_dot(coupledDot("S_f")),
    _grad_S(coupledGradient("S_f")),
    _S_enr(isCoupled("S_f_enr") ? &coupledValue("S_f_enr") : nullptr),
    _S_enr_dot(isCoupled("S_f_enr") ? &coupledDot("S_f_enr") : nullptr),
    _phi(isCoupled("phi") ? &coupledValue("phi") : nullptr),
    _cf_plus(getParam<MaterialPropertyName>("cf_plus").empty()
                 ? nullptr
                 : &getADMaterialProperty<Real>("cf_plus")),
    _W(getADMaterialProperty<RealVectorValue>("W")),
    _rho_f(getADMaterialProperty<Real>("rho_f_bar")),
    _direct_spread(getParam<PostprocessorName>("entropy_spread").empty() ? nullptr : &getPostprocessorValue("entropy_spread")),
    _E_max(getPostprocessorValue("E_max")),
    _E_min(getPostprocessorValue("E_min")),
    _lambda_ent(getParam<Real>("lambda_ent")),
    _lambda_lin(getParam<Real>("lambda_lin")),
    _eps_E(getParam<Real>("eps_E")),
    _norm_floor(getParam<Real>("norm_floor")),
    _S_r(getParam<Real>("S_r")),
    _S_nr(getParam<Real>("S_nr")),
    _kr_eps(getParam<Real>("kr_eps")),
    _kr_exp(getParam<Real>("kr_exponent")),
    _phi_floor(getParam<Real>("phi_floor")),
    _wave_speed(getParam<MaterialPropertyName>("wave_speed").empty()
                    ? nullptr
                    : &getMaterialProperty<RealVectorValue>("wave_speed")),
    _out(getParam<MooseEnum>("output_quantity") == "mu_ent"       ? Out::MU_ENT
         : getParam<MooseEnum>("output_quantity") == "mu_lin"     ? Out::MU_LIN
         : getParam<MooseEnum>("output_quantity") == "R_T"        ? Out::R_T
         : getParam<MooseEnum>("output_quantity") == "wave_speed" ? Out::WAVE_SPEED
         : getParam<MooseEnum>("output_quantity") == "h"          ? Out::H
                                                                  : Out::MU_STAB),
    _floor_end_time(getParam<Real>("mu_lin_floor_end_time")),
    _floor_fraction(getParam<Real>("mu_lin_floor_fraction")),
    _jumps(getParam<UserObjectName>("flux_jump_indicator").empty() ? nullptr : &getUserObject<EGFluxJumpIndicator>("flux_jump_indicator")),
    _liquid_balance(getParam<MooseEnum>("residual_type") == "liquid_balance"),
    _axisymmetric(getParam<bool>("axisymmetric")),
    _liquid_inventory(_liquid_balance ? &getADMaterialProperty<Real>("liquid_inventory") : nullptr),
    _liquid_inventory_old(_liquid_balance ? &getMaterialPropertyOld<Real>("liquid_inventory") : nullptr),
    _liquid_source(getParam<FunctionName>("liquid_mass_source").empty() ? nullptr : &getFunction("liquid_mass_source")),
    _gas_balance(getParam<MooseEnum>("residual_type") == "gas_balance"),
    _conservative(getParam<bool>("conservative_liquid_flux")),
    _p_dot(_gas_balance ? &coupledDot("p_f") : nullptr),
    _p_enr_dot(_gas_balance && isCoupled("p_f_enr") ? &coupledDot("p_f_enr") : nullptr),
    _rho_f_var(_gas_balance ? &coupledValue("rho_f_var") : nullptr),
    _grad_rho_f(_gas_balance ? &coupledGradient("rho_f_var") : nullptr),
    _rho_g(_gas_balance ? &getADMaterialProperty<Real>("rho_g_bar") : nullptr),
    _dp_c_dS(_gas_balance ? &getADMaterialProperty<Real>("dp_c_dS") : nullptr),
    _phi_f(_gas_balance ? &getADMaterialProperty<Real>("phi_f") : nullptr),
    _cA_plus(_gas_balance ? &getADMaterialProperty<Real>("cA_plus") : nullptr),
    _cB_plus(_gas_balance ? &getADMaterialProperty<Real>("cB_plus") : nullptr),
    _rho_A(_gas_balance ? &getADMaterialProperty<Real>("rho_A") : nullptr),
    _rho_B(_gas_balance ? &getADMaterialProperty<Real>("rho_B") : nullptr),
    _trace_L(_gas_balance ? &getADMaterialProperty<Real>("trace_velocity_gradient") : nullptr),
    _J((_gas_balance || _liquid_balance) ? &getADMaterialProperty<Real>("jacobian") : nullptr),
    _K_f(getParam<Real>("K_f")),
    _RT(getParam<Real>("R_specific") * getParam<Real>("temperature")),
    _f_p(getParam<FunctionName>("overall_source").empty() ? nullptr
                                                          : &getFunction("overall_source")),
    _f_s(getParam<FunctionName>("saturation_source").empty() ? nullptr
                                                             : &getFunction("saturation_source"))
{
  if (_gas_balance && (!_phi || !isCoupled("p_f") || !isCoupled("rho_f_var")))
    paramError("residual_type", "gas_balance needs phi, p_f and rho_f_var.");
  if ((_f_p == nullptr) != (_f_s == nullptr))
    paramError("overall_source", "overall_source and saturation_source go together.");
}

Real
EntropyViscosityAux::computeValue()
{
  // Enriched total field, consistent with what the flux material used.
  const Real S = _S_enr ? _S[_qp] + (*_S_enr)[_qp] : _S[_qp];
  const Real S_dot = _S_enr_dot ? _S_dot[_qp] + (*_S_enr_dot)[_qp] : _S_dot[_qp];

  // Liquid volumetric (Darcy) flux q = W / rho_f.
  const RealVectorValue W = MetaPhysicL::raw_value(_W[_qp]);
  Real rho_f = MetaPhysicL::raw_value(_rho_f[_qp]);
  if (std::abs(rho_f) < 1e-30)
    rho_f = 1e-30;
  const RealVectorValue q = W / rho_f;

  // Section 8.1: use the full AD flux derivative by default. The explicit
  // wave_speed = '' compatibility mode below is the old Corey approximation;
  // it is valid only when c_f^+/S is locally constant and J = 1.
  Real phi_val = 1.0;
  RealVectorValue a = q;
  if (_phi)
  {
    phi_val = (*_phi)[_qp];
    if (phi_val < _phi_floor)
      phi_val = _phi_floor;

    Real Sc = S;
    if (Sc < _S_r)
      Sc = _S_r;
    if (Sc > 1.0)
      Sc = 1.0;
    Real den = 1.0 - _S_r - _S_nr;
    if (den < 1e-12)
      den = 1e-12;
    Real Se = (Sc - _S_r) / den;
    if (Se < _kr_eps)
      Se = _kr_eps;
    if (Se > 1.0)
      Se = 1.0;

    const Real k_rel = std::pow(Se, _kr_exp);
    const Real dk_rel = _kr_exp * std::pow(Se, _kr_exp - 1.0) / den;
    a = q * (dk_rel / (k_rel * phi_val));
  }
  // Exact frozen-coefficient characteristic speed from the flux material, if supplied.
  if (_wave_speed)
    a = (*_wave_speed)[_qp];

  // Direction-aware element size: the streamwise extent of the element along
  // the flow direction qhat = q/|q|, not the element's overall (possibly
  // transverse-dominated) hmax(). On anisotropic meshes -- e.g. a 1-cell-wide
  // strip with a fine cell size along the flow direction -- hmax() picks up
  // the coarse transverse width instead, so lambda_ent/lambda_lin would need
  // an ad hoc mesh-specific rescaling to stay at the nominal Table values.
  // Projecting the element's vertices onto qhat gives the actual cell size
  // the front sees, so lambda_ent/lambda_lin can be left at their nominal
  // values regardless of mesh aspect ratio.
  const Real a_norm = a.norm();
  Real h;
  if (a_norm > 1e-30)
  {
    const RealVectorValue qhat = a / a_norm;
    Real proj_min = std::numeric_limits<Real>::max();
    Real proj_max = std::numeric_limits<Real>::lowest();
    for (unsigned int i = 0; i < _current_elem->n_vertices(); ++i)
    {
      const Real proj = _current_elem->point(i) * qhat;
      proj_min = std::min(proj_min, proj);
      proj_max = std::max(proj_max, proj);
    }
    h = std::max(proj_max - proj_min, libMesh::TOLERANCE);
  }
  else
    h = _current_elem->hmin();

  // Entropy derivative E'(s) = (2s-1)/(s(1-s)+eps_E).
  const Real Sc = std::min(std::max(S, 0.0), 1.0); // clamp for the log/kinetics
  const Real Ep = (2.0 * Sc - 1.0) / (Sc * (1.0 - Sc) + _eps_E);

  // Cell entropy residual R_T = |E'| |s_dot + q.grad s|.
  const Real advective = a * _grad_S[_qp];
  // Reaction source, so R_T does not report residual where the solution is
  // smooth but chemically active. Sign matches SaturationMassBalance, where the
  // bulk term carries -c_f/rho_f and the whole balance is divided by phi here.
  Real source = 0.0;
  if (_cf_plus)
    source = MetaPhysicL::raw_value((*_cf_plus)[_qp]) / (rho_f * phi_val);
  Real R_T = std::abs(Ep) * std::abs(S_dot + advective - source);

  if (_gas_balance)
  {
    // Strong residuals of the two rows, written exactly as the kernels write their
    // bulk terms (per reference volume), with div(W) and div(W/rho_f) left out:
    //   overall    : J [C_p p_dot + C_s s_dot + rho_hat (trL - R_s) - c_f] + div W        = f_p
    //   saturation : J [phi s_dot + (phi_f/K_f) p_dot + S (trL - R_s) - c_f/rho_f]
    //                                                              + div(W/rho_f)     = f_s
    // overall - rho_f * saturation:  div W - rho_f div(W/rho_f) = q.grad(rho_f).
    const Real p_dot = (*_p_dot)[_qp] + (_p_enr_dot ? (*_p_enr_dot)[_qp] : 0.0);
    const Real rho_fv = (*_rho_f_var)[_qp];
    const Real rho_g = MetaPhysicL::raw_value((*_rho_g)[_qp]);
    const Real J = MetaPhysicL::raw_value((*_J)[_qp]);
    const Real trL = MetaPhysicL::raw_value((*_trace_L)[_qp]);
    const Real R_s = MetaPhysicL::raw_value((*_cA_plus)[_qp] / (*_rho_A)[_qp] +
                                            (*_cB_plus)[_qp] / (*_rho_B)[_qp]);
    const Real phi = (*_phi)[_qp];
    const Real phi_f = MetaPhysicL::raw_value((*_phi_f)[_qp]);
    const Real dpc = MetaPhysicL::raw_value((*_dp_c_dS)[_qp]);

    // Evaluate the gas terms directly (eq:gas_residual), rather than subtracting
    // two liquid balances. In the gas-off limit that subtraction loses the
    // residual and its normalization to roundoff. The phi*S - phi_f term retains
    // equivalence when the constitutive material clamps the liquid fraction.
    const Real gas_pressure_storage = phi * (1.0 - S) / _RT;
    const Real gas_saturation_storage = phi * (-rho_g + (1.0 - S) * dpc / _RT);
    const Real liquid_clamp_storage = rho_fv * (phi * S - phi_f) / _K_f;
    // With conservative_liquid_flux the saturation row carries (1/rho_f) Div W,
    // so Div W cancels exactly and the q.grad(rho_f) remainder is absent.
    Real G = J * ((gas_pressure_storage + liquid_clamp_storage) * p_dot +
                  gas_saturation_storage * S_dot +
                  (1.0 - S) * rho_g * (trL - R_s)) +
             (_conservative ? 0.0 : q * (*_grad_rho_f)[_qp]);
    if (_f_p)
    {
      // The aux sees the previous converged state, which solved at t_old.
      const Real fp = _f_p->value(_t_old, _q_point[_qp]);
      const Real fs = _f_s->value(_t_old, _q_point[_qp]);
      G -= fp - rho_fv * fs;
    }
    // s_dot units: divide by the s_dot coefficient J |C_s - rho_f phi|.
    const Real coef = std::max(std::abs(J * gas_saturation_storage), 1e-30);
    R_T = std::abs(Ep) * std::abs(G) / coef;
    // Before the first converged step there is no lagged s_dot/p_dot (both read 0),
    // so G is the bare source, not a residual. Report none; a deck that needs
    // stabilization during startup sets mu_lin_floor_end_time.
    if (_t_step <= 1)
      R_T = 0.0;
  }

  if (_liquid_balance)
  {
    // L2 affine reconstruction of the COMPLETE physical reference mass flux.
    // All storage, source and deformation terms stay in the liquid residual.
    // Scaled coordinates avoid conditioning by the mesh length or aspect ratio.
    const unsigned int dim = _current_elem->dim();
    const unsigned int n = dim + 1;
    libMesh::DenseMatrix<Real> A(n,n);
    std::vector<libMesh::DenseVector<Real>> b(dim, libMesh::DenseVector<Real>(n));
    const Point c = _current_elem->vertex_average();
    const Real hfit = _current_elem->hmin();
    for (unsigned int q=0; q<_qrule->n_points(); ++q)
    {
      std::vector<Real> z(n,1.0);
      for (unsigned int j=0;j<dim;++j) z[j+1]=(_q_point[q](j)-c(j))/hfit;
      const RealVectorValue w = MetaPhysicL::raw_value(_W[q]);
      for (unsigned int i=0;i<n;++i)
      {
        for (unsigned int j=0;j<n;++j) A(i,j)+=_JxW[q]*z[i]*z[j];
        for (unsigned int j=0;j<dim;++j) b[j](i)+=_JxW[q]*z[i]*w(j);
      }
    }
    Real div=0;
    for (unsigned int j=0;j<dim;++j)
    {
      libMesh::DenseMatrix<Real> Aj=A;
      libMesh::DenseVector<Real> x(n);
      Aj.lu_solve(b[j],x);
      div+=x(j+1)/hfit;
    }
    if (_axisymmetric) div+=W(0)/_q_point[_qp](0);
    const Real J=MetaPhysicL::raw_value((*_J)[_qp]);
    const Real stored = _t_step ? (MetaPhysicL::raw_value((*_liquid_inventory)[_qp])-(*_liquid_inventory_old)[_qp])/_dt : 0.0;
    const Real physical_source = _cf_plus ? J*MetaPhysicL::raw_value((*_cf_plus)[_qp]) : 0.0;
    const Real forced_source = _liquid_source ? _liquid_source->value(_t,_q_point[_qp]) : 0.0;
    R_T=std::abs(Ep)*std::abs(stored+div-physical_source-forced_source)/(J*phi_val*rho_f);
  }

  if (_jumps) R_T=std::max(R_T,std::abs(Ep)*_jumps->rate(_current_elem->id()));

  // Domain normalization N ~ ||E - Ebar||_inf, surrogate (E_max - E_min).
  const Real N = _direct_spread ? *_direct_spread : std::max(_E_max - _E_min, _norm_floor);

  const Real mu_ent = _lambda_ent * h * h * R_T / N;
  const Real mu_lin = _lambda_lin * h * a_norm;

  Real mu_stab = std::min(mu_ent, mu_lin);

  switch (_out)
  {
    case Out::MU_ENT:
      return mu_ent;
    case Out::MU_LIN:
      return mu_lin;
    case Out::R_T:
      return R_T;
    case Out::WAVE_SPEED:
      return a_norm;
    case Out::H:
      return h;
    default:
      break;
  }

  // Startup floor: while the lagged entropy residual cannot yet see the front
  // the min above collapses to ~0. Hold mu_Stab at a fraction of the mu_Lin
  // bound until t passes mu_lin_floor_end_time. Note this is a no-op wherever
  // the solution is flat: the diffusion it feeds is proportional to grad(S_f)
  // in the bulk and to [[S_hat]] on facets, so a larger mu_Stab changes nothing
  // in quiescent regions and acts only where a gradient actually exists.
  if (_floor_end_time > 0.0 && _t <= _floor_end_time)
    mu_stab = std::max(mu_stab, _floor_fraction * mu_lin);

  return mu_stab > 0.0 ? mu_stab : 0.0;
}
