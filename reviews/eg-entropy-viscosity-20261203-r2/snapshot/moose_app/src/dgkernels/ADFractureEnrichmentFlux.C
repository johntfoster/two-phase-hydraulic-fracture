// SPDX-License-Identifier: Apache-2.0
#include "ADFractureEnrichmentFlux.h"

registerMooseObject("FourPhaseFractureApp", ADFractureEnrichmentFlux);

InputParameters
ADFractureEnrichmentFlux::validParams()
{
  auto params = ADDGKernel::validParams();
  params.addClassDescription("Conservative interior mass flux for a cellwise EG enrichment.");
  params.addRequiredParam<MaterialPropertyName>("negative_volume_flux",
                                                 "Negative reference relative volume flux.");
  params.addRequiredParam<MaterialPropertyName>("density", "Intrinsic phase density.");
  return params;
}

ADFractureEnrichmentFlux::ADFractureEnrichmentFlux(const InputParameters & parameters)
  : ADDGKernel(parameters),
    _negative_volume_flux(getADMaterialProperty<RealVectorValue>("negative_volume_flux")),
    _neighbor_volume_flux(getNeighborADMaterialProperty<RealVectorValue>(
        getParam<MaterialPropertyName>("negative_volume_flux"))),
    _density(getADMaterialProperty<Real>("density")),
    _neighbor_density(getNeighborADMaterialProperty<Real>(getParam<MaterialPropertyName>("density")))
{
}

ADReal
ADFractureEnrichmentFlux::computeQpResidual(Moose::DGResidualType type)
{
  const ADReal normal_flux =
      -0.5 * ((_negative_volume_flux[_qp] + _neighbor_volume_flux[_qp]) * _normals[_qp]);
  const ADReal mass_flux = normal_flux * (normal_flux >= 0 ? _density[_qp] : _neighbor_density[_qp]);
  if (type == Moose::Element)
    return mass_flux * _test[_i][_qp];
  return -mass_flux * _test_neighbor[_i][_qp];
}
