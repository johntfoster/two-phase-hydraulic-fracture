// SPDX-License-Identifier: Apache-2.0
#include "AccurateResidualKSPConvergence.h"
#include "AccurateLinearResidual.h"
#include "FEProblemBase.h"
#include "NonlinearSystemBase.h"
#include "libmesh/petsc_nonlinear_solver.h"

registerMooseObject("FourPhaseFractureApp", AccurateResidualKSPConvergence);

namespace
{
struct AccurateConvergenceContext
{
  void * default_context = nullptr;
  Vec work = nullptr;
  AccurateLinearResidual::Workspace workspace;
};

PetscErrorCode accurateConvergence(KSP ksp, PetscInt iteration, PetscReal,
                                  KSPConvergedReason * reason, void * context)
{
  PetscFunctionBegin;
  auto * state = static_cast<AccurateConvergenceContext *>(context);
  Mat A;
  Vec rhs, solution;
  PetscCall(KSPGetOperators(ksp, &A, nullptr));
  PetscCall(KSPGetRhs(ksp, &rhs));
  if (!iteration)
  {
    KSPNormType norm;
    PCSide side;
    PetscBool nonzero_guess;
    PetscCall(KSPGetNormType(ksp, &norm));
    PetscCall(KSPGetPCSide(ksp, &side));
    PetscCall(KSPGetInitialGuessNonzero(ksp, &nonzero_guess));
    PetscCheck(norm == KSP_NORM_UNPRECONDITIONED && side == PC_RIGHT && !nonzero_guess,
               PetscObjectComm((PetscObject)ksp), PETSC_ERR_SUP,
               "Accurate convergence requires right preconditioning, an unpreconditioned "
               "norm and a zero initial guess.");
    PetscCall(AccurateLinearResidual::destroy(state->workspace));
    PetscCall(VecDestroy(&state->work));
    PetscCall(MatCreateVecs(A, &state->work, nullptr));
    PetscCall(KSPBuildSolution(ksp, state->work, &solution));
    PetscCall(AccurateLinearResidual::create(solution, rhs, state->workspace));
  }
  PetscCall(KSPBuildSolution(ksp, state->work, &solution));
  AccurateLinearResidual::Result result;
  PetscCall(AccurateLinearResidual::evaluate(A, solution, rhs, state->workspace, result));
  PetscReal relative, absolute;
  PetscCall(KSPGetTolerances(ksp, &relative, &absolute, nullptr, nullptr));
  const PetscReal gate = PetscMax(absolute, relative*result.rhs_norm);
  PetscCall(PetscPrintf(PetscObjectComm((PetscObject)ksp),
      "ACCURATE_KSP_RESIDUAL it=%" PetscInt_FMT
      " norm=%.17e bound=%.17e upper=%.17e rhs=%.17e gate=%.17e\n",
      iteration, result.norm, result.error_bound, result.upper_bound, result.rhs_norm, gate));
  PetscCall(KSPConvergedDefault(ksp, iteration, result.upper_bound, reason, state->default_context));
  // The default test initializes its reference using the certified initial
  // norm. Retain the original RHS-based gate as an additional exact check.
  if (*reason > 0 && result.upper_bound > gate)
    *reason = KSP_CONVERGED_ITERATING;
  PetscFunctionReturn(PETSC_SUCCESS);
}

PetscErrorCode destroyAccurateConvergence(void ** context)
{
  PetscFunctionBegin;
  auto * state = static_cast<AccurateConvergenceContext *>(*context);
  PetscCall(AccurateLinearResidual::destroy(state->workspace));
  PetscCall(VecDestroy(&state->work));
  PetscCall(KSPConvergedDefaultDestroy(&state->default_context));
  delete state;
  *context = nullptr;
  PetscFunctionReturn(PETSC_SUCCESS);
}
}

InputParameters
AccurateResidualKSPConvergence::validParams()
{
  InputParameters params = GeneralUserObject::validParams();
  params.set<ExecFlagEnum>("execute_on") = EXEC_LINEAR;
  params.addParam<unsigned int>("nonlinear_system", 0, "Nonlinear system whose KSP is checked.");
  params.addClassDescription("Apply unchanged linear tolerances to a certified residual upper bound.");
  return params;
}

AccurateResidualKSPConvergence::AccurateResidualKSPConvergence(const InputParameters & parameters)
  : GeneralUserObject(parameters)
{
}

void
AccurateResidualKSPConvergence::install()
{
  auto & system = _fe_problem.getNonlinearSystemBase(getParam<unsigned int>("nonlinear_system"));
  auto * solver = libMesh::cast_ptr<libMesh::PetscNonlinearSolver<Number> *>(system.nonlinearSolver());
  const std::string prefix = system.system().prefix_with_name() ? system.system().prefix() : "";
  SNES snes = solver->snes(prefix.empty() ? nullptr : prefix.c_str());
  KSP ksp;
  LibmeshPetscCall(SNESGetKSP(snes, &ksp));
  KSPConvergenceTestFn * test;
  void * context;
  PetscCtxDestroyFn * destroy;
  LibmeshPetscCall(KSPGetConvergenceTest(ksp, &test, &context, &destroy));
  if (test != accurateConvergence)
  {
    auto * state = new AccurateConvergenceContext;
    LibmeshPetscCall(KSPConvergedDefaultCreate(&state->default_context));
    LibmeshPetscCall(KSPSetConvergenceTest(ksp, accurateConvergence, state, destroyAccurateConvergence));
  }
}

void AccurateResidualKSPConvergence::initialSetup() { install(); }
void AccurateResidualKSPConvergence::execute() { install(); }
