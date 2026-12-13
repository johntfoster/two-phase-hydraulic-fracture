// SPDX-License-Identifier: Apache-2.0
#include "ADFlowMechanicsSplitStabilization.h"

registerMooseObject("FourPhaseFractureApp", ADFlowMechanicsSplitStabilization);

InputParameters
ADFlowMechanicsSplitStabilization::validParams()
{
  auto p = ADKernel::validParams();
  p.addRequiredCoupledVar("pressure", "Continuous fluid pressure");
  p.addRequiredCoupledVar("enrichment", "Cellwise pressure enrichment");
  p.addParam<TagName>("tag", "split_previous", "Frozen outer-iterate solution tag");
  p.addRangeCheckedParam<Real>("coefficient", 0., "coefficient >= 0",
      "Numerical reference mass/pressure coefficient; not physical storage");
  p.addParam<MaterialPropertyName>("weight", "Optional nonnegative spatial iteration weight");
  p.addClassDescription("Adds a pressure-iterate term that vanishes at the converged coupled root.");
  return p;
}

ADFlowMechanicsSplitStabilization::ADFlowMechanicsSplitStabilization(const InputParameters & p)
  : ADKernel(p),
    _pressure(adCoupledValue("pressure")),
    _enrichment(adCoupledValue("enrichment")),
    _lag_pressure(coupledVectorTagValue("pressure", "tag")),
    _lag_enrichment(coupledVectorTagValue("enrichment", "tag")),
    _coefficient(getParam<Real>("coefficient")),
    _weight(isParamValid("weight") ? &getADMaterialProperty<Real>("weight") : nullptr)
{
}

ADReal
ADFlowMechanicsSplitStabilization::computeQpResidual()
{
  const ADReal weight = _weight ? (*_weight)[_qp] : ADReal(1.);
  if (MetaPhysicL::raw_value(weight) < 0.)
    mooseException("Flow/mechanics iteration weight must be nonnegative.");
  return _test[_i][_qp] * _coefficient * weight / _dt *
      (_pressure[_qp] + _enrichment[_qp] - _lag_pressure[_qp] - _lag_enrichment[_qp]);
}
