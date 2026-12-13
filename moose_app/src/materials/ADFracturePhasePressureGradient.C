// SPDX-License-Identifier: Apache-2.0
#include "ADFracturePhasePressureGradient.h"
#include <cmath>

registerMooseObject("FourPhaseFractureApp", ADFracturePhasePressureGradient);

InputParameters ADFracturePhasePressureGradient::validParams()
{
  auto p = Material::validParams();
  p.addClassDescription("Reference gradient of the active water/gas pressure with the crack-dependent quadratic capillary energy.");
  p.addRequiredParam<MooseEnum>("phase", MooseEnum("g w"), "Mobile phase.");
  p.addRequiredCoupledVar("pressure_w", "Continuous water-pressure component.");
  p.addCoupledVar("pressure_enrichment", 0, "Cellwise constant pressure component.");
  p.addCoupledVar("gas_saturation", 0, "Continuous gas-saturation component.");
  p.addCoupledVar("saturation_enrichment", 0, "Cellwise constant saturation component.");
  p.addRangeCheckedParam<Real>("capillary_curvature", 0, "capillary_curvature >= 0",
                              "The same constant capillary curvature as the active energy.");
  p.addParam<Real>("crack_capillary_curvature", -1,
                   "The same crack capillary curvature as the active energy; negative: equal to capillary_curvature.");
  p.addCoupledVar("damage", 0, "Damage, for the crack-dependent capillary curvature c(d).");
  p.addRequiredParam<MaterialPropertyName>("property_name", "Reference pressure-gradient property.");
  return p;
}

ADFracturePhasePressureGradient::ADFracturePhasePressureGradient(const InputParameters & p)
  : Material(p),
    _pw_gradient(adCoupledGradient("pressure_w")),
    _pressure_enrichment_gradient(adCoupledGradient("pressure_enrichment")),
    _sg_gradient(adCoupledGradient("gas_saturation")),
    _saturation_enrichment_gradient(adCoupledGradient("saturation_enrichment")),
    _sg(adCoupledValue("gas_saturation")),
    _saturation_enrichment(adCoupledValue("saturation_enrichment")),
    _damage(adCoupledValue("damage")),
    _damage_gradient(adCoupledGradient("damage")),
    _gas(getParam<MooseEnum>("phase") == "g"),
    _curvature(getParam<Real>("capillary_curvature")),
    _crack_curvature(getParam<Real>("crack_capillary_curvature") < 0 ? getParam<Real>("capillary_curvature")
                                                                      : getParam<Real>("crack_capillary_curvature")),
    _gradient(declareADProperty<RealVectorValue>(getParam<MaterialPropertyName>("property_name")))
{
  if (!std::isfinite(_curvature))
    paramError("capillary_curvature", "Supply a finite active capillary curvature.");
  if (getParam<bool>("use_displaced_mesh"))
    paramError("use_displaced_mesh", "This property is a reference gradient.");
}

void ADFracturePhasePressureGradient::computeQpProperties()
{
  _gradient[_qp] = _pw_gradient[_qp] + _pressure_enrichment_gradient[_qp];
  if (_gas)
  {
    // p_g - p_w = c(d) S with c(d) = c_R + m(d)(c_F - c_R), eq:crack-capillary.
    const ADReal d = _damage[_qp], S = _sg[_qp] + _saturation_enrichment[_qp];
    const Real jump = _crack_curvature - _curvature;
    const ADReal c = _curvature + jump * d * d * (3 - 2 * d), c_d = jump * 6 * d * (1 - d);
    _gradient[_qp] += (_sg_gradient[_qp] + _saturation_enrichment_gradient[_qp]) * c +
                      _damage_gradient[_qp] * (c_d * S);
  }
}
