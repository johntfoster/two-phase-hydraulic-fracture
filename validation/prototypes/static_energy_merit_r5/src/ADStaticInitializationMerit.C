// SPDX-License-Identifier: Apache-2.0
#include "ADStaticInitializationMerit.h"

registerMooseObject("FourPhaseFractureApp", ADStaticInitializationMerit);

InputParameters
ADStaticInitializationMerit::validParams()
{
  auto p = Material::validParams();
  p.addClassDescription("Reference stored energy plus temporary numerical displacement and damage penalties.");
  p.addRequiredCoupledVar("damage", "Numerical initialization damage field.");
  p.addParam<MaterialPropertyName>("energy", "fracture_reference_energy", "Existing reference energy.");
  p.addRangeCheckedParam<Real>("rate_coefficient", 0., "rate_coefficient >= 0",
                               "Temporary reference-volume damage coefficient.");
  p.addCoupledVar("displacements", "Numerical initialization displacement components.");
  p.addRangeCheckedParam<Real>("displacement_rate_coefficient", 0., "displacement_rate_coefficient >= 0",
      "Temporary reference-volume displacement metric coefficient.");
  return p;
}

ADStaticInitializationMerit::ADStaticInitializationMerit(const InputParameters & p)
  : Material(p),
    _energy(getADMaterialProperty<Real>(getParam<MaterialPropertyName>("energy"))),
    _damage(adCoupledValue("damage")),
    _old_damage(coupledValueOld("damage")),
    _rate(getParam<Real>("rate_coefficient")),
    _displacement_rate(getParam<Real>("displacement_rate_coefficient")),
    _merit(declareADProperty<Real>("static_initialization_merit"))
{
  if (_displacement_rate && coupledComponents("displacements") != 2)
    paramError("displacements", "The displacement metric requires two components.");
  for (unsigned int component = 0; component < coupledComponents("displacements"); ++component)
  {
    _displacements.push_back(&adCoupledValue("displacements", component));
    _old_displacements.push_back(&coupledValueOld("displacements", component));
  }
}

void
ADStaticInitializationMerit::computeQpProperties()
{
  _merit[_qp] = _energy[_qp];
  if ((_rate || _displacement_rate) && _t_step > 0)
  {
    if (_dt <= 0.)
      mooseError("Numerical initialization requires a positive timestep.");
    const auto increment = _damage[_qp] - _old_damage[_qp];
    _merit[_qp] += _rate * increment * increment / (2. * _dt);
    for (unsigned int component = 0; component < _displacements.size(); ++component)
    {
      const auto displacement_increment = (*_displacements[component])[_qp] -
                                          (*_old_displacements[component])[_qp];
      _merit[_qp] += _displacement_rate * displacement_increment * displacement_increment /
                     (2. * _dt);
    }
  }
}
