#include "ExactZeroLURegistration.h"

#include <petsc/private/pcimpl.h>
#include <cstring>
#include <string>

registerMooseObject("FourPhaseFractureApp", ExactZeroLURegistration);

namespace
{
struct CompactContext
{
  Mat matrix;
  PC factor;
};

PetscErrorCode compactSetup(PC pc)
{
  PetscFunctionBegin;
  auto * context = static_cast<CompactContext *>(pc->data);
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

PetscErrorCode compactApply(PC pc, Vec x, Vec y)
{
  PetscFunctionBegin;
  auto * context = static_cast<CompactContext *>(pc->data);
  PetscCall(PCApply(context->factor, x, y));
  PetscFunctionReturn(PETSC_SUCCESS);
}

PetscErrorCode compactDestroy(PC pc)
{
  PetscFunctionBegin;
  auto * context = static_cast<CompactContext *>(pc->data);
  PetscCall(PCDestroy(&context->factor));
  PetscCall(MatDestroy(&context->matrix));
  PetscCall(PetscFree(pc->data));
  PetscFunctionReturn(PETSC_SUCCESS);
}

PetscErrorCode createCompact(PC pc)
{
  PetscFunctionBegin;
  CompactContext * context;
  PetscCall(PetscNew(&context));
  pc->data = context;
  pc->ops->setup = compactSetup;
  pc->ops->apply = compactApply;
  pc->ops->destroy = compactDestroy;
  PetscFunctionReturn(PETSC_SUCCESS);
}
}

InputParameters
ExactZeroLURegistration::validParams()
{
  InputParameters params = GeneralUserObject::validParams();
  params.addClassDescription("Register exact-zero compact LU for the unchanged outer PETSc operator.");
  return params;
}

ExactZeroLURegistration::ExactZeroLURegistration(const InputParameters & parameters)
  : GeneralUserObject(parameters)
{
  const auto error = PCRegister("four_phase_exact_zero_lu", createCompact);
  if (error)
    mooseError("Could not register exact-zero compact LU: PETSc error ", error);
}
