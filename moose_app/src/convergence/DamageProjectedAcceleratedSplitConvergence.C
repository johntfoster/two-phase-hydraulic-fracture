// SPDX-License-Identifier: Apache-2.0
#include "DamageProjectedAcceleratedSplitConvergence.h"
#include "FEProblemBase.h"
#include "NonlinearSystemBase.h"
#include "libmesh/petsc_vector.h"
#include "libmesh/mesh_base.h"
#include "libmesh/node.h"
#include "libmesh/system.h"
#include <petscsnes.h>
#include <algorithm>
#include <cmath>
#include <complex>

registerMooseObject("FourPhaseFractureApp", DamageProjectedAcceleratedSplitConvergence);

InputParameters
DamageProjectedAcceleratedSplitConvergence::validParams()
{
  auto p = FlowMechanicsSplitConvergence::validParams();
  p.addRangeCheckedParam<Real>("minimum_relaxation", 0.1, "minimum_relaxation > 0 & minimum_relaxation <= 1", "Lower Aitken bound");
  p.addRangeCheckedParam<Real>("maximum_relaxation", 4., "maximum_relaxation >= 1", "Upper Aitken bound");
  p.addRequiredParam<NonlinearSystemName>("damage_system", "System containing the bounded damage field");
  p.addParam<VariableName>("damage_variable", "d", "Nodal damage with old-value lower bound and unit upper bound");
  p.addRangeCheckedParam<Real>("active_bound_tolerance", 1e-8, "active_bound_tolerance >= 0", "Same active-bound tolerance as the independent damage audit");
  p.addClassDescription("Accelerates the outer split with original-residual and VI-bound safeguards.");
  return p;
}

DamageProjectedAcceleratedSplitConvergence::DamageProjectedAcceleratedSplitConvergence(const InputParameters & p)
  : FlowMechanicsSplitConvergence(p)
{
}

void
DamageProjectedAcceleratedSplitConvergence::saveIterate()
{
  for (unsigned int i = 0; i < _problem.numNonlinearSystems(); ++i)
  {
    auto & sys = _problem.getNonlinearSystemBase(i);
    auto & lag = sys.getVector(_problem.getVectorTagID(getParam<TagName>("tag")));
    lag = *sys.currentSolution();
    lag.close();
  }
}

void
DamageProjectedAcceleratedSplitConvergence::projectDamage(libMesh::NumericVector<Number> & state)
{
  auto & sys = _problem.getNonlinearSystemBase(
      _problem.solverSysNum(getParam<NonlinearSystemName>("damage_system")));
  const auto var = sys.system().variable_number(getParam<VariableName>("damage_variable"));
  const auto & lower = sys.solutionOld();
  for (const auto * node : sys.system().get_mesh().local_node_ptr_range())
    if (node->n_dofs(sys.number(), var))
    {
      const auto dof = node->dof_number(sys.number(), var, 0);
      if (dof >= state.first_local_index() && dof < state.last_local_index())
        state.set(dof, std::clamp(std::real(state(dof)), std::real(lower(dof)), 1.));
    }
  state.close();
}

Real
DamageProjectedAcceleratedSplitConvergence::originalNorm()
{
  saveIterate();
  const auto damage_system = _problem.solverSysNum(getParam<NonlinearSystemName>("damage_system"));
  Real sum = 0.;
  for (unsigned int i = 0; i < _problem.numNonlinearSystems(); ++i)
  {
    auto & sys = _problem.getNonlinearSystemBase(i);
    const Real raw_norm = _problem.computeResidualL2Norm(sys);
    Real norm = raw_norm;
    if (i == damage_system)
    {
      const auto var = sys.system().variable_number(getParam<VariableName>("damage_variable"));
      const auto & x = *sys.currentSolution();
      const auto & lower = sys.solutionOld();
      auto residual = sys.RHS().clone();
      Real violation = 0., raw_damage = 0., projected_damage = 0.;
      for (const auto * node : sys.system().get_mesh().local_node_ptr_range())
        if (node->n_dofs(sys.number(), var))
        {
          const auto dof = node->dof_number(sys.number(), var, 0);
          if (dof < residual->first_local_index() || dof >= residual->last_local_index())
            continue;
          const Real value = std::real(x(dof)), lo = std::real(lower(dof));
          const Real r = std::real((*residual)(dof));
          violation = std::max({violation, lo - value, value - 1.});
          raw_damage += r*r;
          const Real tolerance = getParam<Real>("active_bound_tolerance");
          if ((value <= lo + tolerance && r > 0.) || (value >= 1. - tolerance && r < 0.))
            residual->set(dof, 0.);
          else
            projected_damage += r*r;
        }
      residual->close();
      _problem.comm().max(violation);
      _problem.comm().sum(raw_damage);
      _problem.comm().sum(projected_damage);
      norm = residual->l2_norm();
      if (violation > 32*std::numeric_limits<Real>::epsilon())
        norm = std::numeric_limits<Real>::infinity();
      const char * snes_type = nullptr;
      LibmeshPetscCall(SNESGetType(sys.getSNES(), &snes_type));
      _console << "Split damage projection raw = " << std::sqrt(raw_damage)
               << " inactive = " << std::sqrt(projected_damage)
               << " bounds violation = " << violation
               << " post-solve SNES type = " << (snes_type ? snes_type : "unset") << std::endl;
    }
    _console << "Split original residual " << sys.name() << " raw = " << raw_norm
             << " projected = " << norm << std::endl;
    if (!std::isfinite(norm) || _problem.getFailNextSystemConvergenceCheck())
      return std::numeric_limits<Real>::infinity();
    sum += norm*norm;
  }
  return std::sqrt(sum);
}

Convergence::MooseConvergenceStatus
DamageProjectedAcceleratedSplitConvergence::checkConvergenceInner(unsigned int iter)
{
  const bool same_time = _last_step == _t_step && _last_time == _t;
  // FEProblemSolve queries a converged result again with its incremented counter.
  if (same_time && (_last_iteration == iter || _last_status != MooseConvergenceStatus::ITERATING))
    return _last_status;
  if (!same_time || iter == 0)
  {
    _previous_increment.clear();
    _omega = 1.;
  }
  const auto n = _problem.numNonlinearSystems();
  for (unsigned int i = 0; i < n; ++i)
  {
    auto & sys = _problem.getNonlinearSystemBase(i);
    sys.update();
    sys.setSolution(*sys.system().current_local_solution);
  }
  std::vector<std::unique_ptr<libMesh::NumericVector<Number>>> old, mapped, increment;
  for (unsigned int i = 0; i < n; ++i)
  {
    auto & sys = _problem.getNonlinearSystemBase(i);
    old.push_back(sys.getVector(_problem.getVectorTagID(getParam<TagName>("tag"))).clone());
    mapped.push_back(sys.currentSolution()->clone());
    increment.push_back(mapped.back()->clone());
    increment.back()->add(-1., *old.back());
    increment.back()->close();
  }
  const Real raw_norm = originalNorm();
  Real norm = raw_norm;
  bool rejected = false;
  Real omega = 1.;
  if (std::isfinite(raw_norm) && raw_norm > _tolerance && !_previous_increment.empty())
  {
    Real numerator = 0., denominator = 0.;
    for (unsigned int i = 0; i < n; ++i)
    {
      auto difference = increment[i]->clone();
      difference->add(-1., *_previous_increment[i]);
      difference->close();
      numerator += std::real(_previous_increment[i]->dot(*difference));
      denominator += std::real(difference->dot(*difference));
    }
    if (denominator > std::numeric_limits<Real>::min())
      omega = std::clamp(-_omega * numerator / denominator,
                         getParam<Real>("minimum_relaxation"), getParam<Real>("maximum_relaxation"));
    if (std::isfinite(omega) && std::abs(omega - 1.) > 1e-8)
    {
      for (unsigned int i = 0; i < n; ++i)
      {
        auto & sys = _problem.getNonlinearSystemBase(i);
        auto & solution = sys.solution();
        solution = *old[i];
        solution.add(omega, *increment[i]);
        solution.close();
        if (i == _problem.solverSysNum(getParam<NonlinearSystemName>("damage_system")))
          projectDamage(solution);
        sys.update();
        sys.setSolution(*sys.system().current_local_solution);
      }
      norm = originalNorm();
      // A domain failure rejects the step. Only a finite valid trial can fall back.
      if (std::isfinite(norm) && norm > raw_norm)
      {
        for (unsigned int i = 0; i < n; ++i)
        {
          auto & sys = _problem.getNonlinearSystemBase(i);
          sys.solution() = *mapped[i];
          sys.solution().close();
          sys.update();
          sys.setSolution(*sys.system().current_local_solution);
        }
        norm = originalNorm();
        omega = 1.;
        rejected = true;
      }
    }
  }
  _console << "Split acceleration iteration = " << iter << " omega = " << omega
           << " raw residual = " << raw_norm << " rejected = " << rejected << std::endl;
  _console << "Split original combined residual = " << norm << " target = " << _tolerance << std::endl;
  _previous_increment = std::move(increment);
  _omega = omega;
  _last_step = _t_step;
  _last_time = _t;
  _last_iteration = iter;
  _last_status = !std::isfinite(norm) ? MooseConvergenceStatus::DIVERGED :
      (norm <= _tolerance ? MooseConvergenceStatus::CONVERGED : MooseConvergenceStatus::ITERATING);
  return _last_status;
}
