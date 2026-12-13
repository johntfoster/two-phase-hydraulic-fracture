// SPDX-License-Identifier: Apache-2.0
#pragma once
#include "Material.h"
#include "RankTwoTensor.h"
#include <array>

// Sole active constituent material: reference-model damage extension.
class ADReferenceDamageEnergy : public Material
{
public:
  static InputParameters validParams();
  ADReferenceDamageEnergy(const InputParameters & parameters);
protected:
  void initialSetup() override;
  void initQpStatefulProperties() override;
  void computeQpProperties() override;
  const std::vector<const ADVariableGradient *> _u_gradient;
  std::vector<const ADVariableSecond *> _u_hessian;
  const ADVariableValue & _d;
  const ADVariableGradient & _d_gradient;
  const ADVariableSecond & _d_hessian;
  const ADVariableValue & _pw, & _pw_enrichment, & _sg, & _sg_enrichment;
  const ADVariableGradient & _pw_gradient, & _pw_enrichment_gradient;
  const ADVariableGradient & _sg_gradient, & _sg_enrichment_gradient;
  std::array<const ADVariableValue *, 2> _mass{};
  std::array<const ADVariableGradient *, 2> _mass_gradient{};
  const std::vector<Real> _G, _K, _Ks, _phi0, _rho0, _fluid_bulk, _Gc, _ell, _shape;
  const Real _capillary_offset, _capillary_curvature;
  ADMaterialProperty<Real> & _J;
  ADMaterialProperty<RankTwoTensor> & _Finv, & _P;
  ADMaterialProperty<Real> & _energy, & _damage_force;
  ADMaterialProperty<RealVectorValue> & _microstress;
  ADMaterialProperty<Real> & _gas_fraction, & _water_fraction, & _gas_mass, & _water_mass;
  const MaterialProperty<Real> & _old_gas_mass, & _old_water_mass;
  ADMaterialProperty<Real> & _gas_rate, & _water_rate, & _pE, & _pg, & _pw_property;
  ADMaterialProperty<RealVectorValue> & _gas_gradient, & _water_gradient;
  ADMaterialProperty<Real> & _drag_weight, & _shear_weight;
  std::array<ADMaterialProperty<Real> *, 2> _solid_fraction{}, _mineral_volume{}, _solid_mass{};
  std::array<ADMaterialProperty<Real> *, 9> _piola_components{};
  MaterialProperty<RankTwoTensor> & _storage_u_gradient;
  const MaterialProperty<RankTwoTensor> & _old_storage_u_gradient;
  MaterialProperty<RealVectorValue> & _storage_damage_gradient;
  const MaterialProperty<RealVectorValue> & _old_storage_damage_gradient;
  // Damage, continuous/enriched pressure and continuous/enriched saturation.
  std::array<MaterialProperty<Real> *, 5> _storage_values{};
  std::array<const MaterialProperty<Real> *, 5> _old_storage_values{};
  std::array<MaterialProperty<Real> *, 2> _storage_log_mineral{};
  std::array<const MaterialProperty<Real> *, 2> _old_storage_log_mineral{}, _old_solid_mass{};
  bool _initializing_storage = false;
};
