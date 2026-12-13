// SPDX-License-Identifier: Apache-2.0
#include "FractureResidualExportProblem.h"
#include "libmesh/nonlinear_implicit_system.h"
#include "libmesh/numeric_vector.h"
#include <fstream>
#include <iomanip>

registerMooseObject("FourPhaseFractureApp", FractureResidualExportProblem);

InputParameters
FractureResidualExportProblem::validParams()
{
  auto p = FractureProblem::validParams();
  p.addClassDescription("Exports initial assembled nodal residuals and terminates before a Newton update.");
  p.addRequiredParam<std::vector<NonlinearVariableName>>("export_variables", "Nodal nonlinear variable rows to export.");
  p.addRequiredParam<std::string>("export_prefix", "CSV path prefix, followed by variable and rank.");
  return p;
}

FractureResidualExportProblem::FractureResidualExportProblem(const InputParameters & p)
  : FractureProblem(p),
    _export_variables(getParam<std::vector<NonlinearVariableName>>("export_variables")),
    _export_prefix(getParam<std::string>("export_prefix"))
{
  if (_export_variables.empty() || _export_prefix.empty())
    paramError("export_variables", "Supply variable rows and a nonempty output prefix.");
}

void
FractureResidualExportProblem::computeJacobianSys(NonlinearImplicitSystem & system,
                                                 const NumericVector<Number> & solution,
                                                 SparseMatrix<Number> &)
{
  if (_exporting)
    mooseError("Saved-state residual export cannot be entered recursively.");
  _exporting = true;
  auto residual = solution.zero_clone();
  FEProblem::computeResidualSys(system, solution, *residual);
  if (getFailNextSystemConvergenceCheck())
    mooseError("Saved-state residual export encountered an inadmissible base state.");
  for (const auto & name : _export_variables)
  {
    if (!system.has_variable(name))
      paramError("export_variables", "Unknown nonlinear variable ", name);
    const auto variable = system.variable_number(name);
    std::ofstream output(_export_prefix + "." + name + "." +
                         std::to_string(system.comm().rank()) + ".csv");
    if (!output)
      mooseError("Cannot open saved-state residual output for ", name);
    output << "node_id,dof,x,y,z,solution,residual\n" << std::setprecision(17);
    for (const auto * node : system.get_mesh().local_node_ptr_range())
      if (node->n_dofs(system.number(), variable))
      {
        const auto dof = node->dof_number(system.number(), variable, 0);
        if (dof >= residual->first_local_index() && dof < residual->last_local_index())
          output << node->id() << ',' << dof << ',' << (*node)(0) << ',' << (*node)(1)
                 << ',' << (*node)(2) << ',' << solution(dof) << ',' << (*residual)(dof) << '\n';
      }
    output.flush();
    if (!output)
      mooseError("Failed writing saved-state residual output for ", name);
  }
  mooseError("SAVED_STATE_RESIDUAL_EXPORT_COMPLETE: diagnostic termination; no Newton update performed.");
}
