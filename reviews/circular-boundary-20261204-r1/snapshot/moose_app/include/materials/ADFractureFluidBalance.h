// SPDX-License-Identifier: Apache-2.0
#pragma once

#include "Material.h"
#include "RankTwoTensor.h"

class ADFractureFluidBalance : public Material
{
public:
  static InputParameters validParams();
  ADFractureFluidBalance(const InputParameters & parameters);

protected:
  void computeQpProperties() override;

  const bool _relative_volume_flux_form, _matched_flux_shear, _solid_velocity_from_displacement;
  const bool _printed_trace;
  const std::vector<const ADVariableValue *> _velocity, _solid_velocity, _velocity_rate;
  const std::vector<const ADVariableGradient *> _velocity_gradient, _solid_velocity_gradient;
  const ADVariableValue * const _mass;
  const ADMaterialProperty<Real> * const _mass_property;
  const ADVariableValue * const _fraction;
  const ADMaterialProperty<Real> * const _fraction_property;
  const ADVariableGradient * const _fraction_gradient;
  const ADMaterialProperty<RealVectorValue> * const _fraction_gradient_property;
  const ADVariableValue * const _pressure;
  const ADMaterialProperty<Real> * const _pressure_property;
  const ADVariableValue & _damage;
  const ADMaterialProperty<Real> & _drag_weight_property, & _shear_weight_property;
  const ADMaterialProperty<Real> & _jacobian;
  const ADMaterialProperty<RankTwoTensor> & _inverse_deformation;
  const ADMaterialProperty<Real> & _apparent_viscosity_stretch;
  const ADMaterialProperty<Real> * const _relative_permeability;
  const Real _viscosity, _permeability, _minimum_open_stretch;
  const unsigned int _wilson_landis_drag_exponent;
  const bool _include_inertia, _smooth_viscosity_scaling;
  const RealVectorValue _body_acceleration, _mean_pressure_gradient;
  ADMaterialProperty<RealVectorValue> & _mass_gradient_coefficient, & _volume_gradient_coefficient;
  ADMaterialProperty<Real> & _intrinsic_density;
  ADMaterialProperty<RealVectorValue> & _inertia_and_body;
  ADMaterialProperty<RankTwoTensor> & _viscous_piola;
  ADMaterialProperty<Real> & _viscous_dissipation;
  ADMaterialProperty<Real> & _flow_drag_coefficient, & _flow_shear_coefficient, & _effective_viscosity;
  ADMaterialProperty<Real> & _flow_bulk_coefficient;
  std::vector<ADMaterialProperty<Real> *> _momentum_local;
  std::vector<ADMaterialProperty<RealVectorValue> *> _momentum_gradient;
};
