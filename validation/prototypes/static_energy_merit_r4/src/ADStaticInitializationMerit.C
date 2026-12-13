// SPDX-License-Identifier: Apache-2.0
#include "ADStaticInitializationMerit.h"

registerMooseObject("FourPhaseFractureApp", ADStaticInitializationMerit);

InputParameters
ADStaticInitializationMerit::validParams()
{
  auto p = Material::validParams();
  p.addClassDescription("Reference stored energy plus a temporary numerical damage penalty.");
  p.addRequiredCoupledVar("damage", "Numerical initialization damage field.");
  p.addParam<MaterialPropertyName>("energy", "fracture_reference_energy", "Existing reference energy.");
  p.addRangeCheckedParam<Real>("rate_coefficient", 0., "rate_coefficient >= 0",
                               "Temporary reference-volume damage coefficient.");
  return p;
}

ADStaticInitializationMerit::ADStaticInitializationMerit(const InputParameters & p)
  : Material(p),
    _energy(getADMaterialProperty<Real>(getParam<MaterialPropertyName>("energy"))),
    _damage(adCoupledValue("damage")),
    _old_damage(coupledValueOld("damage")),
    _rate(getParam<Real>("rate_coefficient")),
    _merit(declareADProperty<Real>("static_initialization_merit"))
{
}

void
ADStaticInitializationMerit::computeQpProperties()
{
  _merit[_qp] = _energy[_qp];
  if (_rate && _t_step > 0)
  {
    if (_dt <= 0.)
      mooseError("Numerical initialization requires a positive timestep.");
    const auto increment = _damage[_qp] - _old_damage[_qp];
    _merit[_qp] += _rate * increment * increment / (2. * _dt);
  }
}
