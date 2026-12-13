#include "EGTimeLumpingCorrection.h"
#include "MooseVariableFE.h"

registerMooseObject("ReactingMixturePenaltyApp", EGTimeLumpingCorrection);

InputParameters
EGTimeLumpingCorrection::validParams()
{
  InputParameters params = ADTimeKernel::validParams();
  params.addClassDescription(
      "Optional row-sum correction of CG pressure/saturation storage. Each term "
      "is N_i C (u_dot_i-u_dot_qp); its elementwise sum vanishes exactly, so P0 "
      "balances and constant-test conservation are unchanged. NOT a positivity limiter.");
  params.addRequiredCoupledVar("S_f", "FIRST LAGRANGE saturation.");
  params.addRequiredCoupledVar("S_f_enr", "CONSTANT MONOMIAL saturation enrichment.");
  params.addRequiredCoupledVar("p_f", "FIRST LAGRANGE pressure.");
  params.addRequiredCoupledVar("phi", "Porosity.");
  params.addRequiredCoupledVar("rho_f_bar", "Intrinsic liquid density.");
  params.addParam<MaterialPropertyName>("jacobian", "jacobian", "Reference Jacobian.");
  params.addParam<MaterialPropertyName>("rho_g_bar", "rho_g_bar", "Gas density.");
  params.addParam<MaterialPropertyName>("dp_c_dS", "dp_c_dS", "Capillary slope.");
  params.addParam<MaterialPropertyName>("phi_f", "phi_f", "Liquid volume fraction.");
  params.addParam<bool>("overall", false, "True for overall pressure row; false for liquid saturation.");
  params.addRequiredParam<Real>("K_f", "Liquid bulk modulus.");
  params.addRequiredParam<Real>("R_specific", "Gas constant.");
  params.addRequiredParam<Real>("temperature", "Temperature.");
  params.addParam<Real>("mass_scale", 1., "Constant scaling of the complete storage correction.");
  return params;
}

EGTimeLumpingCorrection::EGTimeLumpingCorrection(const InputParameters & parameters)
  : ADTimeKernel(parameters),
    _S(adCoupledValue("S_f")),
    _Se(adCoupledValue("S_f_enr")),
    _Sdot(adCoupledDot("S_f")),
    _pdot(adCoupledDot("p_f")),
    _Sdot_nodes(getVar("S_f", 0)->adDofValuesDot()),
    _pdot_nodes(getVar("p_f", 0)->adDofValuesDot()),
    _phi(adCoupledValue("phi")),
    _rho(adCoupledValue("rho_f_bar")),
    _J(getADMaterialProperty<Real>("jacobian")),
    _rho_g(getADMaterialProperty<Real>("rho_g_bar")),
    _dpc(getADMaterialProperty<Real>("dp_c_dS")),
    _phi_f(getADMaterialProperty<Real>("phi_f")),
    _overall(getParam<bool>("overall")),
    _K(getParam<Real>("K_f")),
    _RT(getParam<Real>("R_specific") * getParam<Real>("temperature"))
{
  if (_var.feType().family != LAGRANGE || _var.feType().order != FIRST ||
      getVar("S_f", 0)->feType() != _var.feType() ||
      getVar("p_f", 0)->feType() != _var.feType())
    paramError("variable", "Correction and both continuous fields must use FIRST LAGRANGE.");
  if (getVar("S_f_enr", 0)->feType().family != MONOMIAL ||
      getVar("S_f_enr", 0)->feType().order != CONSTANT)
    paramError("S_f_enr", "Enrichment must be CONSTANT MONOMIAL.");
}

ADReal
EGTimeLumpingCorrection::computeQpResidual()
{
  const ADReal S = _S[_qp] + _Se[_qp];
  const ADReal dp = _pdot_nodes[_i] - _pdot[_qp];
  const ADReal dS = _Sdot_nodes[_i] - _Sdot[_qp];
  const ADReal Cp = _overall ? _phi[_qp] * (S * _rho[_qp] / _K + (1-S) / _RT)
                            : _phi_f[_qp] / _K;
  const ADReal Cs = _overall ? _phi[_qp] * (_rho[_qp] - _rho_g[_qp] + (1-S)*_dpc[_qp]/_RT)
                            : _phi[_qp];
  return getParam<Real>("mass_scale") * _test[_i][_qp] * _J[_qp] * (Cp * dp + Cs * dS);
}
