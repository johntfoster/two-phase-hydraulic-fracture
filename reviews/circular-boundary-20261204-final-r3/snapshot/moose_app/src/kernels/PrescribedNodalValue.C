// SPDX-License-Identifier: Apache-2.0
#include "PrescribedNodalValue.h"

#include "Assembly.h"
#include "Function.h"
#include "MooseMesh.h"
#include "SystemBase.h"
#include "libmesh/node.h"
#include "libmesh/numeric_vector.h"

#include <set>

registerMooseObject("FourPhaseFractureApp", PrescribedNodalValue);

InputParameters
PrescribedNodalValue::validParams()
{
  auto params = NodalScalarKernel::validParams();
  params.addClassDescription("Uses a scalar equation to prescribe a field value at one node.");
  params.addRequiredCoupledVar("field", "Nodal field to constrain.");
  params.addRequiredParam<FunctionName>("target", "Target field value as a function of time.");
  return params;
}

PrescribedNodalValue::PrescribedNodalValue(const InputParameters & parameters)
  : NodalScalarKernel(parameters),
    _field_number(coupled("field")),
    _target(getFunction("target"))
{
  std::set<dof_id_type> control_nodes(_node_ids.begin(), _node_ids.end());
  _communicator.set_union(control_nodes);
  if (control_nodes.size() != 1)
    paramError("boundary", "The control requires exactly one node.");
  _node_ids.assign(control_nodes.begin(), control_nodes.end());
  if (_var.order() != 1)
    paramError("variable", "Use a scalar variable of order FIRST.");
}

void
PrescribedNodalValue::reinit()
{
  NodalScalarKernel::reinit();
  const auto * node = _mesh.queryNodePtr(_node_ids.front());
  dof_id_type owned_dof = 0;
  _field_value = 0.;
  if (node && node->processor_id() == _communicator.rank() &&
      node->n_dofs(_sys.number(), _field_number) == 1)
  {
    const auto dof = node->dof_number(_sys.number(), _field_number, 0);
    owned_dof = dof + 1;
    _field_value = (*_sys.currentSolution())(dof);
  }
  _communicator.max(owned_dof);
  if (!owned_dof)
    mooseError("The control node must have one degree of freedom for the coupled nonlinear field.");
  _field_dof = owned_dof - 1;
  _communicator.sum(_field_value);
}

void
PrescribedNodalValue::computeResidual()
{
  prepareVectorTag(_assembly, _var.number());
  _local_re(0) = _field_value - _target.value(_t, Point());
  assignTaggedLocalResidual();
}

void
PrescribedNodalValue::computeJacobian()
{
  prepareMatrixTag(_assembly, _var.number(), _var.number());
  _local_ke(0, 0) = 0.;
  assignTaggedLocalMatrix();

  // The scalar row owner may differ from the owner of the control node.
  addJacobianElement(_assembly, 1., _var.dofIndices().front(), _field_dof, _var.scalingFactor());
}
