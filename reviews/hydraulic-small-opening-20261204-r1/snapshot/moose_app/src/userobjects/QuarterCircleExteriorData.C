// SPDX-License-Identifier: Apache-2.0
#include "QuarterCircleExteriorData.h"
#include <cmath>

registerMooseObject("FourPhaseFractureApp", QuarterCircleExteriorData);

InputParameters
QuarterCircleExteriorData::validParams()
{
  auto p = GeneralUserObject::validParams();
  p.addClassDescription("Shared fixed quarter-circle geometry and intact linear exterior tangent.");
  p.addRequiredRangeCheckedParam<Real>("G", "G > 0", "Reference exterior shear modulus.");
  p.addRequiredRangeCheckedParam<Real>("K", "K > 0", "Reference exterior bulk modulus.");
  p.addRequiredRangeCheckedParam<Real>("radius", "radius > 0", "Reference circle radius.");
  p.addParam<Point>("center", Point(), "Reference polar center.");
  p.addRangeCheckedParam<unsigned int>("modes", 4, "modes <= 20", "Number of nonzero even modes.");
  p.addRangeCheckedParam<Real>("biot_coefficient", 0, "biot_coefficient >= 0 & biot_coefficient <= 1",
      "Intact pressure tangent of the selected prescribed-pressure exterior reference state.");
  p.addParam<FunctionName>("remote_pressure", "0",
      "Spatially uniform equivalent pressure versus time, evaluated at the reference center.");
  p.addParam<FunctionName>("remote_total_stress_xx", "0",
      "Spatially uniform total nominal xx stress versus time.");
  p.addParam<FunctionName>("remote_total_stress_yy", "0",
      "Spatially uniform total nominal yy stress versus time.");
  return p;
}

QuarterCircleExteriorData::QuarterCircleExteriorData(const InputParameters & p)
  : GeneralUserObject(p), _modes(getParam<unsigned int>("modes")),
    _G(getParam<Real>("G")), _K(getParam<Real>("K")),
    _radius(getParam<Real>("radius")), _center(getParam<Point>("center")),
    _biot(getParam<Real>("biot_coefficient")),
    _remote_pressure(getParam<FunctionName>("remote_pressure")),
    _remote_stress_xx(getParam<FunctionName>("remote_total_stress_xx")),
    _remote_stress_yy(getParam<FunctionName>("remote_total_stress_yy"))
{
  if (!std::isfinite(_G) || !std::isfinite(_K) || !std::isfinite(_radius))
    mooseError("Quarter-circle exterior properties and radius must be finite.");
}

Real
QuarterCircleExteriorData::farDisplacement(unsigned int component,
                                         const Point & point,
                                         Real pressure, Real xx, Real yy) const
{
  if (component > 1)
    mooseError("The affine quarter-circle exterior has two displacement components.");
  if (!std::isfinite(pressure) || !std::isfinite(xx) || !std::isfinite(yy))
    mooseError("Prescribed exterior pressure and total stresses must be finite.");
  const Real lambda = _K - 2 * _G / 3;
  const Real mean = (xx + yy + 2 * _biot * pressure) / (4 * (lambda + _G));
  const Real difference = (xx - yy) / (4 * _G);
  return (mean + (component == 0 ? difference : -difference)) *
         (point(component) - _center(component));
}

Real
QuarterCircleExteriorData::farTraction(unsigned int component,
                                     const Point & normal,
                                     Real xx, Real yy) const
{
  if (component > 1)
    mooseError("The affine quarter-circle exterior has two traction components.");
  const Real stress = component == 0 ? xx : yy;
  if (!std::isfinite(stress))
    mooseError("Prescribed exterior total stress must be finite.");
  return stress * normal(component);
}

Real
QuarterCircleExteriorData::stiffness(unsigned int i, unsigned int j) const
{
  if (i >= size() || j >= size())
    mooseError("Exterior modal index exceeds the selected basis.");
  if (i == 0 || j == 0)
    return i == j ? 2 * _G / _radius : 0;
  if ((i - 1) / 2 != (j - 1) / 2)
    return 0;
  const unsigned int n = 2 * ((i - 1) / 2 + 1);
  const Real lambda = _K - 2 * _G / 3;
  const Real kappa = (lambda + 3 * _G) / (lambda + _G);
  const Real correction = (n - 1) / kappa;
  return _G / _radius * (n + 1 + (i == j ? correction : -correction));
}

Real
QuarterCircleExteriorData::norm(unsigned int i) const
{
  return std::acos(-1.) * _radius / (i == 0 ? 2 : 4);
}

Real
QuarterCircleExteriorData::basis(unsigned int i, unsigned int component, const Point & point) const
{
  const Point relative = point - _center;
  const Real r = std::hypot(relative(0), relative(1));
  if (r <= 0 || component > 1 || i >= size())
    mooseError("Invalid quarter-circle exterior basis evaluation.");
  const Real theta = std::atan2(relative(1), relative(0));
  if (theta < -1e-10 || theta > std::acos(-1.) / 2 + 1e-10)
    mooseError("The exterior boundary must span the positive reference quadrant.");
  if (i == 0)
    return relative(component) / r;
  const unsigned int n = 2 * ((i - 1) / 2 + 1);
  if (i % 2)
    return relative(component) / r * std::cos(n * theta);
  return (component == 0 ? -relative(1) : relative(0)) / r * std::sin(n * theta);
}

Real
QuarterCircleExteriorData::circleWeight(const Point & point, const Point & normal) const
{
  const Point relative = point - _center;
  const Real r2 = relative(0) * relative(0) + relative(1) * relative(1);
  const Real weight = _radius * (relative(0) * normal(0) + relative(1) * normal(1)) / r2;
  if (!std::isfinite(weight) || weight <= 0)
    mooseError("Exterior polar projection requires a positive star-shaped boundary measure.");
  return weight;
}
