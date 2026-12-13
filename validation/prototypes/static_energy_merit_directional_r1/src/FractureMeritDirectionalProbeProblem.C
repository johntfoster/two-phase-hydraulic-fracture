// SPDX-License-Identifier: Apache-2.0
#include "FractureMeritDirectionalProbeProblem.h"
#include "NonlinearSystemBase.h"
#include "MooseVariableFieldBase.h"
#include "libmesh/nonlinear_implicit_system.h"
#include "libmesh/numeric_vector.h"
#include <fstream>
#include <iomanip>
#include <cmath>

registerMooseObject("FourPhaseFractureApp", FractureMeritDirectionalProbeProblem);

InputParameters
FractureMeritDirectionalProbeProblem::validParams()
{
  auto p = FractureProblem::validParams();
  p.addClassDescription("Compare a held-history merit derivative and damage row on a serial unit patch.");
  p.addRequiredParam<std::string>("probe_output", "CSV output file.");
  p.addRequiredParam<PostprocessorName>("probe_merit", "Reference merit integral executing on CUSTOM.");
  p.addRangeCheckedParam<Real>("probe_scale", 1., "probe_scale > 0", "Common energy and nonlinear row scale.");
  p.addParam<Real>("probe_offset", .02, "Interior damage increment from the fixed old field.");
  p.addParam<std::vector<Real>>("probe_steps", {1e-3, 1e-4, 1e-5}, "Positive difference steps.");
  return p;
}

FractureMeritDirectionalProbeProblem::FractureMeritDirectionalProbeProblem(const InputParameters & p)
  : FractureProblem(p),
    _output(getParam<std::string>("probe_output")),
    _merit(getParam<PostprocessorName>("probe_merit")),
    _scale(getParam<Real>("probe_scale")),
    _offset(getParam<Real>("probe_offset")),
    _steps(getParam<std::vector<Real>>("probe_steps"))
{
}

void
FractureMeritDirectionalProbeProblem::computeJacobianSys(NonlinearImplicitSystem & system,
                                                        const NumericVector<Number> & solution,
                                                        SparseMatrix<Number> &)
{
  auto & nonlinear = getNonlinearSystemBase(0);
  if (system.comm().size() != 1 || nonlinear.automaticScaling() ||
      system.n_vars() != 3 || !system.has_variable("d") ||
      !system.has_variable("ux") || !system.has_variable("uy"))
    mooseError("Directional merit diagnostic requires serial, uniformly scaled static rows.");
  for (const auto * variable : nonlinear.getVariables(0))
    if (variable->scalingFactor() != _scale)
      mooseError("Directional merit diagnostic row scale differs from energy scale.");
  const auto number = system.variable_number("d");
  dof_id_type selected = libMesh::invalid_uint;
  unsigned int matches = 0;
  for (const auto * node : system.get_mesh().local_node_ptr_range())
    if (node->n_dofs(system.number(), number) &&
        std::abs((*node)(0) - .5) < 1e-14 && std::abs((*node)(1) - .5) < 1e-14)
    {
      selected = node->dof_number(system.number(), number, 0);
      ++matches;
    }
  if (matches != 1)
    mooseError("Directional merit diagnostic requires exactly one interior damage node at (0.5,0.5).");
  auto trial = solution.clone();
  auto residual = solution.zero_clone();
  std::ofstream output(_output);
  if (!output)
    mooseError("Cannot open directional merit diagnostic output.");
  output << "perturbation,current_damage,scaled_merit,scaled_damage_row\n" << std::setprecision(17);
  const auto evaluate = [&](Real perturbation)
  {
    *trial = solution;
    trial->set(selected, solution(selected) + _offset + perturbation);
    trial->close();
    FEProblem::computeResidualSys(system, *trial, *residual);
    if (getFailNextSystemConvergenceCheck())
      mooseError("Directional merit diagnostic encountered an inadmissible field.");
    computeUserObjectByName(EXEC_CUSTOM, Moose::POST_AUX, _merit);
    const Real value = _scale * getPostprocessorValueByName(_merit);
    if (!std::isfinite(value))
      mooseError("Directional merit diagnostic found a nonfinite merit.");
    output << perturbation << ',' << (*trial)(selected) << ',' << value << ','
           << (*residual)(selected) << '\n';
  };
  evaluate(0.);
  for (const auto step : _steps)
  {
    if (!(step > 0.))
      mooseError("Directional merit diagnostic requires positive difference steps.");
    evaluate(step);
    evaluate(-step);
  }
  output.flush();
  if (!output)
    mooseError("Failed writing directional merit diagnostic.");
  mooseError("STATIC_MERIT_DIRECTIONAL_PROBE_COMPLETE: diagnostic termination; no Newton update performed.");
}
