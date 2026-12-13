// SPDX-License-Identifier: Apache-2.0
#include "ReferenceEGPointMassSource.h"
#include "SubProblem.h"
#include "MooseMesh.h"
#include "Function.h"
#include "libmesh/elem.h"
#include <algorithm>
#include <limits>
registerMooseObject("FourPhaseFractureApp", ReferenceEGPointMassSource);
InputParameters ReferenceEGPointMassSource::validParams()
{
  auto p = GeneralUserObject::validParams();
  p.addClassDescription("Shared reference point-source location and rate for phase mass rows and the entropy detector.");
  p.addRequiredParam<Point>("point", "Reference injection point.");
  p.addRequiredParam<FunctionName>("function", "Prescribed phase mass rate.");
  return p;
}
ReferenceEGPointMassSource::ReferenceEGPointMassSource(const InputParameters & p)
  : GeneralUserObject(p), _point(getParam<Point>("point")), _function(getFunction("function")),
    _element(std::numeric_limits<dof_id_type>::max()) {}
void ReferenceEGPointMassSource::initialSetup() { locate(); }
void ReferenceEGPointMassSource::meshChanged() { locate(); }
void ReferenceEGPointMassSource::locate()
{
  _element = std::numeric_limits<dof_id_type>::max();
  for (const auto * elem : _subproblem.mesh().getMesh().active_local_element_ptr_range())
    if (elem->contains_point(_point))
      _element = std::min(_element, elem->id());
  _communicator.min(_element);
  if (_element == std::numeric_limits<dof_id_type>::max())
    mooseError("Reference phase injection point lies outside the active mesh: ", _point);
}
Real ReferenceEGPointMassSource::massRate() const { return _function.value(_t, _point); }
