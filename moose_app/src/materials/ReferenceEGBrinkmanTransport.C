// SPDX-License-Identifier: Apache-2.0
#include "ReferenceEGBrinkmanTransport.h"
#include "metaphysicl/raw_type.h"

registerMooseObject("FourPhaseFractureApp", ReferenceEGBrinkmanTransport);

InputParameters
ReferenceEGBrinkmanTransport::validParams()
{
  auto p = Material::validParams();
  p.addClassDescription("Intrinsic Brinkman principal-symbol pressure weight and accepted-state transport scale; exact Darcy recovery and finite zero-drag limit.");
  for (auto name : {"density", "porosity", "phase_fraction", "relative_permeability",
                    "log_mobility_sensitivity", "negative_volume_flux"})
    p.addRequiredParam<MaterialPropertyName>(name, "Physical reconstructed state or constitutive property.");
  p.addParam<MaterialPropertyName>("drag_weight", "fracture_drag_weight", "Physical drag weight.");
  p.addParam<MaterialPropertyName>("shear_weight", "fracture_shear_weight", "Physical intrinsic shear weight.");
  p.addRequiredParam<std::string>("prefix", "Output property prefix.");
  p.addRequiredRangeCheckedParam<Real>("viscosity", "viscosity > 0", "Physical phase viscosity.");
  p.addRequiredRangeCheckedParam<Real>("permeability", "permeability > 0", "Physical isotropic permeability.");
  p.addRangeCheckedParam<Real>("fraction_floor", 0, "fraction_floor >= 0",
      "Lower bound on the phase fraction used in the shear mobility and transport speed, so a phase "
      "swept out of an open crack keeps a small mobility (cf. the relative-permeability floor). "
      "Zero requires a positive fraction.");
  p.addParam<MaterialPropertyName>("shear_viscosity",
      "Optional effective shear viscosity (e.g. fracture_flow_viscosity_w with an element-opening "
      "correction); defaults to the physical viscosity.");
  return p;
}

ReferenceEGBrinkmanTransport::ReferenceEGBrinkmanTransport(const InputParameters & p)
  : Material(p),
    _density(getADMaterialProperty<Real>("density")),
    _porosity(getADMaterialProperty<Real>("porosity")),
    _fraction(getADMaterialProperty<Real>("phase_fraction")),
    _J(getADMaterialProperty<Real>("fracture_J")),
    _drag(getADMaterialProperty<Real>("drag_weight")),
    _shear(getADMaterialProperty<Real>("shear_weight")),
    _kr(getADMaterialProperty<Real>("relative_permeability")),
    _log_sensitivity(getADMaterialProperty<Real>("log_mobility_sensitivity")),
    _negative_volume_flux(getADMaterialProperty<RealVectorValue>("negative_volume_flux")),
    _inverse(getADMaterialProperty<RankTwoTensor>("fracture_F_inverse")),
    _viscosity(getParam<Real>("viscosity")),
    _permeability(getParam<Real>("permeability")),
    _fraction_floor(getParam<Real>("fraction_floor")),
    _shear_viscosity(isParamValid("shear_viscosity") ? &getADMaterialProperty<Real>("shear_viscosity") : nullptr),
    _resistance(declareADProperty<RankTwoTensor>(getParam<std::string>("prefix") + "_resistance")),
    _mobility(declareADProperty<RankTwoTensor>(getParam<std::string>("prefix") + "_mobility")),
    _speed(declareProperty<RealVectorValue>(getParam<std::string>("prefix") + "_speed"))
{
}

void
ReferenceEGBrinkmanTransport::computeQpProperties()
{
  const ADReal fraction = _fraction_floor > 0 && _fraction[_qp] < _fraction_floor ?
      ADReal(_fraction_floor) : _fraction[_qp];
  if (!(fraction > 0 && _porosity[_qp] > 0 && _kr[_qp] > 0 &&
        _density[_qp] > 0 && _J[_qp] > 0 && _drag[_qp] >= 0 && _shear[_qp] >= 0 &&
        (_drag[_qp] > 0 || _shear[_qp] > 0)))
    mooseException("The intrinsic Brinkman EG scale needs positive phase storage, permeability and at least one active resistance.");
  const auto & inverse = _inverse[_qp];
  const Real h = _current_elem->hmin();
  ADRankTwoTensor reference_projector;
  for (unsigned i = 0; i < _current_elem->dim(); ++i)
    reference_projector(i, i) = 1.;
  const auto metric = inverse.transpose() * reference_projector * inverse / (h * h);
  const auto identity = ADRankTwoTensor::Identity();
  const auto symbol = identity * metric.trace() + metric / 3.;
  const ADReal drag = _viscosity * _drag[_qp] / (_permeability * _kr[_qp]);
  const ADReal shear_viscosity = _shear_viscosity ? (*_shear_viscosity)[_qp] : ADReal(_viscosity);
  _resistance[_qp] = identity * drag + symbol * (shear_viscosity * _shear[_qp] / fraction);
  const auto response = _resistance[_qp].inverse();
  _mobility[_qp] = inverse * response * inverse.transpose() * (_J[_qp] * _density[_qp]);
  const ADReal saturation = fraction / _porosity[_qp];
  const auto intrinsic_response = identity + response *
      (drag * (saturation * _log_sensitivity[_qp] - 1.));
  const auto relative_velocity = inverse.inverse() * (-_negative_volume_flux[_qp]) /
      (_J[_qp] * fraction);
  _speed[_qp] = MetaPhysicL::raw_value(inverse * intrinsic_response * relative_velocity);
}
