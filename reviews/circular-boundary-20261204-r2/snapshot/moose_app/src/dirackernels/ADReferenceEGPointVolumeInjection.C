// SPDX-License-Identifier: Apache-2.0
#include "ADReferenceEGPointVolumeInjection.h"
#include "MooseMesh.h"

registerMooseObject("FourPhaseFractureApp", ADReferenceEGPointVolumeInjection);

InputParameters
ADReferenceEGPointVolumeInjection::validParams()
{
  auto params = ADDiracKernel::validParams();
  params.addClassDescription("Prescribed phase volume injection with intrinsic-density AD mass conversion.");
  params.addRequiredParam<UserObjectName>(
      "reference_mass_source", "Shared point location and reference-density mass-rate scale.");
  params.addRequiredParam<MaterialPropertyName>("density", "Intrinsic phase AD density.");
  params.addRequiredRangeCheckedParam<Real>(
      "reference_density", "reference_density > 0", "Reference intrinsic phase density.");
  return params;
}

ADReferenceEGPointVolumeInjection::ADReferenceEGPointVolumeInjection(const InputParameters & params)
  : ADDiracKernel(params),
    _reference_mass_source(getUserObject<ReferenceEGPointMassSource>("reference_mass_source")),
    _density(getADMaterialProperty<Real>("density")),
    _reference_density(getParam<Real>("reference_density"))
{
  if (getParam<bool>("use_displaced_mesh"))
    paramError("use_displaced_mesh", "The source point and tests use the reference mesh.");
}

void
ADReferenceEGPointVolumeInjection::addPoints()
{
  for (const auto id : _reference_mass_source.elementIDs())
    if (const auto * elem = _mesh.getMesh().query_elem_ptr(id))
      addPoint(elem, _reference_mass_source.point());
}

ADReal
ADReferenceEGPointVolumeInjection::computeQpResidual()
{
  return -_test[_i][_qp] * _reference_mass_source.massRate() *
         _reference_mass_source.weight(_current_elem->id()) * _density[_qp] /
         _reference_density;
}
