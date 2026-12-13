// SPDX-License-Identifier: Apache-2.0
#include "ADFractureWeakBalance.h"
#include "FEProblemBase.h"

registerMooseObject("FourPhaseFractureApp", ADFractureWeakBalance);

InputParameters
ADFractureWeakBalance::validParams()
{
  auto params = ADKernel::validParams();
  params.addClassDescription("Assembles a scalar balance on the solid reference mesh.");
  params.addParam<MaterialPropertyName>("local", "Residual multiplying the test function.");
  params.addParam<MaterialPropertyName>("gradient", "Coefficient of the reference test gradient.");
  params.addCoupledVar("rate_variable", "Field whose time derivative enters this balance. "
                       "The default is the primary variable.");
  params.addRangeCheckedParam<Real>("rate_coefficient", 0, "rate_coefficient >= 0",
                                    "Constant multiplier of the variable time derivative.");
  params.addParam<MaterialPropertyName>("rate_weight", "Material multiplier of the rate; use J for current-volume damage viscosity.");
  return params;
}

ADFractureWeakBalance::ADFractureWeakBalance(const InputParameters & parameters)
  : ADKernel(parameters),
    _local(isParamValid("local") ? &getADMaterialProperty<Real>("local") : nullptr),
    _gradient(isParamValid("gradient") ? &getADMaterialProperty<RealVectorValue>("gradient")
                                         : nullptr),
    _rate_coefficient(getParam<Real>("rate_coefficient")),
    _rate_weight(isParamValid("rate_weight") ? &getADMaterialProperty<Real>("rate_weight") : nullptr),
    _rate(_rate_coefficient && _fe_problem.isTransient()
              ? (isCoupled("rate_variable") ? &adCoupledDot("rate_variable") : &_var.adUDot())
              : nullptr)
{
  if (!_local && !_gradient && !_rate_coefficient)
    paramError("local", "Supply a local residual, a gradient coefficient, or a rate.");
  if (_rate_weight && !_rate_coefficient)
    paramError("rate_weight", "A rate weight requires a positive rate coefficient.");
  if (isCoupled("rate_variable") && !_rate_coefficient)
    paramError("rate_variable", "A coupled rate requires a positive rate coefficient.");
  if (_rate_coefficient && !_fe_problem.isTransient())
    paramError("rate_coefficient", "A positive rate coefficient requires a transient run.");
}

ADReal
ADFractureWeakBalance::computeQpResidual()
{
  ADReal residual = 0;
  if (_local)
    residual += _test[_i][_qp] * (*_local)[_qp];
  if (_gradient)
    residual += _grad_test[_i][_qp] * (*_gradient)[_qp];
  if (_rate)
    residual += _test[_i][_qp] * _rate_coefficient * (_rate_weight ? (*_rate_weight)[_qp] : ADReal(1)) * (*_rate)[_qp];
  return residual;
}
