// SPDX-License-Identifier: Apache-2.0
#include "FracturePositivityDamper.h"

#include "FEProblemBase.h"
#include "SystemBase.h"
#include "libmesh/dof_map.h"
#include "libmesh/elem.h"
#include "libmesh/mesh_base.h"
#include "libmesh/numeric_vector.h"
#include "libmesh/system.h"

#include <limits>

registerMooseObject("FourPhaseFractureApp", FracturePositivityDamper);

InputParameters
FracturePositivityDamper::validParams()
{
  auto params = GeneralDamper::validParams();
  params.addClassDescription("Limits a Newton trial to positive first-order phase fields.");
  params.addRequiredParam<std::vector<NonlinearVariableName>>(
      "positive_variables", "First-order Lagrange or L2 Lagrange fields with positive coefficients.");
  params.addParam<std::vector<Real>>(
      "upper_bounds", "Positive upper coefficient bounds in positive_variables order.");
  params.addParam<NonlinearVariableName>("saturation", "Continuous first-order saturation.");
  params.addParam<NonlinearVariableName>("saturation_enrichment", "Constant element saturation increment.");
  params.addRangeCheckedParam<Real>(
      "retained_fraction", 0.01, "retained_fraction > 0 & retained_fraction < 1",
      "Minimum fraction of each previous Newton coefficient retained in the trial.");
  return params;
}

FracturePositivityDamper::FracturePositivityDamper(const InputParameters & parameters)
  : GeneralDamper(parameters), _retained_fraction(getParam<Real>("retained_fraction"))
{
  const auto & system = _sys.system();
  const auto & names = getParam<std::vector<NonlinearVariableName>>("positive_variables");
  const auto * bounds = isParamValid("upper_bounds") ? &getParam<std::vector<Real>>("upper_bounds") : nullptr;
  if (bounds && bounds->size() != names.size())
    paramError("upper_bounds", "Supply one upper bound for each positive variable.");
  for (std::size_t field = 0; field < names.size(); ++field)
  {
    const auto & name = names[field];
    if (!system.has_variable(name))
      paramError("positive_variables", name, " is absent from the nonlinear system.");
    const auto index = system.variable_number(name);
    const auto type = system.variable_type(index);
    if (type.order != FIRST || (type.family != LAGRANGE && type.family != L2_LAGRANGE))
      paramError("positive_variables", name, " must use first-order Lagrange or L2 Lagrange.");
    const Real upper = bounds ? (*bounds)[field] : std::numeric_limits<Real>::infinity();
    if (bounds && !(upper > 0 && upper < std::numeric_limits<Real>::infinity()))
      paramError("upper_bounds", "Bounds must be finite and positive.");
    _variables.emplace_back(index, upper);
  }
  if (isParamValid("saturation") != isParamValid("saturation_enrichment"))
    paramError("saturation", "Supply both enriched Galerkin saturation variables.");
  if (isParamValid("saturation"))
  {
    const auto & continuous = getParam<NonlinearVariableName>("saturation");
    const auto & enrichment = getParam<NonlinearVariableName>("saturation_enrichment");
    if (!system.has_variable(continuous) || !system.has_variable(enrichment))
      paramError("saturation", "Both saturation variables must belong to the nonlinear system.");
    const auto continuous_id = system.variable_number(continuous);
    const auto enrichment_id = system.variable_number(enrichment);
    const auto continuous_type = system.variable_type(continuous_id);
    const auto enrichment_type = system.variable_type(enrichment_id);
    if (continuous_type.order != FIRST || continuous_type.family != LAGRANGE ||
        enrichment_type.order != CONSTANT || enrichment_type.family != MONOMIAL)
      paramError("saturation", "Use first-order Lagrange and constant monomial saturation fields.");
    _saturation_variables.emplace(continuous_id, enrichment_id);
  }
}

Real
FracturePositivityDamper::computeDamping(const NumericVector<Number> & solution,
                                       const NumericVector<Number> & update)
{
  const auto & system = _sys.system();
  Real damping = 1.0;
  std::vector<dof_id_type> dofs;
  for (const auto & [variable, upper] : _variables)
  {
    dofs.clear();
    system.get_dof_map().local_variable_indices(dofs, system.get_mesh(), variable);
    for (const auto dof : dofs)
    {
      // The trial and its decrement sum to the previous coefficient.
      const Real decrement = update(dof);
      const Real previous = solution(dof) + decrement;
      if (!(previous > 0))
      {
        _sys.feProblem().setException(
            "Nonpositive previous Newton coefficient in " + system.variable_name(variable) +
            " at degree of freedom " + std::to_string(dof) + ".");
        return 0;
      }
      if (!(previous < upper))
      {
        _sys.feProblem().setException(
            "Previous Newton coefficient reached its upper bound in " +
            system.variable_name(variable) + " at degree of freedom " + std::to_string(dof) + ".");
        return 0;
      }
      if (decrement > 0)
        damping = std::min(damping, (1 - _retained_fraction) * previous / decrement);
      else if (decrement < 0)
        damping = std::min(damping, (1 - _retained_fraction) * (upper - previous) / -decrement);
    }
  }
  if (_saturation_variables)
  {
    const auto [continuous, enrichment] = *_saturation_variables;
    const auto & map = system.get_dof_map();
    std::vector<dof_id_type> enrichment_dof;
    for (const auto * element : system.get_mesh().active_local_element_ptr_range())
    {
      map.dof_indices(element, dofs, continuous);
      map.dof_indices(element, enrichment_dof, enrichment);
      if (dofs.empty() && enrichment_dof.empty())
        continue;
      if (dofs.size() != element->n_vertices() || enrichment_dof.size() != 1)
        mooseError("The saturation limiter requires one continuous coefficient per vertex "
                   "and one enrichment per cell.");
      for (const auto dof : dofs)
      {
        const Real decrement = update(dof) + update(enrichment_dof.front());
        const Real previous = solution(dof) + solution(enrichment_dof.front()) + decrement;
        if (!(previous > 0 && previous < 1))
        {
          _sys.feProblem().setException("Previous Newton saturation is outside (0, 1) in element " +
                                      std::to_string(element->id()) + ".");
          return 0;
        }
        if (decrement > 0)
          damping = std::min(damping, (1 - _retained_fraction) * previous / decrement);
        else if (decrement < 0)
          damping = std::min(damping, (1 - _retained_fraction) * (1 - previous) / -decrement);
      }
    }
  }
  return damping;
}
