// SPDX-License-Identifier: Apache-2.0
#include "AcceleratedFlowMechanicsSplitConvergence.h"
#include "FEProblemBase.h"
#include "NonlinearSystemBase.h"
#include "libmesh/petsc_vector.h"
#include <petscsnes.h>
#include <algorithm>
#include <cmath>
#include <complex>

registerMooseObject("FourPhaseFractureApp", AcceleratedFlowMechanicsSplitConvergence);

InputParameters
AcceleratedFlowMechanicsSplitConvergence::validParams()
{
  auto p = FlowMechanicsSplitConvergence::validParams();
  p.addRangeCheckedParam<Real>("minimum_relaxation", 0.1, "minimum_relaxation > 0 & minimum_relaxation <= 1", "Lower Aitken bound");
  p.addRangeCheckedParam<Real>("maximum_relaxation", 4., "maximum_relaxation >= 1", "Upper Aitken bound");
  p.addClassDescription("Accelerates the outer split with original-residual and VI-bound safeguards.");
  return p;
}

AcceleratedFlowMechanicsSplitConvergence::AcceleratedFlowMechanicsSplitConvergence(const InputParameters & p)
  : FlowMechanicsSplitConvergence(p)
{
}

void
AcceleratedFlowMechanicsSplitConvergence::saveIterate()
{
  for (unsigned int i = 0; i < _problem.numNonlinearSystems(); ++i)
  {
    auto & sys = _problem.getNonlinearSystemBase(i);
    auto & lag = sys.getVector(_problem.getVectorTagID(getParam<TagName>("tag")));
    lag = *sys.currentSolution();
    lag.close();
  }
}

Real
AcceleratedFlowMechanicsSplitConvergence::originalNorm()
{
  // Set the pressure lag to the trial value so the numerical augmentation vanishes.
  saveIterate();
  Real sum = 0.;
  for (unsigned int i = 0; i < _problem.numNonlinearSystems(); ++i)
  {
    auto & sys = _problem.getNonlinearSystemBase(i);
    Real norm = _problem.computeResidualL2Norm(sys);
    const auto snes = sys.getSNES();
    PetscBool rs = PETSC_FALSE, ss = PETSC_FALSE;
    LibmeshPetscCall(PetscObjectTypeCompare((PetscObject)snes, SNESVINEWTONRSLS, &rs));
    LibmeshPetscCall(PetscObjectTypeCompare((PetscObject)snes, SNESVINEWTONSSLS, &ss));
    if (rs || ss)
    {
      auto & rhs = dynamic_cast<libMesh::PetscVector<Number> &>(sys.RHS());
      const auto & x = dynamic_cast<const libMesh::PetscVector<Number> &>(*sys.currentSolution());
      LibmeshPetscCall(SNESVIComputeInactiveSetFnorm(snes, rhs.vec(), x.vec(), &norm));
    }
    if (!std::isfinite(norm) || _problem.getFailNextSystemConvergenceCheck())
      return std::numeric_limits<Real>::infinity();
    sum += norm * norm;
  }
  return std::sqrt(sum);
}

Convergence::MooseConvergenceStatus
AcceleratedFlowMechanicsSplitConvergence::checkConvergenceInner(unsigned int iter)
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
        const auto snes = sys.getSNES();
        PetscBool rs = PETSC_FALSE, ss = PETSC_FALSE;
        LibmeshPetscCall(PetscObjectTypeCompare((PetscObject)snes, SNESVINEWTONRSLS, &rs));
        LibmeshPetscCall(PetscObjectTypeCompare((PetscObject)snes, SNESVINEWTONSSLS, &ss));
        if (rs || ss)
        {
          Vec lower, upper;
          LibmeshPetscCall(SNESVIGetVariableBounds(snes, &lower, &upper));
          auto & x = dynamic_cast<libMesh::PetscVector<Number> &>(solution);
          LibmeshPetscCall(VecMedian(lower, x.vec(), upper, x.vec()));
        }
        sys.update();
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
