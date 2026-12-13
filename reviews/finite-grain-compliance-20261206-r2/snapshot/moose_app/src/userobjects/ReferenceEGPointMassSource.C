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
  p.addClassDescription("Shared weighted reference point traces and rate for phase mass rows and the entropy detector.");
  p.addRequiredParam<Point>("point", "Reference injection point.");
  p.addRequiredParam<FunctionName>("function", "Prescribed phase mass rate.");
  p.addParam<MooseEnum>("point_trace", MooseEnum("arithmetic legacy_single_owner", "arithmetic"),
                        "Average containing-cell traces, or preserve the named minimum-identifier legacy trace.");
  return p;
}
ReferenceEGPointMassSource::ReferenceEGPointMassSource(const InputParameters & p)
  : GeneralUserObject(p), _point(getParam<Point>("point")), _function(getFunction("function")),
    _average_trace(getParam<MooseEnum>("point_trace") == "arithmetic"),
    _element(std::numeric_limits<dof_id_type>::max()) {}
void ReferenceEGPointMassSource::initialSetup() { locate(); }
void ReferenceEGPointMassSource::meshChanged() { locate(); }
void ReferenceEGPointMassSource::locate()
{
  _elements.clear();
  for (const auto * elem : _subproblem.mesh().getMesh().active_local_element_ptr_range())
    // The point source acts on volume cells; multiplier faces carry no mass.
    if (elem->dim() == _subproblem.mesh().dimension() && elem->contains_point(_point))
      _elements.push_back(elem->id());
  _communicator.allgather(_elements);
  std::sort(_elements.begin(), _elements.end());
  _elements.erase(std::unique(_elements.begin(), _elements.end()), _elements.end());
  if (_elements.empty())
    mooseError("Reference phase injection point lies outside the active mesh: ", _point);
  if (!_average_trace)
    _elements.resize(1);
  _element = _elements.front();
}
Real ReferenceEGPointMassSource::weight(dof_id_type element) const
{
  return std::binary_search(_elements.begin(), _elements.end(), element)
             ? 1. / _elements.size() : 0.;
}
Real ReferenceEGPointMassSource::massRate() const { return _function.value(_t, _point); }
