// SPDX-License-Identifier: Apache-2.0
#include "ADFractureOpenMassFlux.h"

registerMooseObject("FourPhaseFractureApp", ADFractureOpenMassFlux);

InputParameters
ADFractureOpenMassFlux::validParams()
{
  auto params = ADIntegratedBC::validParams();
  params.addClassDescription(
      "Retains the outward advective mass flux on an open solid-reference surface.");
  params.addRequiredParam<MaterialPropertyName>(
      "mass_gradient", "Negative reference mass flux used in the volume mass equation.");
  return params;
}

ADFractureOpenMassFlux::ADFractureOpenMassFlux(const InputParameters & parameters)
  : ADIntegratedBC(parameters),
    _negative_mass_flux(getADMaterialProperty<RealVectorValue>("mass_gradient"))
{
  if (getParam<bool>("use_displaced_mesh"))
    paramError("use_displaced_mesh", "The mass flux is already in the reference configuration.");
}

ADReal
ADFractureOpenMassFlux::computeQpResidual()
{
  return -_test[_i][_qp] * (_negative_mass_flux[_qp] * _normals[_qp]);
}
