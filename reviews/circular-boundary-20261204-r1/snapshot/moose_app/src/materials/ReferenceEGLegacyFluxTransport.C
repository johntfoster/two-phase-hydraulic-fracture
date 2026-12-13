// SPDX-License-Identifier: Apache-2.0
#include "ReferenceEGLegacyFluxTransport.h"
#include "metaphysicl/raw_type.h"
registerMooseObject("FourPhaseFractureApp", ReferenceEGLegacyFluxTransport);
InputParameters ReferenceEGLegacyFluxTransport::validParams()
{
  auto p = Material::validParams();
  p.addClassDescription("Named legacy flux-gradient benchmark pressure scale using the flow operator's actual drag and apparent-viscosity shear coefficients.");
  for (auto name : {"density", "porosity", "drag_coefficient", "shear_coefficient",
                    "log_mobility_sensitivity", "negative_volume_flux"})
    p.addRequiredParam<MaterialPropertyName>(name, "Physical benchmark coefficient or reconstructed state.");
  p.addRequiredParam<std::string>("prefix", "Output property prefix.");
  p.addParam<MaterialPropertyName>("bulk_coefficient", "0", "Additional volumetric rate coefficient for the printed trace benchmark.");
  return p;
}
ReferenceEGLegacyFluxTransport::ReferenceEGLegacyFluxTransport(const InputParameters & p)
  : Material(p), _density(getADMaterialProperty<Real>("density")),
    _porosity(getADMaterialProperty<Real>("porosity")), _J(getADMaterialProperty<Real>("fracture_J")),
    _drag(getADMaterialProperty<Real>("drag_coefficient")),
    _shear(getADMaterialProperty<Real>("shear_coefficient")),
    _log_sensitivity(getADMaterialProperty<Real>("log_mobility_sensitivity")),
    _bulk(getADMaterialProperty<Real>("bulk_coefficient")),
    _negative_volume_flux(getADMaterialProperty<RealVectorValue>("negative_volume_flux")),
    _inverse(getADMaterialProperty<RankTwoTensor>("fracture_F_inverse")),
    _resistance(declareADProperty<RankTwoTensor>(getParam<std::string>("prefix") + "_resistance")),
    _mobility(declareADProperty<RankTwoTensor>(getParam<std::string>("prefix") + "_mobility")),
    _speed(declareProperty<RealVectorValue>(getParam<std::string>("prefix") + "_speed")) {}
void ReferenceEGLegacyFluxTransport::computeQpProperties()
{
  if (!(_density[_qp] > 0 && _porosity[_qp] > 0 && _J[_qp] > 0 &&
        _drag[_qp] >= 0 && _shear[_qp] >= 0 && _bulk[_qp] >= 0 && (_drag[_qp] > 0 || _shear[_qp] > 0)))
    mooseException("Legacy EG pressure scaling requires positive storage and an active drag or shear resistance.");
  const auto & inverse = _inverse[_qp];
  ADRankTwoTensor projector;
  for (unsigned i = 0; i < _current_elem->dim(); ++i) projector(i, i) = 1.;
  const Real h = _current_elem->hmin();
  const auto metric = inverse.transpose() * projector * inverse / (h * h);
  const auto identity = ADRankTwoTensor::Identity();
  _resistance[_qp] = identity * _drag[_qp] +
      (identity * metric.trace() + metric / 3.) * _shear[_qp];
  _resistance[_qp] += metric * _bulk[_qp];
  const auto response = _resistance[_qp].inverse();
  _mobility[_qp] = inverse * response * inverse.transpose() * (_J[_qp] * _density[_qp]);
  const auto flux = inverse.inverse() * (-_negative_volume_flux[_qp]) / _J[_qp];
  _speed[_qp] = MetaPhysicL::raw_value(inverse * response * flux *
      (_drag[_qp] * _log_sensitivity[_qp] / _porosity[_qp]));
}
