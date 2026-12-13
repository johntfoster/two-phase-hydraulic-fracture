// SPDX-License-Identifier: Apache-2.0
#include "ReferenceEGPointMassInjection.h"
#include "MooseMesh.h"
registerMooseObject("FourPhaseFractureApp", ReferenceEGPointMassInjection);
InputParameters ReferenceEGPointMassInjection::validParams()
{
  auto p = DiracKernel::validParams();
  p.addClassDescription("Phase point-mass injection using the same weighted traces and rate as the entropy detector.");
  p.addRequiredParam<UserObjectName>("source", "Shared reference point-mass source.");
  return p;
}
ReferenceEGPointMassInjection::ReferenceEGPointMassInjection(const InputParameters & p)
  : DiracKernel(p), _source(getUserObject<ReferenceEGPointMassSource>("source"))
{
  if (getParam<bool>("use_displaced_mesh"))
    paramError("use_displaced_mesh", "The injection point and mass rate use the reference mesh.");
}
void ReferenceEGPointMassInjection::addPoints()
{
  for (const auto id : _source.elementIDs())
    if (const auto * elem = _mesh.getMesh().query_elem_ptr(id))
      addPoint(elem, _source.point());
}
Real ReferenceEGPointMassInjection::computeQpResidual()
{
  return -_test[_i][_qp] * _source.massRate() * _source.weight(_current_elem->id());
}
