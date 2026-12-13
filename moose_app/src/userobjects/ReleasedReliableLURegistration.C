#include "ReleasedReliableLURegistration.h"

#include <petsc/private/pcimpl.h>
#include "AccurateLinearResidual.h"
#include <new>
#include <cstring>
#include <string>

registerMooseObject("FourPhaseFractureApp", ReleasedReliableLURegistration);

namespace ReleasedReliableLU
{
struct ReliableContext
{
  Mat matrix = nullptr;
  PC factor = nullptr;
  Vec correction = nullptr;
  Vec defect = nullptr;
  AccurateLinearResidual::Workspace workspace;
};

PetscErrorCode reliableSetup(PC pc)
{
  PetscFunctionBegin;
  auto * context = static_cast<ReliableContext *>(pc->data);
  PetscCall(PCDestroy(&context->factor));
  PetscCall(MatDestroy(&context->matrix));
  Mat original;
  PetscCall(PCGetOperators(pc, nullptr, &original));
  PetscObjectState before, after;
  PetscCall(MatGetNonzeroState(original, &before));
  MatInfo old_info, compact_info;
  PetscCall(MatGetInfo(original, MAT_GLOBAL_SUM, &old_info));
  PetscCall(MatDuplicate(original, MAT_COPY_VALUES, &context->matrix));
  // Keep zero diagonal slots for the constraint equations. The outer matrix
  // retains its original allocation for subsequent nonlinear assemblies.
  PetscCall(MatEliminateZeros(context->matrix, PETSC_TRUE));
  PetscCall(MatGetNonzeroState(original, &after));
  PetscCheck(before == after, PetscObjectComm((PetscObject)pc), PETSC_ERR_PLIB,
             "Exact-zero compaction changed the original matrix graph.");
  PetscCall(MatGetInfo(context->matrix, MAT_GLOBAL_SUM, &compact_info));
  PetscCall(PCCreate(PetscObjectComm((PetscObject)pc), &context->factor));
  PetscCall(PCSetType(context->factor, PCLU));
  PetscCall(PCFactorSetMatSolverType(context->factor, MATSOLVERSUPERLU_DIST));
  const char * outer_prefix = nullptr;
  PetscCall(PCGetOptionsPrefix(pc, &outer_prefix));
  const std::string prefix = std::string(outer_prefix ? outer_prefix : "") + "compact_";
  PetscCall(PCSetOptionsPrefix(context->factor, prefix.c_str()));
  PetscCall(PCSetFromOptions(context->factor));
  PCType inner_type;
  PetscCall(PCGetType(context->factor, &inner_type));
  PetscCheck(std::strcmp(inner_type, PCLU) == 0,
             PetscObjectComm((PetscObject)pc), PETSC_ERR_SUP,
             "The compact preconditioner requires an inner LU factorization.");
  PetscCall(PCSetOperators(context->factor, context->matrix, context->matrix));
  PetscCall(PCSetUp(context->factor));
  PetscInt rows, columns;
  PetscCall(MatGetSize(original, &rows, &columns));
  PetscCall(PetscPrintf(PetscObjectComm((PetscObject)pc),
      "EXACT_ZERO_LU rows=%" PetscInt_FMT " original_nnz=%.0f compact_nnz=%.0f\n",
      rows, old_info.nz_used, compact_info.nz_used));
  PetscFunctionReturn(PETSC_SUCCESS);
}

PetscErrorCode reliableApply(PC pc, Vec rhs, Vec solution)
{
  PetscFunctionBegin;
  auto * context = static_cast<ReliableContext *>(pc->data);
  // PREONLY can apply again without an intervening setup. Recreate the
  // factor lazily after a previous certified correction released it.
  if (!context->factor)
    PetscCall(reliableSetup(pc));
  Mat A;
  PetscCall(PCGetOperators(pc, &A, nullptr));
  PetscCall(AccurateLinearResidual::destroy(context->workspace));
  PetscCall(VecDestroy(&context->correction));
  PetscCall(VecDestroy(&context->defect));
  PetscCall(VecDuplicate(solution, &context->correction));
  PetscCall(VecDuplicate(rhs, &context->defect));
  PetscCall(VecSet(solution, 0.));
  PetscCall(AccurateLinearResidual::create(solution, rhs, context->workspace));
  bool certified = false;
  for (PetscInt iteration = 0; iteration <= 100; ++iteration)
  {
    AccurateLinearResidual::Result result;
    PetscCall(AccurateLinearResidual::evaluate(A, solution, rhs, context->workspace, result));
    const PetscReal gate = PetscMax(1e-16, 1e-11*result.rhs_norm);
    PetscCall(PetscPrintf(PetscObjectComm((PetscObject)pc),
        "RELIABLE_LU_CERTIFICATE it=%" PetscInt_FMT
        " norm=%.17e bound=%.17e upper=%.17e rhs=%.17e gate=%.17e\n",
        iteration, result.norm, result.error_bound, result.upper_bound, result.rhs_norm, gate));
    if (result.upper_bound <= gate)
    {
      certified = true;
      break;
    }
    if (iteration == 100) break;
    PetscCall(VecCopy(context->workspace.residual, context->defect));
    PetscCall(VecScale(context->defect, -1.));
    PetscCall(PCApply(context->factor, context->defect, context->correction));
    PetscCall(VecAXPY(solution, 1., context->correction));
  }
  PetscCheck(certified, PetscObjectComm((PetscObject)pc), PETSC_ERR_NOT_CONVERGED,
             "Reliable LU failed the unchanged 1e-11/1e-16 residual certificate.");
  PetscCall(AccurateLinearResidual::destroy(context->workspace));
  PetscCall(VecDestroy(&context->correction));
  PetscCall(VecDestroy(&context->defect));
  // The outer linear solve has its correction. Release factor storage before
  // the following residual and nonlinear Jacobian assembly.
  PetscCall(PCDestroy(&context->factor));
  PetscCall(MatDestroy(&context->matrix));
  PetscCall(PetscPrintf(PetscObjectComm((PetscObject)pc), "RELIABLE_LU_FACTOR_RELEASED\n"));
  PetscFunctionReturn(PETSC_SUCCESS);
}

PetscErrorCode reliableDestroy(PC pc)
{
  PetscFunctionBegin;
  auto * context = static_cast<ReliableContext *>(pc->data);
  PetscCall(PCDestroy(&context->factor));
  PetscCall(MatDestroy(&context->matrix));
  PetscCall(AccurateLinearResidual::destroy(context->workspace));
  PetscCall(VecDestroy(&context->correction));
  PetscCall(VecDestroy(&context->defect));
  delete context;
  pc->data = nullptr;
  PetscFunctionReturn(PETSC_SUCCESS);
}

PetscErrorCode createReliable(PC pc)
{
  PetscFunctionBegin;
  auto * context = new (std::nothrow) ReliableContext;
  PetscCheck(context, PetscObjectComm((PetscObject)pc), PETSC_ERR_MEM, "Could not allocate reliable LU context.");
  pc->data = context;
  pc->ops->setup = reliableSetup;
  pc->ops->apply = reliableApply;
  pc->ops->destroy = reliableDestroy;
  PetscFunctionReturn(PETSC_SUCCESS);
}
}

InputParameters
ReleasedReliableLURegistration::validParams()
{
  InputParameters params = GeneralUserObject::validParams();
  params.addClassDescription("Register certified direct LU refinement and release each completed factor.");
  return params;
}

ReleasedReliableLURegistration::ReleasedReliableLURegistration(const InputParameters & parameters)
  : GeneralUserObject(parameters)
{
  const auto error = PCRegister("four_phase_reliable_lu_release", ReleasedReliableLU::createReliable);
  if (error)
    mooseError("Could not register exact-zero compact LU: PETSc error ", error);
}
