// SPDX-License-Identifier: Apache-2.0
#include "FractureProblem.h"

#include "libmesh/nonlinear_implicit_system.h"
#include "libmesh/numeric_vector.h"
#include "libmesh/petsc_nonlinear_solver.h"

registerMooseObject("FourPhaseFractureApp", FractureProblem);

InputParameters
FractureProblem::validParams()
{
  auto params = FEProblem::validParams();
  params.addClassDescription("Reports the damped Newton direction to the PETSc line search.");
  return params;
}

FractureProblem::FractureProblem(const InputParameters & parameters) : FEProblem(parameters) {}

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
