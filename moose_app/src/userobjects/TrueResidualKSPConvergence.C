// SPDX-License-Identifier: Apache-2.0
#include "TrueResidualKSPConvergence.h"
#include "FEProblemBase.h"
#include "NonlinearSystemBase.h"
#include "libmesh/petsc_nonlinear_solver.h"

registerMooseObject("FourPhaseFractureApp", TrueResidualKSPConvergence);

namespace
{
struct ResidualContext
{
  void * default_context = nullptr;
  Vec work = nullptr;
  Vec residual = nullptr;
};

PetscErrorCode trueConvergence(KSP ksp, PetscInt iteration, PetscReal,
                              KSPConvergedReason * reason, void * context)
{
  PetscFunctionBegin;
  auto * state = static_cast<ResidualContext *>(context);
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
               "True convergence requires right preconditioning, an unpreconditioned norm "
               "and a zero initial guess.");
    Vec rhs;
    PetscCall(KSPGetRhs(ksp, &rhs));
    PetscCall(VecDestroy(&state->work));
    PetscCall(VecDestroy(&state->residual));
    PetscCall(VecDuplicate(rhs, &state->work));
    PetscCall(VecDuplicate(rhs, &state->residual));
    PetscCall(PetscPrintf(PetscObjectComm((PetscObject)ksp),
                          "TRUE_RESIDUAL_KSP active with current RHS layout\n"));
  }
  Vec residual;
  PetscReal norm;
  PetscCall(KSPBuildResidual(ksp, state->work, state->residual, &residual));
  PetscCall(VecNorm(residual, NORM_2, &norm));
  PetscCall(KSPConvergedDefault(ksp, iteration, norm, reason, state->default_context));
  PetscFunctionReturn(PETSC_SUCCESS);
}

PetscErrorCode destroyResidual(void ** context)
{
  PetscFunctionBegin;
  auto * state = static_cast<ResidualContext *>(*context);
  PetscCall(VecDestroy(&state->work));
  PetscCall(VecDestroy(&state->residual));
  PetscCall(KSPConvergedDefaultDestroy(&state->default_context));
  delete state;
  *context = nullptr;
  PetscFunctionReturn(PETSC_SUCCESS);
}
}

InputParameters
TrueResidualKSPConvergence::validParams()
{
  InputParameters params = GeneralUserObject::validParams();
  params.set<ExecFlagEnum>("execute_on") = EXEC_LINEAR;
  params.addParam<unsigned int>("nonlinear_system", 0, "Nonlinear system whose KSP is checked.");
  params.addClassDescription("Use the recomputed linear residual with unchanged PETSc tolerances.");
  return params;
}

TrueResidualKSPConvergence::TrueResidualKSPConvergence(const InputParameters & parameters)
  : GeneralUserObject(parameters)
{
}

void
TrueResidualKSPConvergence::install()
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
  if (test != trueConvergence)
  {
    auto * state = new ResidualContext;
    LibmeshPetscCall(KSPConvergedDefaultCreate(&state->default_context));
    LibmeshPetscCall(KSPSetConvergenceTest(ksp, trueConvergence, state, destroyResidual));
  }
}

void
TrueResidualKSPConvergence::initialSetup()
{
  install();
}

void
TrueResidualKSPConvergence::execute()
{
  install();
}
