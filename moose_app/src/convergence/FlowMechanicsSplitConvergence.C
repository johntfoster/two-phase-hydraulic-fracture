// SPDX-License-Identifier: Apache-2.0
#include "FlowMechanicsSplitConvergence.h"
#include "FEProblemBase.h"
#include "NonlinearSystemBase.h"
#include "libmesh/nonlinear_implicit_system.h"
#include "libmesh/petsc_nonlinear_solver.h"
#include "libmesh/petsc_vector.h"
#include <petscsnes.h>
#include <cmath>

registerMooseObject("FourPhaseFractureApp", FlowMechanicsSplitConvergence);

InputParameters
FlowMechanicsSplitConvergence::validParams()
{
  auto p = IterationCountConvergence::validParams();
  p.addRequiredParam<NonlinearSystemName>("flow_system", "Flow nonlinear system");
  p.addParam<TagName>("tag", "split_previous", "Previous outer-iterate solution tag");
  p.addRangeCheckedParam<Real>("absolute_tolerance", 1e-12, "absolute_tolerance > 0",
      "Combined original block residual tolerance");
  p.set<bool>("converge_at_max_iterations") = false;
  p.addClassDescription("Checks both original residual blocks after converging subproblems.");
  return p;
}

FlowMechanicsSplitConvergence::FlowMechanicsSplitConvergence(const InputParameters & p)
  : IterationCountConvergence(p),
    _problem(*getCheckedPointerParam<FEProblemBase *>("_fe_problem_base")),
    _tolerance(getParam<Real>("absolute_tolerance"))
{
  if (getParam<bool>("converge_at_max_iterations"))
    paramError("converge_at_max_iterations", "A finite iteration count cannot establish coupled convergence.");
}

Convergence::MooseConvergenceStatus
FlowMechanicsSplitConvergence::checkConvergenceInner(unsigned int iter)
{
  if (_last_step == _t_step && _last_time == _t && _last_iteration == iter)
    return _last_status;
  auto & flow = _problem.getNonlinearSystemBase(
      _problem.solverSysNum(getParam<NonlinearSystemName>("flow_system")));
  auto & lag = flow.getVector(_problem.getVectorTagID(getParam<TagName>("tag")));
  lag = *flow.currentSolution();
  lag.close();
  // The augmentation is now exactly zero. Evaluate the original coupled
  // equations at the final common state, including the mechanical VI norm.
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
    _console << "Split original residual " << sys.name() << " = " << norm << std::endl;
    sum += norm * norm;
  }
  const Real norm = std::sqrt(sum);
  _last_step = _t_step;
  _last_time = _t;
  _last_iteration = iter;
  _last_status = !std::isfinite(norm) ? MooseConvergenceStatus::DIVERGED :
      (norm <= _tolerance ? MooseConvergenceStatus::CONVERGED : MooseConvergenceStatus::ITERATING);
  _console << "Split original combined residual = " << norm << " target = " << _tolerance << std::endl;
  return _last_status;
}
