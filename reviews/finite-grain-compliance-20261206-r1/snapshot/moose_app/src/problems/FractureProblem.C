// SPDX-License-Identifier: Apache-2.0
#include "FractureProblem.h"
#include "Assembly.h"
#include "AuxiliarySystem.h"
#include "NonlinearSystemBase.h"

#include "libmesh/elem.h"
#include "libmesh/nonlinear_implicit_system.h"
#include "libmesh/numeric_vector.h"
#include "libmesh/petsc_nonlinear_solver.h"

registerMooseObject("FourPhaseFractureApp", FractureProblem);

InputParameters
FractureProblem::validParams()
{
  auto params = FEProblem::validParams();
  params.addClassDescription("Preserves constrained Newton updates and conforming reference traces.");
  params.addParam<bool>("recover_function_domain_errors", false,
                       "Let PETSc retry rejected residual-domain trials within its line search. "
                       "Jacobian-domain failures still stop the solve.");
  params.addParam<bool>("project_conforming_reference_faces", true,
                       "Place conforming QUAD9 neighbor quadrature exactly on its reference side. "
                       "Disable only for inverse-map error controls.");
  return params;
}

FractureProblem::FractureProblem(const InputParameters & parameters)
  : FEProblem(parameters),
    _recover_function_domain_errors(getParam<bool>("recover_function_domain_errors")),
    _project_conforming_reference_faces(getParam<bool>("project_conforming_reference_faces"))
{
}

void
FractureProblem::reinitNeighbor(const Elem * elem, unsigned int side, const THREAD_ID tid)
{
  FEProblem::reinitNeighbor(elem, side, tid);
  if (!_project_conforming_reference_faces || getDisplacedProblem())
    return;

  const auto * neighbor = elem->neighbor_ptr(side);
  if (elem->type() != libMesh::QUAD9 || neighbor->type() != libMesh::QUAD9 ||
      elem->level() != neighbor->level())
    return;

  const auto neighbor_side = neighbor->which_neighbor_am_i(elem);
  const unsigned int coordinate = (neighbor_side == 0 || neighbor_side == 2) ? 1 : 0;
  const Real endpoint = (neighbor_side == 0 || neighbor_side == 3) ? -1.0 : 1.0;
  auto points = assembly(tid, 0).qRuleNeighbor()->get_points();
  bool changed = false;
  for (auto & point : points)
  {
    if (std::abs(point(coordinate) - endpoint) > libMesh::TOLERANCE)
      mooseError("A conforming neighbor quadrature point is not on its reference side.");
    changed = changed || point(coordinate) != endpoint;
    point(coordinate) = endpoint;
  }
  if (!changed)
    return;

  // Restore the same variable-data preparation sequence at the corrected points.
  for (unsigned int i = 0; i < numNonlinearSystems(); ++i)
  {
    assembly(tid, i).reinitElemAndNeighbor(elem, side, neighbor, neighbor_side, &points);
    systemBaseNonlinear(i).prepareNeighbor(tid);
    assembly(tid, i).prepareNeighbor();
  }
  systemBaseAuxiliary().prepareNeighbor(tid);
  for (unsigned int i = 0; i < numNonlinearSystems(); ++i)
  {
    systemBaseNonlinear(i).reinitElemFace(elem, side, tid);
    systemBaseNonlinear(i).reinitNeighborFace(neighbor, neighbor_side, tid);
  }
  systemBaseAuxiliary().reinitElemFace(elem, side, tid);
  systemBaseAuxiliary().reinitNeighborFace(neighbor, neighbor_side, tid);
}

void
FractureProblem::computeResidualSys(NonlinearImplicitSystem & system,
                                    const NumericVector<Number> & solution,
                                    NumericVector<Number> & residual)
{
  FEProblem::computeResidualSys(system, solution, residual);
  if (!_recover_function_domain_errors || !getFailNextSystemConvergenceCheck())
    return;

  auto & solver = static_cast<libMesh::PetscNonlinearSolver<Number> &>(*system.nonlinear_solver);
  PetscBool function_domain_error = PETSC_FALSE, jacobian_domain_error = PETSC_FALSE;
  LibmeshPetscCall(SNESGetFunctionDomainError(solver.snes(), &function_domain_error));
  LibmeshPetscCall(SNESGetJacobianDomainError(solver.snes(), &jacobian_domain_error));
  if (function_domain_error && !jacobian_domain_error)
  {
    // Preserve PETSc's domain rejection. Only remove the framework latch
    // that would prevent a subsequent line-search residual evaluation.
    resetFailNextSystemConvergenceCheck();
    _console << "FractureProblem: rejected residual-domain trial; PETSc may backtrack.\n";
  }
}

void
FractureProblem::computePostCheck(NonlinearImplicitSystem & system,
                                  const NumericVector<Number> & old_solution,
                                  NumericVector<Number> & search_direction,
                                  NumericVector<Number> & new_solution,
                                  bool & changed_search_direction,
                                  bool & changed_new_solution)
{
  auto trial_decrement = old_solution.clone();
  trial_decrement->add(-1, new_solution);
  FEProblem::computePostCheck(system,
                              old_solution,
                              *trial_decrement,
                              new_solution,
                              changed_search_direction,
                              changed_new_solution);
  if (getFailNextSystemConvergenceCheck())
  {
    auto & solver = static_cast<libMesh::PetscNonlinearSolver<Number> &>(*system.nonlinear_solver);
    SNESLineSearch line_search;
    LibmeshPetscCall(SNESGetLineSearch(solver.snes(), &line_search));
    LibmeshPetscCall(SNESLineSearchSetReason(line_search, SNES_LINESEARCH_FAILED_DOMAIN));
  }
  if (changed_new_solution)
  {
    // The basic line search repeats its VI projection after a direction change.
    search_direction = old_solution;
    search_direction.add(-1, new_solution);
    changed_search_direction = true;
  }
}
