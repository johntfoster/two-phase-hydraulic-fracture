// SPDX-License-Identifier: Apache-2.0
#include "FractureBoundedLateJacobianProbeProblem.h"
#include "libmesh/dof_map.h"
#include "libmesh/nonlinear_implicit_system.h"
#include "libmesh/numeric_vector.h"
#include "libmesh/sparse_matrix.h"
#include <cmath>
#include <algorithm>
#include <fstream>
#include <iomanip>
#include <sstream>

registerMooseObject("FourPhaseFractureApp", FractureBoundedLateJacobianProbeProblem);

InputParameters
FractureBoundedLateJacobianProbeProblem::validParams()
{
  auto p = FractureProblem::validParams();
  p.addClassDescription("Compares selected late-state AD actions using optional coefficient-bounded directions, then terminates.");
  p.addRequiredParam<std::vector<NonlinearVariableName>>("probe_variables", "Variable blocks to perturb independently.");
  p.addRequiredParam<std::vector<Real>>("probe_steps", "Positive absolute coefficient increments.");
  p.addParam<bool>("probe_row_blocks", false, "Report action and error norms separately for every residual variable.");
  p.addParam<std::string>("probe_direction_output", "", "Optional CSV prefix for normalized nodal directions; variable and rank suffixes are appended.");
  p.addParam<std::vector<NonlinearVariableName>>("probe_bounded_variables", {}, "Variables whose direction holds endpoints fixed.");
  p.addParam<Real>("probe_lower_bound", 0, "Lower coefficient bound.");
  p.addParam<Real>("probe_upper_bound", 1, "Upper coefficient bound.");
  p.addRangeCheckedParam<unsigned int>("probe_jacobian_number", 1,
      "probe_jacobian_number > 0", "One-based Jacobian call to diagnose.");
  return p;
}

FractureBoundedLateJacobianProbeProblem::FractureBoundedLateJacobianProbeProblem(const InputParameters & p)
  : FractureProblem(p),
    _probe_variables(getParam<std::vector<NonlinearVariableName>>("probe_variables")),
    _probe_steps(getParam<std::vector<Real>>("probe_steps")),
    _probe_row_blocks(getParam<bool>("probe_row_blocks")),
    _probe_direction_output(getParam<std::string>("probe_direction_output")),
    _bounded_variables(getParam<std::vector<NonlinearVariableName>>("probe_bounded_variables")),
    _lower(getParam<Real>("probe_lower_bound")),
    _upper(getParam<Real>("probe_upper_bound")),
    _requested_jacobian(getParam<unsigned int>("probe_jacobian_number"))
{
  if (!(std::isfinite(_lower) && std::isfinite(_upper) && _upper > _lower))
    paramError("probe_upper_bound", "Require finite ordered coefficient bounds.");
  if (_probe_variables.empty() || _probe_steps.empty())
    paramError("probe_variables", "Supply variable blocks and increments.");
  for (const auto h : _probe_steps)
    if (!(h > 0 && std::isfinite(h)))
      paramError("probe_steps", "Every increment must be finite and positive.");
}

void
FractureBoundedLateJacobianProbeProblem::computeJacobianSys(NonlinearImplicitSystem & system,
                                                const NumericVector<Number> & solution,
                                                SparseMatrix<Number> & jacobian)
{
  ++_jacobian_calls;
  FractureProblem::computeJacobianSys(system, solution, jacobian);
  if (_jacobian_calls < _requested_jacobian)
    return;
  mooseInfo("LATE_JACOBIAN_TRIGGER jacobian_call=", _jacobian_calls);
  if (_probing || getFailNextSystemConvergenceCheck())
    mooseError("Jacobian probe cannot proceed after a nested call or failed base assembly.");
  _probing = true;
  auto base = solution.clone();
  auto direction = solution.zero_clone();
  auto trial = solution.clone();
  auto plus = solution.zero_clone();
  auto minus = solution.zero_clone();
  auto action = solution.zero_clone();
  auto difference = solution.zero_clone();
  std::ostringstream report;
  for (const auto & name : _probe_variables)
  {
    if (!system.has_variable(name))
      paramError("probe_variables", "Unknown variable ", name);
    std::vector<dof_id_type> indices;
    system.get_dof_map().local_variable_indices(indices, system.get_mesh(), system.variable_number(name));
    const bool bounded = std::find(_bounded_variables.begin(), _bounded_variables.end(), name) != _bounded_variables.end();
    direction->zero();
    for (const auto i : indices)
    {
      const Real value = (*base)(i);
      if (bounded && !(value >= _lower && value <= _upper))
        mooseError("Bounded diagnostic base coefficient outside interval: ", name);
      const Real weight = bounded ? (value-_lower)*(_upper-value) : 1;
      direction->set(i, weight*std::sin(0.73*(static_cast<Real>(i)+1)));
    }
    direction->close();
    const Real norm = direction->linfty_norm();
    if (!(norm > 0))
      mooseError("Empty Jacobian probe direction for ", name);
    direction->scale(1/norm);
    if (!_probe_direction_output.empty())
    {
      std::ofstream output(_probe_direction_output + "." + name + "." +
                           std::to_string(system.comm().rank()) + ".csv");
      if (!output)
        mooseError("Cannot open Jacobian direction output for ", name);
      output << "node_id,dof,x,y,z,direction\n" << std::setprecision(17);
      const auto variable = system.variable_number(name);
      for (const auto * node : system.get_mesh().local_node_ptr_range())
        if (node->n_dofs(system.number(), variable))
        {
          const auto dof = node->dof_number(system.number(), variable, 0);
          if (dof >= direction->first_local_index() && dof < direction->last_local_index())
            output << node->id() << ',' << dof << ',' << (*node)(0) << ',' << (*node)(1)
                   << ',' << (*node)(2) << ',' << (*direction)(dof) << '\n';
        }
      output.flush();
      if (!output)
        mooseError("Failed writing Jacobian direction output for ", name);
    }
    if (bounded)
    {
      Real max_relative_increment = 0;
      for (const auto i : indices)
      {
        const Real value = (*base)(i), magnitude = std::abs((*direction)(i));
        if (magnitude > 0)
          max_relative_increment = std::max(max_relative_increment,
              magnitude/std::min(value-_lower, _upper-value));
      }
      system.comm().max(max_relative_increment);
      for (const auto h : _probe_steps)
        if (!(h*max_relative_increment < 1))
          mooseError("Bounded diagnostic step crosses a coefficient bound: ", name, " step ", h);
      report << "JACOBIAN_BOUND variable=" << name << " maximum_relative_increment="
             << std::setprecision(17) << max_relative_increment << "\n";
    }
    jacobian.vector_mult(*action, *direction);
    const Real action_norm = action->l2_norm();
    for (const auto h : _probe_steps)
    {
      *trial = *base;
      trial->add(h, *direction);
      FEProblem::computeResidualSys(system, *trial, *plus);
      if (getFailNextSystemConvergenceCheck())
        mooseError("Jacobian probe positive perturbation left the residual domain: ", name, " increment ", h);
      *trial = *base;
      trial->add(-h, *direction);
      FEProblem::computeResidualSys(system, *trial, *minus);
      if (getFailNextSystemConvergenceCheck())
        mooseError("Jacobian probe negative perturbation left the residual domain: ", name, " increment ", h);
      *difference = *plus;
      difference->add(-1, *minus);
      difference->scale(1/(2*h));
      const Real fd_norm = difference->l2_norm();
      difference->add(-1, *action);
      const Real error = difference->l2_norm();
      report << std::setprecision(17) << "JACOBIAN_ACTION variable=" << name
               << " step=" << h << " action_norm=" << action_norm
               << " fd_norm=" << fd_norm << " error_norm=" << error
               << " relative_error=" << error/std::max(action_norm, Real(1e-30)) << "\n";
      if (_probe_row_blocks)
      {
        Real all_action_squared = 0, all_error_squared = 0;
        for (unsigned int row = 0; row < system.n_vars(); ++row)
        {
          std::vector<dof_id_type> row_indices;
          system.get_dof_map().local_variable_indices(row_indices, system.get_mesh(), row);
          Real action_squared = 0, error_squared = 0;
          for (const auto i : row_indices)
          {
            action_squared += (*action)(i)*(*action)(i);
            error_squared += (*difference)(i)*(*difference)(i);
          }
          system.comm().sum(action_squared);
          system.comm().sum(error_squared);
          all_action_squared += action_squared;
          all_error_squared += error_squared;
          report << "JACOBIAN_ROW column=" << name << " row=" << system.variable_name(row)
                 << " step=" << h << " action_norm=" << std::sqrt(action_squared)
                 << " error_norm=" << std::sqrt(error_squared) << "\n";
        }
        report << "JACOBIAN_ROW_SUM column=" << name << " step=" << h
               << " action_norm=" << std::sqrt(all_action_squared)
               << " error_norm=" << std::sqrt(all_error_squared) << "\n";
      }
    }
  }
  FEProblem::computeResidualSys(system, *base, *plus);
  if (getFailNextSystemConvergenceCheck())
    mooseError("Jacobian probe failed to restore its base residual.");
  mooseError(report.str(), "JACOBIAN_ACTION_PROBE_COMPLETE: diagnostic termination; no physical solve performed.");
}
