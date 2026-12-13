// SPDX-License-Identifier: Apache-2.0
#pragma once
#include "GeneralUserObject.h"

/// Fixed reference geometry and intact exterior tangent, eq:active-exterior-functional.
class QuarterCircleExteriorData : public GeneralUserObject
{
public:
  static InputParameters validParams();
  QuarterCircleExteriorData(const InputParameters &);
  void initialize() override {}
  void execute() override {}
  void finalize() override {}
  unsigned int size() const { return 1 + 2 * _modes; }
  Real stiffness(unsigned int i, unsigned int j) const;
  Real norm(unsigned int i) const;
  Real basis(unsigned int i, unsigned int component, const Point & point) const;
  Real circleWeight(const Point & point, const Point & normal) const;
  const Point & center() const { return _center; }
  const FunctionName & remotePressureName() const { return _remote_pressure; }
  const FunctionName & remoteStressXXName() const { return _remote_stress_xx; }
  const FunctionName & remoteStressYYName() const { return _remote_stress_yy; }
  Real farDisplacement(unsigned int component, const Point & point,
                       Real pressure, Real xx, Real yy) const;
  Real farTraction(unsigned int component, const Point & normal, Real xx, Real yy) const;

private:
  const unsigned int _modes;
  const Real _G, _K, _radius;
  const Point _center;
  const Real _biot;
  const FunctionName _remote_pressure, _remote_stress_xx, _remote_stress_yy;
};
